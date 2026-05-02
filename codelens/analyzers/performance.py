"""
性能优化建议模块

检查代码中的性能问题，包括不必要的循环嵌套、
大列表内存问题、字符串拼接优化等。
"""

import re
from typing import Dict, List


class PerformanceAnalyzer:
    """性能优化分析器

    检查代码中的性能问题，包括：
    - 不必要的循环嵌套
    - 大列表内存问题
    - 字符串拼接优化
    - 不必要的数据类型转换
    - 低效的集合操作
    """

    # 性能问题模式
    PERFORMANCE_PATTERNS: List[Dict] = [
        {
            "pattern": re.compile(r'\w+\s*\+\s*=\s*["\']', re.MULTILINE),
            "severity": "info",
            "message": "循环中使用字符串拼接（+=）效率较低",
            "suggestion": "使用列表收集字符串，最后用''.join()拼接",
        },
        {
            "pattern": re.compile(r'for\s+\w+\s+in\s+range\s*\(\s*len\s*\(\s*(\w+)\s*\)\s*\)'),
            "severity": "info",
            "message": "使用range(len())遍历序列不够Pythonic",
            "suggestion": "直接遍历序列: for item in sequence，或使用enumerate()需要索引时",
        },
        {
            "pattern": re.compile(r'list\s*\(\s*range\s*\(\s*\d{5,}\s*\)\s*\)'),
            "severity": "warning",
            "message": "创建非常大的列表可能消耗大量内存",
            "suggestion": "考虑使用生成器（generator）或xrange（Python 2）来节省内存",
        },
        {
            "pattern": re.compile(r'\.append\s*\([^)]*\)\s*;?\s*\.append'),
            "severity": "info",
            "message": "多次append操作可以合并",
            "suggestion": "使用list.extend()一次性添加多个元素",
        },
        {
            "pattern": re.compile(r'for\s+\w+\s+in\s+\w+\s*:\s*\n\s+for\s+\w+\s+in\s+\w+\s*:'),
            "severity": "info",
            "message": "嵌套循环可能导致性能问题（O(n^2)或更高复杂度）",
            "suggestion": "考虑使用字典/集合优化查找，或使用更高效的算法",
        },
        {
            "pattern": re.compile(r'in\s+\[.*\]', re.MULTILINE),
            "severity": "info",
            "message": "在列表中进行in操作的时间复杂度为O(n)",
            "suggestion": "如果频繁查找，将列表转换为集合(set)以提高查找效率",
        },
        {
            "pattern": re.compile(r'time\.sleep\s*\(\s*[01]\s*\)'),
            "severity": "info",
            "message": "频繁的短时间sleep可能影响性能",
            "suggestion": "考虑使用异步IO或事件驱动的方式替代轮询",
        },
        {
            "pattern": re.compile(r'global\s+\w+'),
            "severity": "info",
            "message": "使用全局变量可能影响性能和可维护性",
            "suggestion": "将全局变量封装为类属性或通过参数传递",
        },
    ]

    def analyze(self, code: str, language: str = "python") -> List[Dict]:
        """分析代码性能

        Args:
            code: 源代码
            language: 编程语言

        Returns:
            问题列表
        """
        issues: List[Dict] = []
        lines = code.split("\n")

        issues.extend(self._check_pattern_based(code, lines))
        issues.extend(self._check_string_concatenation_in_loop(lines))
        issues.extend(self._check_inefficient_data_structures(code, lines))

        return issues

    def _check_pattern_based(self, code: str, lines: List[str]) -> List[Dict]:
        """基于正则模式的性能检查

        Args:
            code: 完整源代码
            lines: 代码行列表

        Returns:
            问题列表
        """
        issues: List[Dict] = []

        for perf_def in self.PERFORMANCE_PATTERNS:
            for match in perf_def["pattern"].finditer(code):
                # 计算行号
                line_num = code[:match.start()].count("\n") + 1

                # 跳过注释行
                if line_num <= len(lines):
                    stripped = lines[line_num - 1].strip()
                    if stripped.startswith(("#", "//")):
                        continue

                issues.append({
                    "severity": perf_def["severity"],
                    "category": "performance",
                    "message": perf_def["message"],
                    "line": line_num,
                    "suggestion": perf_def["suggestion"],
                    "code_snippet": match.group(0)[:80],
                })

        return issues

    def _check_string_concatenation_in_loop(self, lines: List[str]) -> List[Dict]:
        """检查循环中的字符串拼接

        Args:
            lines: 代码行列表

        Returns:
            问题列表
        """
        issues: List[Dict] = []
        in_loop = False
        concat_count = 0
        loop_start_line = 0

        for i, line in enumerate(lines):
            stripped = line.strip()

            # 检测循环开始
            if re.match(r'(for|while)\s+', stripped):
                in_loop = True
                loop_start_line = i + 1
                concat_count = 0
            # 检测循环结束（简单估算：缩进回到循环层级）
            elif in_loop and stripped and not stripped.startswith(("#", "//")):
                if re.search(r'\+\s*=', stripped):
                    concat_count += 1
                elif not stripped[0].isspace() and i > loop_start_line:
                    # 循环结束
                    if concat_count >= 1:
                        issues.append({
                            "severity": "info",
                            "category": "performance",
                            "message": f"循环中发现{concat_count}次字符串拼接操作",
                            "line": loop_start_line,
                            "suggestion": "使用列表收集字符串，循环结束后用''.join()一次性拼接",
                            "code_snippet": lines[loop_start_line - 1].strip()[:80],
                        })
                    in_loop = False
                    concat_count = 0

        # 处理文件末尾仍在循环中的情况
        if in_loop and concat_count >= 1:
            issues.append({
                "severity": "info",
                "category": "performance",
                "message": f"循环中发现{concat_count}次字符串拼接操作",
                "line": loop_start_line,
                "suggestion": "使用列表收集字符串，循环结束后用''.join()一次性拼接",
                "code_snippet": lines[loop_start_line - 1].strip()[:80],
            })

        return issues

    def _check_inefficient_data_structures(self, code: str, lines: List[str]) -> List[Dict]:
        """检查低效的数据结构使用

        Args:
            code: 完整源代码
            lines: 代码行列表

        Returns:
            问题列表
        """
        issues: List[Dict] = []

        # 检查频繁的list.count()调用（O(n)操作）
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith(("#", "//")):
                continue

            if re.search(r'\w+\.count\s*\(', stripped):
                issues.append({
                    "severity": "info",
                    "category": "performance",
                    "message": "list.count()的时间复杂度为O(n)",
                    "line": i + 1,
                    "suggestion": "如果需要频繁计数，考虑使用collections.Counter",
                    "code_snippet": stripped[:80],
                })

            # 检查在循环中使用list.index()
            if re.search(r'\w+\.index\s*\(', stripped):
                issues.append({
                    "severity": "info",
                    "category": "performance",
                    "message": "list.index()的时间复杂度为O(n)，在循环中使用可能导致O(n^2)",
                    "line": i + 1,
                    "suggestion": "考虑使用字典来建立值到索引的映射",
                    "code_snippet": stripped[:80],
                })

        return issues
