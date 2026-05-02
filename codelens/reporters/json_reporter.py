"""
JSON报告生成器模块

将审查结果以JSON格式输出。
"""

import json
from typing import Any, Dict, List, Optional

from .base import BaseReporter


class JSONReporter(BaseReporter):
    """JSON格式报告生成器

    将审查结果输出为结构化的JSON格式，便于程序处理和集成。
    """

    def generate(self, results: List[Dict[str, Any]], summary: Optional[Dict[str, Any]] = None) -> str:
        """生成JSON格式报告

        Args:
            results: 审查结果列表
            summary: 审查摘要信息

        Returns:
            JSON格式的报告文本
        """
        output: Dict[str, Any] = {}

        if summary:
            output["summary"] = summary

        output["results"] = results
        output["total_issues"] = len(results)

        # 按严重级别统计
        severity_counts: Dict[str, int] = {"info": 0, "warning": 0, "error": 0, "critical": 0}
        for result in results:
            severity = result.get("severity", "info").lower()
            if severity in severity_counts:
                severity_counts[severity] += 1

        output["severity_counts"] = severity_counts

        # 按分类统计
        category_counts: Dict[str, int] = {}
        for result in results:
            category = result.get("category", "quality").lower()
            category_counts[category] = category_counts.get(category, 0) + 1

        output["category_counts"] = category_counts

        return json.dumps(output, ensure_ascii=False, indent=2)
