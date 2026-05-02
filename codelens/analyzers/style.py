"""
代码风格检查模块

检查代码风格问题，包括命名规范、缺少docstring、过长行等。
"""

import re
from typing import Dict, List


class StyleAnalyzer:
    """代码风格分析器

    检查代码风格问题，包括：
    - 命名规范（变量、函数、类）
    - 缺少docstring
    - 过长的行
    - 多余的空行
    - 尾部空格
    - 文件末尾缺少换行
    """

    # 最大行长度
    MAX_LINE_LENGTH = 120
    # 最大连续空行数
    MAX_BLANK_LINES = 2

    # Python命名规范
    NAMING_PATTERNS: Dict[str, Dict[str, re.Pattern]] = {
        "function": {
            "pattern": re.compile(r"^\s*def\s+([A-Za-z_]\w*)\s*\("),
            "expected": "snake_case（小写字母+下划线）",
            "check": re.compile(r"^[a-z_][a-z0-9_]*$"),
        },
        "class": {
            "pattern": re.compile(r"^\s*class\s+([A-Za-z_]\w*)"),
            "expected": "PascalCase（大驼峰）",
            "check": re.compile(r"^[A-Z][a-zA-Z0-9]*$"),
        },
        "variable": {
            "pattern": re.compile(r"^\s*([A-Za-z_]\w*)\s*=\s*"),
            "expected": "snake_case（小写字母+下划线）",
            "check": re.compile(r"^[a-z_][a-z0-9_]*$"),
            "exclude": {"for", "if", "while", "with", "return", "import", "from", "class", "def"},
        },
        "constant": {
            "pattern": re.compile(r"^\s*([A-Z_][A-Z0-9_]*)\s*=\s*"),
            "expected": "UPPER_SNAKE_CASE（大写字母+下划线）",
            "check": re.compile(r"^[A-Z_][A-Z0-9_]*$"),
        },
    }

    def __init__(self, max_line_length: int = 120) -> None:
        """初始化风格分析器

        Args:
            max_line_length: 最大行长度
        """
        self.max_line_length = max_line_length

    def analyze(self, code: str, language: str = "python") -> List[Dict]:
        """分析代码风格

        Args:
            code: 源代码
            language: 编程语言

        Returns:
            问题列表
        """
        issues: List[Dict] = []
        lines = code.split("\n")

        if language == "python":
            issues.extend(self._check_naming_conventions(lines))
            issues.extend(self._check_missing_docstrings(code, lines))
        issues.extend(self._check_line_length(lines))
        issues.extend(self._check_trailing_whitespace(lines))
        issues.extend(self._check_blank_lines(lines))
        issues.extend(self._check_file_ending(code))

        return issues

    def _check_naming_conventions(self, lines: List[str]) -> List[Dict]:
        """检查命名规范

        Args:
            lines: 代码行列表

        Returns:
            问题列表
        """
        issues: List[Dict] = []

        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith(("#", "//", "\"\"\"", "'''")):
                continue

            # 检查函数命名
            func_match = self.NAMING_PATTERNS["function"]["pattern"].match(stripped)
            if func_match:
                name = func_match.group(1)
                if not self.NAMING_PATTERNS["function"]["check"].match(name):
                    # 排除特殊方法（__init__, __str__等）
                    if not (name.startswith("__") and name.endswith("__")):
                        issues.append({
                            "severity": "info",
                            "category": "style",
                            "message": f"函数名 '{name}' 不符合{self.NAMING_PATTERNS['function']['expected']}命名规范",
                            "line": i + 1,
                            "suggestion": f"建议将函数名改为snake_case格式",
                            "code_snippet": stripped[:80],
                        })
                continue

            # 检查类命名
            class_match = self.NAMING_PATTERNS["class"]["pattern"].match(stripped)
            if class_match:
                name = class_match.group(1)
                if not self.NAMING_PATTERNS["class"]["check"].match(name):
                    issues.append({
                        "severity": "info",
                        "category": "style",
                        "message": f"类名 '{name}' 不符合{self.NAMING_PATTERNS['class']['expected']}命名规范",
                        "line": i + 1,
                        "suggestion": "建议将类名改为PascalCase格式（大驼峰）",
                        "code_snippet": stripped[:80],
                    })
                continue

            # 检查变量命名（只检查简单的赋值语句）
            var_match = self.NAMING_PATTERNS["variable"]["pattern"].match(stripped)
            if var_match:
                name = var_match.group(1)
                if name in self.NAMING_PATTERNS["variable"]["exclude"]:
                    continue
                # 排除常量（全大写）
                if re.match(r"^[A-Z_][A-Z0-9_]*$", name):
                    continue
                # 排除类属性赋值（self.xxx）
                if "self." in stripped[:var_match.start() + len(name)]:
                    continue
                if not self.NAMING_PATTERNS["variable"]["check"].match(name):
                    issues.append({
                        "severity": "info",
                        "category": "style",
                        "message": f"变量名 '{name}' 不符合{self.NAMING_PATTERNS['variable']['expected']}命名规范",
                        "line": i + 1,
                        "suggestion": "建议将变量名改为snake_case格式",
                        "code_snippet": stripped[:80],
                    })

        return issues

    def _check_missing_docstrings(self, code: str, lines: List[str]) -> List[Dict]:
        """检查缺少docstring的函数和类

        Args:
            code: 完整源代码
            lines: 代码行列表

        Returns:
            问题列表
        """
        issues: List[Dict] = []

        # 查找所有函数和类定义
        func_pattern = re.compile(r"^\s*(def|class)\s+(\w+)", re.MULTILINE)

        for match in func_pattern.finditer(code):
            line_num = code[:match.start()].count("\n") + 1
            definition_type = match.group(1)
            name = match.group(2)

            # 跳过特殊方法（除了__init__）
            if name.startswith("__") and name.endswith("__") and name != "__init__":
                continue

            # 跳过私有方法（单下划线开头）
            if name.startswith("_") and not name.startswith("__"):
                continue

            # 检查定义后面是否有docstring
            # 获取定义行之后的内容
            after_def = code[match.end():]
            # 去除空白
            after_def_stripped = after_def.lstrip("\n").lstrip()

            has_docstring = False
            if after_def_stripped.startswith('"""') or after_def_stripped.startswith("'''"):
                has_docstring = True
            elif after_def_stripped.startswith('r"""') or after_def_stripped.startswith("r'''"):
                has_docstring = True

            if not has_docstring:
                type_name = "函数" if definition_type == "def" else "类"
                issues.append({
                    "severity": "info",
                    "category": "style",
                    "message": f"{type_name} '{name}' 缺少docstring",
                    "line": line_num,
                    "suggestion": f"为{type_name}添加docstring，说明其功能、参数和返回值",
                    "code_snippet": match.group(0).strip(),
                })

        return issues

    def _check_line_length(self, lines: List[str]) -> List[Dict]:
        """检查行长度

        Args:
            lines: 代码行列表

        Returns:
            问题列表
        """
        issues: List[Dict] = []

        for i, line in enumerate(lines):
            # 跳过注释中的长URL
            if "http://" in line or "https://" in line:
                continue

            if len(line) > self.max_line_length:
                issues.append({
                    "severity": "info",
                    "category": "style",
                    "message": f"行过长（{len(line)}字符），建议不超过{self.max_line_length}字符",
                    "line": i + 1,
                    "suggestion": "将长行拆分为多行，使用括号或反斜杠续行",
                    "code_snippet": line[:80] + "...",
                })

        return issues

    def _check_trailing_whitespace(self, lines: List[str]) -> List[Dict]:
        """检查尾部空格

        Args:
            lines: 代码行列表

        Returns:
            问题列表
        """
        issues: List[Dict] = []

        for i, line in enumerate(lines):
            if line != line.rstrip():
                issues.append({
                    "severity": "info",
                    "category": "style",
                    "message": "行末有多余的空白字符",
                    "line": i + 1,
                    "suggestion": "删除行末的空格和制表符",
                    "code_snippet": line.rstrip() + " <--",
                })

        return issues

    def _check_blank_lines(self, lines: List[str]) -> List[Dict]:
        """检查连续空行

        Args:
            lines: 代码行列表

        Returns:
            问题列表
        """
        issues: List[Dict] = []
        blank_count = 0
        blank_start = 0

        for i, line in enumerate(lines):
            if not line.strip():
                if blank_count == 0:
                    blank_start = i + 1
                blank_count += 1
            else:
                if blank_count > self.MAX_BLANK_LINES:
                    issues.append({
                        "severity": "info",
                        "category": "style",
                        "message": f"连续{blank_count}个空行，建议不超过{self.MAX_BLANK_LINES}个",
                        "line": blank_start,
                        "suggestion": f"减少连续空行数量，最多保留{self.MAX_BLANK_LINES}个",
                        "code_snippet": "",
                    })
                blank_count = 0

        # 检查文件末尾的空行
        if blank_count > self.MAX_BLANK_LINES:
            issues.append({
                "severity": "info",
                "category": "style",
                "message": f"文件末尾有{blank_count}个连续空行",
                "line": blank_start,
                "suggestion": f"减少文件末尾的空行，最多保留{self.MAX_BLANK_LINES}个",
                "code_snippet": "",
            })

        return issues

    def _check_file_ending(self, code: str) -> List[Dict]:
        """检查文件末尾是否有换行符

        Args:
            code: 完整源代码

        Returns:
            问题列表
        """
        issues: List[Dict] = []

        if code and not code.endswith("\n"):
            issues.append({
                "severity": "info",
                "category": "style",
                "message": "文件末尾缺少换行符",
                "line": code.count("\n") + 1,
                "suggestion": "在文件末尾添加一个空行（符合POSIX标准）",
                "code_snippet": "",
            })

        return issues
