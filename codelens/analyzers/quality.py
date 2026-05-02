"""
代码质量分析模块

检查函数长度、圈复杂度（简单估算）、重复代码等质量问题。
"""

import re
from typing import Dict, List


class QualityAnalyzer:
    """代码质量分析器

    检查代码中的质量问题，包括：
    - 函数/方法过长
    - 圈复杂度过高
    - 重复代码片段
    - 过深的嵌套层级
    """

    # 函数定义的正则表达式（支持多种语言风格）
    FUNCTION_PATTERNS: Dict[str, re.Pattern] = {
        "python": re.compile(r"^\s*def\s+\w+\s*\(", re.MULTILINE),
        "javascript": re.compile(r"(?:function\s+\w+\s*\(|(?:const|let|var)\s+\w+\s*=\s*(?:async\s+)?(?:function|\([^)]*\)\s*=>))", re.MULTILINE),
        "java": re.compile(r"(?:public|private|protected|static|\s)+[\w<>\[\]]+\s+\w+\s*\(", re.MULTILINE),
        "go": re.compile(r"func\s+(?:\([^)]*\)\s*)?\w+\s*\(", re.MULTILINE),
        "rust": re.compile(r"(?:pub\s+)?fn\s+\w+\s*[<(]", re.MULTILINE),
        "default": re.compile(r"(?:function|def|fn|func|sub|proc)\s+\w+\s*\(", re.MULTILINE),
    }

    # 控制流关键字（用于估算圈复杂度）
    CONTROL_FLOW_KEYWORDS = [
        "if", "elif", "else", "for", "while", "case", "catch",
        "except", "finally", "and", "or", "&&", "||",
        "?", "try", "with", "switch",
    ]

    def __init__(self, max_function_length: int = 50,
                 max_complexity: int = 10,
                 max_nesting: int = 4) -> None:
        """初始化质量分析器

        Args:
            max_function_length: 函数最大行数
            max_complexity: 最大圈复杂度
            max_nesting: 最大嵌套层级
        """
        self.max_function_length = max_function_length
        self.max_complexity = max_complexity
        self.max_nesting = max_nesting

    def analyze(self, code: str, language: str = "python") -> List[Dict]:
        """分析代码质量

        Args:
            code: 源代码
            language: 编程语言

        Returns:
            问题列表
        """
        issues: List[Dict] = []
        lines = code.split("\n")

        issues.extend(self._check_function_length(code, language))
        issues.extend(self._check_complexity(code, language))
        issues.extend(self._check_nesting_depth(lines))
        issues.extend(self._check_duplicate_code(code))

        return issues

    def _check_function_length(self, code: str, language: str) -> List[Dict]:
        """检查函数长度

        Args:
            code: 源代码
            language: 编程语言

        Returns:
            问题列表
        """
        issues: List[Dict] = []
        pattern = self.FUNCTION_PATTERNS.get(language, self.FUNCTION_PATTERNS["default"])

        for match in pattern.finditer(code):
            func_start = code[:match.start()].count("\n") + 1
            # 简单估算函数长度：找到下一个同级函数定义或文件末尾
            remaining_code = code[match.end():]
            next_func = pattern.search(remaining_code)

            if next_func:
                func_code = remaining_code[:next_func.start()]
            else:
                func_code = remaining_code

            func_lines = func_code.split("\n")
            # 去除空行和注释行
            actual_lines = [
                line for line in func_lines
                if line.strip() and not line.strip().startswith(("#", "//", "/*", "*"))
            ]

            if len(actual_lines) > self.max_function_length:
                issues.append({
                    "severity": "warning",
                    "category": "quality",
                    "message": f"函数过长（{len(actual_lines)}行），建议不超过{self.max_function_length}行",
                    "line": func_start,
                    "suggestion": "考虑将函数拆分为多个较小的函数，每个函数只做一件事",
                    "code_snippet": match.group(0).strip(),
                })

        return issues

    def _check_complexity(self, code: str, language: str) -> List[Dict]:
        """检查圈复杂度（简单估算）

        通过统计控制流关键字数量来估算圈复杂度。

        Args:
            code: 源代码
            language: 编程语言

        Returns:
            问题列表
        """
        issues: List[Dict] = []

        # 按函数分割代码
        pattern = self.FUNCTION_PATTERNS.get(language, self.FUNCTION_PATTERNS["default"])
        functions = list(pattern.finditer(code))

        if not functions:
            # 整个文件作为一个单元检查
            complexity = self._estimate_complexity(code)
            if complexity > self.max_complexity:
                issues.append({
                    "severity": "warning",
                    "category": "quality",
                    "message": f"代码圈复杂度过高（估算值: {complexity}），建议不超过{self.max_complexity}",
                    "line": 1,
                    "suggestion": "减少条件分支，使用早返回、策略模式或表驱动方法来降低复杂度",
                    "code_snippet": "",
                })
            return issues

        for i, match in enumerate(functions):
            func_start_line = code[:match.start()].count("\n") + 1
            func_name = match.group(0).strip()

            # 获取函数体
            if i + 1 < len(functions):
                func_body = code[match.end():functions[i + 1].start()]
            else:
                func_body = code[match.end():]

            complexity = self._estimate_complexity(func_body)
            if complexity > self.max_complexity:
                issues.append({
                    "severity": "warning",
                    "category": "quality",
                    "message": f"函数 {func_name} 圈复杂度过高（估算值: {complexity}），建议不超过{self.max_complexity}",
                    "line": func_start_line,
                    "suggestion": "减少条件分支，使用早返回、策略模式或表驱动方法来降低复杂度",
                    "code_snippet": func_name,
                })

        return issues

    def _estimate_complexity(self, code: str) -> int:
        """估算代码的圈复杂度

        Args:
            code: 代码文本

        Returns:
            估算的圈复杂度值
        """
        complexity = 1  # 基础复杂度
        lines = code.split("\n")

        for line in lines:
            stripped = line.strip()
            # 跳过注释和空行
            if not stripped or stripped.startswith(("#", "//", "/*", "*", "\"\"\"", "'''")):
                continue

            for keyword in self.CONTROL_FLOW_KEYWORDS:
                # 使用单词边界匹配，避免匹配到变量名中的关键字
                if re.search(rf"\b{re.escape(keyword)}\b", stripped):
                    complexity += 1
                    break  # 每行只计一次

        return complexity

    def _check_nesting_depth(self, lines: List[str]) -> List[Dict]:
        """检查代码嵌套深度

        Args:
            lines: 代码行列表

        Returns:
            问题列表
        """
        issues: List[Dict] = []
        # 简单的缩进层级估算
        indent_markers = {"python": 4, "default": 2}

        for i, line in enumerate(lines):
            stripped = line.strip()
            if not stripped or stripped.startswith(("#", "//", "/*", "*")):
                continue

            # 计算缩进层级
            leading_spaces = len(line) - len(line.lstrip())
            indent_size = indent_markers.get("python", indent_markers["default"])
            nesting = leading_spaces // indent_size

            if nesting > self.max_nesting:
                issues.append({
                    "severity": "info",
                    "category": "quality",
                    "message": f"代码嵌套层级过深（{nesting}层），建议不超过{self.max_nesting}层",
                    "line": i + 1,
                    "suggestion": "使用早返回（guard clause）或提取方法来减少嵌套",
                    "code_snippet": stripped[:80],
                })

        return issues

    def _check_duplicate_code(self, code: str, min_lines: int = 6) -> List[Dict]:
        """检查重复代码片段

        Args:
            code: 源代码
            min_lines: 最小重复行数

        Returns:
            问题列表
        """
        issues: List[Dict] = []
        lines = code.split("\n")

        # 简单的连续行重复检测
        seen_blocks: Dict[str, int] = {}

        for i in range(len(lines) - min_lines + 1):
            block = "\n".join(lines[i:i + min_lines])
            # 标准化：去除空行和纯注释行
            normalized_lines = [
                l.strip() for l in lines[i:i + min_lines]
                if l.strip() and not l.strip().startswith(("#", "//"))
            ]
            if len(normalized_lines) < min_lines // 2:
                continue

            normalized = "\n".join(normalized_lines)
            if not normalized:
                continue

            if normalized in seen_blocks:
                issues.append({
                    "severity": "info",
                    "category": "quality",
                    "message": f"发现重复代码片段（第{seen_blocks[normalized]}行和第{i + 1}行）",
                    "line": i + 1,
                    "suggestion": "将重复代码提取为公共函数或方法",
                    "code_snippet": normalized_lines[0][:80] if normalized_lines else "",
                })
            else:
                seen_blocks[normalized] = i + 1

        return issues
