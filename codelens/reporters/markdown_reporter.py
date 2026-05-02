"""
Markdown报告生成器模块

将审查结果以Markdown格式输出。
"""

from typing import Any, Dict, List, Optional

from .base import BaseReporter


class MarkdownReporter(BaseReporter):
    """Markdown格式报告生成器

    将审查结果输出为Markdown格式，便于阅读和分享。
    """

    def generate(self, results: List[Dict[str, Any]], summary: Optional[Dict[str, Any]] = None) -> str:
        """生成Markdown格式报告

        Args:
            results: 审查结果列表
            summary: 审查摘要信息

        Returns:
            Markdown格式的报告文本
        """
        lines: List[str] = []

        # 标题
        lines.append("# CodeLens 代码审查报告\n")

        # 摘要信息
        if summary:
            lines.append("## 审查摘要\n")
            lines.append(f"- **审查时间**: {summary.get('timestamp', 'N/A')}")
            lines.append(f"- **审查文件数**: {summary.get('files_count', 0)}")
            lines.append(f"- **总问题数**: {summary.get('total_issues', len(results))}")
            lines.append(f"- **LLM提供商**: {summary.get('provider', 'N/A')}")
            lines.append(f"- **模型**: {summary.get('model', 'N/A')}")
            lines.append("")

        # 严重级别统计
        severity_counts = self._count_severity(results)
        lines.append("## 问题统计\n")
        lines.append("| 严重级别 | 数量 |")
        lines.append("|:---------|:----:|")
        severity_names = {"critical": "严重", "error": "错误", "warning": "警告", "info": "信息"}
        for severity in ["critical", "error", "warning", "info"]:
            count = severity_counts.get(severity, 0)
            lines.append(f"| {severity_names.get(severity, severity)} | {count} |")
        lines.append("")

        if not results:
            lines.append("## 审查结果\n")
            lines.append("**未发现问题。** 代码质量良好！\n")
            return "\n".join(lines)

        # 按分类分组
        categories = self._group_by_category(results)
        category_names = {
            "security": "安全问题",
            "quality": "代码质量",
            "performance": "性能优化",
            "style": "代码风格",
        }

        lines.append("## 审查结果\n")

        for category, issues in categories.items():
            category_title = category_names.get(category, category)
            lines.append(f"### {category_title} ({len(issues)}个问题)\n")

            for issue in issues:
                severity = issue.get("severity", "info").upper()
                message = issue.get("message", "")
                line = issue.get("line")
                file_path = issue.get("file", "")
                suggestion = issue.get("suggestion", "")
                code_snippet = issue.get("code_snippet", "")

                lines.append(f"#### [{severity}] {message}")
                if file_path:
                    location = f"`{file_path}`"
                    if line:
                        location += f" 第{line}行"
                    lines.append(f"- **位置**: {location}")
                elif line:
                    lines.append(f"- **行号**: {line}")

                if suggestion:
                    lines.append(f"- **建议**: {suggestion}")
                if code_snippet:
                    lines.append(f"- **代码**: `{code_snippet}`")

                lines.append("")

        return "\n".join(lines)

    def _count_severity(self, results: List[Dict[str, Any]]) -> Dict[str, int]:
        """统计各严重级别的问题数量

        Args:
            results: 审查结果列表

        Returns:
            各级别的问题数量字典
        """
        counts: Dict[str, int] = {"info": 0, "warning": 0, "error": 0, "critical": 0}
        for result in results:
            severity = result.get("severity", "info").lower()
            if severity in counts:
                counts[severity] += 1
        return counts

    def _group_by_category(self, results: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """按分类分组问题

        Args:
            results: 审查结果列表

        Returns:
            按分类分组的问题字典
        """
        groups: Dict[str, List[Dict[str, Any]]] = {}
        for result in results:
            category = result.get("category", "quality").lower()
            if category not in groups:
                groups[category] = []
            groups[category].append(result)
        return groups
