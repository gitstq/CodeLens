"""
LLM基类模块

定义LLM客户端的抽象基类和审查结果数据结构。
"""

import json
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional


@dataclass
class ReviewIssue:
    """代码审查问题数据类

    Attributes:
        severity: 严重级别 (info/warning/error/critical)
        category: 问题分类 (quality/security/performance/style)
        message: 问题描述
        line: 问题所在行号（可选）
        suggestion: 修复建议
        code_snippet: 相关代码片段
    """
    severity: str = "info"
    category: str = "quality"
    message: str = ""
    line: Optional[int] = None
    suggestion: str = ""
    code_snippet: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)

    def to_json(self) -> str:
        """转换为JSON字符串"""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)


class BaseLLMClient(ABC):
    """LLM客户端抽象基类

    所有LLM提供商的客户端都需要继承此类并实现抽象方法。
    """

    def __init__(self, model: str = "gpt-4o-mini", timeout: int = 60) -> None:
        """初始化LLM客户端

        Args:
            model: 模型名称
            timeout: 请求超时时间（秒）
        """
        self.model = model
        self.timeout = timeout

    @abstractmethod
    def review_code(self, code: str, language: str,
                    rules: Optional[str] = None) -> List[ReviewIssue]:
        """发送代码审查请求到LLM

        Args:
            code: 要审查的代码
            language: 编程语言
            rules: 自定义审查规则（可选）

        Returns:
            审查结果列表
        """
        ...

    def parse_response(self, response_text: str) -> List[ReviewIssue]:
        """解析LLM响应为结构化的审查结果

        尝试从LLM的文本响应中提取JSON格式的审查结果，
        如果无法解析则将整个响应作为单个info级别的问题返回。

        Args:
            response_text: LLM的原始响应文本

        Returns:
            解析后的审查结果列表
        """
        # 尝试直接解析JSON
        issues = self._try_parse_json(response_text)
        if issues is not None:
            return issues

        # 尝试从markdown代码块中提取JSON
        json_match = re.search(r"```(?:json)?\s*\n?(.*?)\n?```", response_text, re.DOTALL)
        if json_match:
            issues = self._try_parse_json(json_match.group(1).strip())
            if issues is not None:
                return issues

        # 尝试从文本中提取JSON数组
        array_match = re.search(r"\[[\s\S]*\]", response_text)
        if array_match:
            issues = self._try_parse_json(array_match.group(0))
            if issues is not None:
                return issues

        # 无法解析，将原始响应作为信息返回
        return [
            ReviewIssue(
                severity="info",
                category="quality",
                message="LLM返回了非结构化响应",
                suggestion=response_text[:500],
            )
        ]

    def _try_parse_json(self, text: str) -> Optional[List[ReviewIssue]]:
        """尝试将文本解析为ReviewIssue列表

        Args:
            text: JSON文本

        Returns:
            解析成功返回ReviewIssue列表，失败返回None
        """
        try:
            data = json.loads(text)
            if isinstance(data, list):
                return self._parse_issue_list(data)
            elif isinstance(data, dict):
                # 可能包含issues字段
                if "issues" in data:
                    return self._parse_issue_list(data["issues"])
                # 单个问题
                return [self._parse_single_issue(data)]
        except (json.JSONDecodeError, KeyError, TypeError):
            return None
        return None

    def _parse_issue_list(self, data: List[Dict[str, Any]]) -> List[ReviewIssue]:
        """解析问题列表

        Args:
            data: 问题字典列表

        Returns:
            ReviewIssue列表
        """
        issues: List[ReviewIssue] = []
        for item in data:
            if isinstance(item, dict):
                issues.append(self._parse_single_issue(item))
        return issues

    def _parse_single_issue(self, data: Dict[str, Any]) -> ReviewIssue:
        """解析单个问题

        Args:
            data: 问题字典

        Returns:
            ReviewIssue对象
        """
        return ReviewIssue(
            severity=str(data.get("severity", "info")).lower(),
            category=str(data.get("category", "quality")).lower(),
            message=str(data.get("message", "")),
            line=data.get("line"),
            suggestion=str(data.get("suggestion", "")),
            code_snippet=str(data.get("code_snippet", "")),
        )

    def _build_prompt(self, code: str, language: str,
                      rules: Optional[str] = None) -> str:
        """构建代码审查提示词

        Args:
            code: 要审查的代码
            language: 编程语言
            rules: 自定义审查规则

        Returns:
            构建好的提示词
        """
        system_prompt = (
            "你是一个专业的代码审查工具。请仔细审查以下代码，找出其中可能存在的问题。\n"
            "请从代码质量、安全性、性能和代码风格等方面进行分析。\n"
            "对每个发现的问题，请提供以下信息：\n"
            "- severity: 严重级别 (info/warning/error/critical)\n"
            "- category: 问题分类 (quality/security/performance/style)\n"
            "- message: 问题描述\n"
            "- line: 问题所在行号（可选）\n"
            "- suggestion: 修复建议\n"
            "- code_snippet: 相关代码片段（可选）\n\n"
            "请以JSON数组格式返回结果，例如：\n"
            '[{"severity": "warning", "category": "security", "message": "存在SQL注入风险", '
            '"line": 10, "suggestion": "使用参数化查询", "code_snippet": "query = f\\"SELECT * FROM users WHERE id={user_id}\\""}]\n'
        )

        user_prompt = f"编程语言: {language}\n\n```{language}\n{code}\n```"

        if rules:
            user_prompt += f"\n\n自定义审查规则:\n{rules}"

        return system_prompt, user_prompt

    @abstractmethod
    def _send_request(self, system_prompt: str, user_prompt: str) -> str:
        """发送请求到LLM API

        Args:
            system_prompt: 系统提示词
            user_prompt: 用户提示词

        Returns:
            LLM的响应文本
        """
        ...
