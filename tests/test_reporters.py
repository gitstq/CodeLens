"""
报告生成器测试模块

测试各报告生成器的输出功能。
"""

import json
import os
import sys
import tempfile
import unittest

# 将项目根目录添加到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from codelens.reporters.base import BaseReporter
from codelens.reporters.json_reporter import JSONReporter
from codelens.reporters.markdown_reporter import MarkdownReporter
from codelens.reporters.html_reporter import HTMLReporter


# 测试用的审查结果数据
SAMPLE_RESULTS = [
    {
        "severity": "error",
        "category": "security",
        "message": "存在SQL注入风险",
        "file": "test.py",
        "line": 10,
        "suggestion": "使用参数化查询",
        "code_snippet": 'query = f"SELECT * FROM users WHERE id={user_id}"',
    },
    {
        "severity": "warning",
        "category": "quality",
        "message": "函数过长",
        "file": "test.py",
        "line": 5,
        "suggestion": "拆分函数",
        "code_snippet": "def long_function():",
    },
    {
        "severity": "info",
        "category": "style",
        "message": "行过长",
        "file": "test.py",
        "line": 20,
        "suggestion": "拆分长行",
        "code_snippet": "",
    },
]

SAMPLE_SUMMARY = {
    "timestamp": "2025-01-01 12:00:00",
    "files_count": 1,
    "total_issues": 3,
    "provider": "openai",
    "model": "gpt-4o-mini",
}


class TestJSONReporter(unittest.TestCase):
    """JSON报告生成器测试"""

    def setUp(self) -> None:
        """测试前准备"""
        self.reporter = JSONReporter()

    def test_generate_basic(self) -> None:
        """测试基本JSON报告生成"""
        report = self.reporter.generate(SAMPLE_RESULTS)
        data = json.loads(report)

        self.assertIn("results", data)
        self.assertIn("total_issues", data)
        self.assertIn("severity_counts", data)
        self.assertEqual(data["total_issues"], 3)
        self.assertEqual(len(data["results"]), 3)

    def test_generate_with_summary(self) -> None:
        """测试带摘要的JSON报告生成"""
        report = self.reporter.generate(SAMPLE_RESULTS, SAMPLE_SUMMARY)
        data = json.loads(report)

        self.assertIn("summary", data)
        self.assertEqual(data["summary"]["files_count"], 1)

    def test_generate_empty(self) -> None:
        """测试空结果的JSON报告生成"""
        report = self.reporter.generate([])
        data = json.loads(report)

        self.assertEqual(data["total_issues"], 0)
        self.assertEqual(len(data["results"]), 0)

    def test_severity_counts(self) -> None:
        """测试严重级别统计"""
        report = self.reporter.generate(SAMPLE_RESULTS)
        data = json.loads(report)

        counts = data["severity_counts"]
        self.assertEqual(counts["error"], 1)
        self.assertEqual(counts["warning"], 1)
        self.assertEqual(counts["info"], 1)

    def test_category_counts(self) -> None:
        """测试分类统计"""
        report = self.reporter.generate(SAMPLE_RESULTS)
        data = json.loads(report)

        counts = data["category_counts"]
        self.assertEqual(counts["security"], 1)
        self.assertEqual(counts["quality"], 1)
        self.assertEqual(counts["style"], 1)

    def test_output_to_file(self) -> None:
        """测试输出到文件"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_path = f.name

        try:
            self.reporter.output(SAMPLE_RESULTS, SAMPLE_SUMMARY, output_file=temp_path)
            self.assertTrue(os.path.exists(temp_path))

            with open(temp_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.assertEqual(data["total_issues"], 3)
        finally:
            os.unlink(temp_path)


class TestMarkdownReporter(unittest.TestCase):
    """Markdown报告生成器测试"""

    def setUp(self) -> None:
        """测试前准备"""
        self.reporter = MarkdownReporter()

    def test_generate_basic(self) -> None:
        """测试基本Markdown报告生成"""
        report = self.reporter.generate(SAMPLE_RESULTS)

        self.assertIn("# CodeLens", report)
        self.assertIn("SQL注入", report)
        self.assertIn("函数过长", report)
        self.assertIn("行过长", report)

    def test_generate_with_summary(self) -> None:
        """测试带摘要的Markdown报告生成"""
        report = self.reporter.generate(SAMPLE_RESULTS, SAMPLE_SUMMARY)

        self.assertIn("审查摘要", report)
        self.assertIn("2025-01-01", report)

    def test_generate_empty(self) -> None:
        """测试空结果的Markdown报告生成"""
        report = self.reporter.generate([])

        self.assertIn("未发现问题", report)

    def test_severity_table(self) -> None:
        """测试严重级别统计表格"""
        report = self.reporter.generate(SAMPLE_RESULTS)

        self.assertIn("严重", report)
        self.assertIn("错误", report)
        self.assertIn("警告", report)
        self.assertIn("信息", report)

    def test_category_sections(self) -> None:
        """测试分类区域"""
        report = self.reporter.generate(SAMPLE_RESULTS)

        self.assertIn("安全问题", report)
        self.assertIn("代码质量", report)
        self.assertIn("代码风格", report)

    def test_output_to_file(self) -> None:
        """测试输出到文件"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            temp_path = f.name

        try:
            self.reporter.output(SAMPLE_RESULTS, output_file=temp_path)
            self.assertTrue(os.path.exists(temp_path))

            with open(temp_path, 'r', encoding='utf-8') as f:
                content = f.read()
            self.assertIn("CodeLens", content)
        finally:
            os.unlink(temp_path)


class TestHTMLReporter(unittest.TestCase):
    """HTML报告生成器测试"""

    def setUp(self) -> None:
        """测试前准备"""
        self.reporter = HTMLReporter()

    def test_generate_basic(self) -> None:
        """测试基本HTML报告生成"""
        report = self.reporter.generate(SAMPLE_RESULTS)

        self.assertIn("<!DOCTYPE html>", report)
        self.assertIn("CodeLens", report)
        self.assertIn("SQL注入", report)

    def test_generate_with_summary(self) -> None:
        """测试带摘要的HTML报告生成"""
        report = self.reporter.generate(SAMPLE_RESULTS, SAMPLE_SUMMARY)

        self.assertIn("2025-01-01", report)
        self.assertIn("openai", report)

    def test_generate_empty(self) -> None:
        """测试空结果的HTML报告生成"""
        report = self.reporter.generate([])

        self.assertIn("未发现问题", report)

    def test_html_escaping(self) -> None:
        """测试HTML特殊字符转义"""
        results_with_special = [
            {
                "severity": "info",
                "category": "quality",
                "message": "测试<script>alert('xss')</script>",
                "file": "test.py",
                "line": 1,
                "suggestion": "建议使用<div>标签",
                "code_snippet": "<script>",
            }
        ]
        report = self.reporter.generate(results_with_special)

        self.assertNotIn("<script>", report)  # 应该被转义
        self.assertIn("&lt;script&gt;", report)

    def test_severity_badges(self) -> None:
        """测试严重级别标签"""
        report = self.reporter.generate(SAMPLE_RESULTS)

        self.assertIn("severity-error", report)
        self.assertIn("severity-warning", report)
        self.assertIn("severity-info", report)

    def test_output_to_file(self) -> None:
        """测试输出到文件"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
            temp_path = f.name

        try:
            self.reporter.output(SAMPLE_RESULTS, output_file=temp_path)
            self.assertTrue(os.path.exists(temp_path))

            with open(temp_path, 'r', encoding='utf-8') as f:
                content = f.read()
            self.assertIn("<!DOCTYPE html>", content)
        finally:
            os.unlink(temp_path)


class TestBaseReporter(unittest.TestCase):
    """报告基类测试"""

    def test_no_color_mode(self) -> None:
        """测试禁用彩色模式"""
        reporter = JSONReporter(no_color=True)
        self.assertTrue(reporter.no_color)

    def test_severity_to_style(self) -> None:
        """测试严重级别到样式的映射"""
        reporter = JSONReporter()
        self.assertEqual(reporter._severity_to_style("info"), "blue")
        self.assertEqual(reporter._severity_to_style("warning"), "yellow")
        self.assertEqual(reporter._severity_to_style("error"), "red")
        self.assertEqual(reporter._severity_to_style("critical"), "bold red")


if __name__ == "__main__":
    unittest.main()
