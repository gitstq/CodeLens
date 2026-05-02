"""
核心审查引擎模块

CodeLens的核心审查引擎，负责协调静态分析器和LLM客户端，
对代码文件进行全面的审查。
"""

import os
from datetime import datetime
from typing import Any, Dict, List, Optional

from .analyzers import QualityAnalyzer, SecurityAnalyzer, PerformanceAnalyzer, StyleAnalyzer
from .config import Config
from .git_integration import GitIntegration
from .llm import BaseLLMClient, OpenAIClient, AnthropicClient, OllamaClient
from .utils import (
    chunk_code,
    detect_language,
    filter_by_severity,
    get_code_files,
    is_binary_file,
    read_file_safely,
    should_exclude,
)


class CodeReviewer:
    """代码审查引擎

    协调静态分析器和LLM客户端，对代码文件进行全面的审查。
    支持审查单个文件、整个目录和Git变更。
    """

    def __init__(self, config: Optional[Config] = None) -> None:
        """初始化审查引擎

        Args:
            config: 配置对象，为None时使用默认配置
        """
        self.config = config or Config()
        self._llm_client: Optional[BaseLLMClient] = None

        # 初始化静态分析器
        self._quality_analyzer = QualityAnalyzer()
        self._security_analyzer = SecurityAnalyzer()
        self._performance_analyzer = PerformanceAnalyzer()
        self._style_analyzer = StyleAnalyzer()

        # 审查结果
        self._results: List[Dict[str, Any]] = []
        self._summary: Dict[str, Any] = {}

    @property
    def llm_client(self) -> BaseLLMClient:
        """获取或创建LLM客户端（延迟初始化）"""
        if self._llm_client is None:
            self._llm_client = self._create_llm_client()
        return self._llm_client

    def _create_llm_client(self) -> BaseLLMClient:
        """根据配置创建LLM客户端

        Returns:
            LLM客户端实例

        Raises:
            ValueError: 不支持的提供商时抛出
        """
        provider = self.config.get("provider", "openai")
        model = self.config.get("model", "gpt-4o-mini")

        if provider == "openai":
            api_key = self.config.get("openai.api_key", "")
            base_url = self.config.get("openai.base_url", "")
            return OpenAIClient(
                model=model,
                api_key=api_key or None,
                base_url=base_url or None,
            )
        elif provider == "anthropic":
            api_key = self.config.get("anthropic.api_key", "")
            base_url = self.config.get("anthropic.base_url", "")
            return AnthropicClient(
                model=model,
                api_key=api_key or None,
                base_url=base_url or None,
            )
        elif provider == "ollama":
            base_url = self.config.get("ollama.base_url", "")
            return OllamaClient(
                model=model,
                base_url=base_url or None,
            )
        else:
            raise ValueError(f"不支持的LLM提供商: {provider}，请选择 openai/anthropic/ollama")

    def review_file(self, file_path: str, language: Optional[str] = None) -> List[Dict[str, Any]]:
        """审查单个文件

        Args:
            file_path: 文件路径
            language: 指定编程语言，为None时自动检测

        Returns:
            审查结果列表
        """
        # 读取文件
        code = read_file_safely(file_path)
        if code is None:
            return [{
                "severity": "error",
                "category": "quality",
                "message": f"无法读取文件: {file_path}",
                "file": file_path,
                "line": None,
                "suggestion": "请检查文件是否存在以及是否有读取权限",
                "code_snippet": "",
            }]

        if is_binary_file(file_path):
            return []

        # 检测语言
        detected_language = language or detect_language(file_path)
        if detected_language is None:
            return []  # 跳过无法识别的文件类型

        # 执行静态分析
        issues: List[Dict[str, Any]] = []
        issues.extend(self._run_static_analyzers(code, detected_language))

        # 执行LLM审查
        try:
            llm_issues = self._run_llm_review(code, detected_language)
            for issue in llm_issues:
                issue["file"] = file_path
            issues.extend(llm_issues)
        except RuntimeError as e:
            issues.append({
                "severity": "warning",
                "category": "quality",
                "message": f"LLM审查失败: {e}",
                "file": file_path,
                "line": None,
                "suggestion": "请检查API配置和网络连接",
                "code_snippet": "",
            })

        # 为所有问题添加文件路径
        for issue in issues:
            if "file" not in issue:
                issue["file"] = file_path

        return issues

    def review_directory(self, dir_path: str, language: Optional[str] = None) -> List[Dict[str, Any]]:
        """审查整个目录

        Args:
            dir_path: 目录路径
            language: 指定编程语言，为None时自动检测

        Returns:
            审查结果列表
        """
        if not os.path.isdir(dir_path):
            return [{
                "severity": "error",
                "category": "quality",
                "message": f"目录不存在: {dir_path}",
                "file": dir_path,
                "line": None,
                "suggestion": "请检查目录路径是否正确",
                "code_snippet": "",
            }]

        exclude_dirs = self.config.get("exclude_dirs", [])
        exclude_extensions = self.config.get("exclude_extensions", [])

        code_files = get_code_files(dir_path, exclude_dirs, exclude_extensions)

        if not code_files:
            return [{
                "severity": "info",
                "category": "quality",
                "message": f"目录中未找到可审查的代码文件: {dir_path}",
                "file": dir_path,
                "line": None,
                "suggestion": "请确认目录中包含代码文件",
                "code_snippet": "",
            }]

        all_issues: List[Dict[str, Any]] = []
        total_files = len(code_files)

        for i, file_path in enumerate(code_files):
            print(f"[{i + 1}/{total_files}] 审查: {file_path}")
            file_issues = self.review_file(file_path, language)
            all_issues.extend(file_issues)

        return all_issues

    def review_git_diff(self, staged: bool = False) -> List[Dict[str, Any]]:
        """审查Git变更

        Args:
            staged: 是否只审查已暂存的变更

        Returns:
            审查结果列表
        """
        git = GitIntegration()

        if not git.is_git_repo():
            return [{
                "severity": "error",
                "category": "quality",
                "message": "当前目录不是Git仓库",
                "file": "",
                "line": None,
                "suggestion": "请在Git仓库中运行此命令",
                "code_snippet": "",
            }]

        # 获取变更文件
        if staged:
            changed_files = git.get_staged_files()
        else:
            changed_files = git.get_uncommitted_files()

        if not changed_files:
            return [{
                "severity": "info",
                "category": "quality",
                "message": "没有发现Git变更" + ("（已暂存）" if staged else ""),
                "file": "",
                "line": None,
                "suggestion": "请先修改文件并使用 git add 暂存变更" if staged else "请先修改文件",
                "code_snippet": "",
            }]

        all_issues: List[Dict[str, Any]] = []

        for file_path in changed_files:
            full_path = os.path.join(git.repo_path, file_path)
            if not os.path.exists(full_path):
                continue  # 跳过已删除的文件

            file_issues = self.review_file(full_path)
            all_issues.extend(file_issues)

        return all_issues

    def review(self, path: str, git_diff: bool = False, staged: bool = False,
               language: Optional[str] = None) -> Dict[str, Any]:
        """执行代码审查（统一入口）

        Args:
            path: 文件或目录路径
            git_diff: 是否审查Git变更
            staged: 是否只审查已暂存的变更
            language: 指定编程语言

        Returns:
            包含results和summary的字典
        """
        start_time = datetime.now()

        if git_diff:
            results = self.review_git_diff(staged=staged)
        elif os.path.isfile(path):
            results = self.review_file(path, language=language)
        elif os.path.isdir(path):
            results = self.review_directory(path, language=language)
        else:
            results = [{
                "severity": "error",
                "category": "quality",
                "message": f"路径不存在: {path}",
                "file": path,
                "line": None,
                "suggestion": "请检查路径是否正确",
                "code_snippet": "",
            }]

        # 按严重级别过滤
        min_severity = self.config.get("severity", "info")
        filtered_results = filter_by_severity(results, min_severity)

        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()

        # 构建摘要
        files_reviewed = set()
        for r in filtered_results:
            if r.get("file"):
                files_reviewed.add(r["file"])

        self._summary = {
            "timestamp": start_time.strftime("%Y-%m-%d %H:%M:%S"),
            "duration": f"{duration:.2f}s",
            "files_count": len(files_reviewed),
            "total_issues": len(filtered_results),
            "provider": self.config.get("provider", "openai"),
            "model": self.config.get("model", "gpt-4o-mini"),
        }

        self._results = filtered_results
        return {
            "results": filtered_results,
            "summary": self._summary,
        }

    def _run_static_analyzers(self, code: str, language: str) -> List[Dict[str, Any]]:
        """运行所有静态分析器

        Args:
            code: 源代码
            language: 编程语言

        Returns:
            问题列表
        """
        issues: List[Dict[str, Any]] = []

        issues.extend(self._quality_analyzer.analyze(code, language))
        issues.extend(self._security_analyzer.analyze(code, language))
        issues.extend(self._performance_analyzer.analyze(code, language))
        issues.extend(self._style_analyzer.analyze(code, language))

        return issues

    def _run_llm_review(self, code: str, language: str) -> List[Dict[str, Any]]:
        """使用LLM审查代码

        对于大文件会分块处理。

        Args:
            code: 源代码
            language: 编程语言

        Returns:
            问题列表
        """
        chunk_size = self.config.get("chunk_size", 50)
        rules_file = self.config.get("rules_file")

        # 加载自定义规则
        rules = None
        if rules_file:
            rules = read_file_safely(rules_file)

        # 分块处理
        chunks = chunk_code(code, chunk_size)
        all_issues: List[Dict[str, Any]] = []

        for start_line, end_line, chunk_text in chunks:
            if len(chunk_text.strip()) < 10:
                continue  # 跳过太短的代码块

            try:
                issues = self.llm_client.review_code(chunk_text, language, rules)
                for issue in issues:
                    issue_dict = issue.to_dict()
                    # 调整行号（加上分块偏移）
                    if issue_dict.get("line"):
                        issue_dict["line"] = issue_dict["line"] + start_line - 1
                    all_issues.append(issue_dict)
            except Exception:
                # LLM审查失败不影响整体流程
                continue

        return all_issues
