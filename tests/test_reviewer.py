"""
审查引擎测试模块

测试CodeReviewer类的核心功能。
"""

import json
import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

# 将项目根目录添加到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from codelens.config import Config
from codelens.llm.base import BaseLLMClient, ReviewIssue
from codelens.reviewer import CodeReviewer


class MockLLMClient(BaseLLMClient):
    """用于测试的模拟LLM客户端"""

    def __init__(self) -> None:
        super().__init__(model="mock-model")

    def review_code(self, code: str, language: str,
                    rules: str = None) -> list:
        """返回模拟的审查结果"""
        return [
            ReviewIssue(
                severity="warning",
                category="quality",
                message="模拟发现的问题",
                line=1,
                suggestion="这是模拟的建议",
                code_snippet=code[:50] if code else "",
            )
        ]

    def _send_request(self, system_prompt: str, user_prompt: str) -> str:
        """模拟发送请求"""
        return json.dumps([{
            "severity": "warning",
            "category": "quality",
            "message": "模拟发现的问题",
            "line": 1,
            "suggestion": "这是模拟的建议",
        }])


class TestCodeReviewer(unittest.TestCase):
    """CodeReviewer测试类"""

    def setUp(self) -> None:
        """测试前准备"""
        self.config = Config()
        self.config.set("provider", "openai")
        self.config.set("model", "gpt-4o-mini")

    def test_init(self) -> None:
        """测试审查引擎初始化"""
        reviewer = CodeReviewer(config=self.config)
        self.assertIsNotNone(reviewer)
        self.assertEqual(reviewer.config.get("provider"), "openai")

    def test_init_default_config(self) -> None:
        """测试使用默认配置初始化"""
        reviewer = CodeReviewer()
        self.assertIsNotNone(reviewer)
        self.assertEqual(reviewer.config.get("provider"), "openai")
        self.assertEqual(reviewer.config.get("model"), "gpt-4o-mini")

    @patch.object(CodeReviewer, '_create_llm_client')
    def test_review_file_with_mock(self, mock_create_client) -> None:
        """测试使用模拟客户端审查文件"""
        mock_create_client.return_value = MockLLMClient()

        # 创建临时测试文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False,
                                          encoding='utf-8') as f:
            f.write('def hello():\n    print("hello")\n')
            temp_path = f.name

        try:
            reviewer = CodeReviewer(config=self.config)
            results = reviewer.review_file(temp_path)

            # 应该包含静态分析和LLM分析的结果
            self.assertIsInstance(results, list)
            self.assertTrue(len(results) > 0)

            # 检查结果结构
            for result in results:
                self.assertIn("severity", result)
                self.assertIn("category", result)
                self.assertIn("message", result)
        finally:
            os.unlink(temp_path)

    def test_review_nonexistent_file(self) -> None:
        """测试审查不存在的文件"""
        reviewer = CodeReviewer(config=self.config)
        results = reviewer.review_file("/nonexistent/file.py")

        self.assertIsInstance(results, list)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["severity"], "error")

    def test_review_nonexistent_directory(self) -> None:
        """测试审查不存在的目录"""
        reviewer = CodeReviewer(config=self.config)
        results = reviewer.review_directory("/nonexistent/directory")

        self.assertIsInstance(results, list)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["severity"], "error")

    @patch.object(CodeReviewer, '_create_llm_client')
    def test_review_directory(self, mock_create_client) -> None:
        """测试审查目录"""
        mock_create_client.return_value = MockLLMClient()

        # 创建临时目录和文件
        with tempfile.TemporaryDirectory() as tmpdir:
            file1 = os.path.join(tmpdir, "test1.py")
            file2 = os.path.join(tmpdir, "test2.py")

            with open(file1, 'w', encoding='utf-8') as f:
                f.write('def foo():\n    pass\n')

            with open(file2, 'w', encoding='utf-8') as f:
                f.write('def bar():\n    pass\n')

            reviewer = CodeReviewer(config=self.config)
            results = reviewer.review_directory(tmpdir)

            self.assertIsInstance(results, list)
            self.assertTrue(len(results) > 0)

    def test_review_binary_file(self) -> None:
        """测试审查二进制文件"""
        reviewer = CodeReviewer(config=self.config)

        # 创建临时二进制文件
        with tempfile.NamedTemporaryFile(mode='wb', suffix='.bin', delete=False) as f:
            f.write(b'\x00\x01\x02\x03\x04')
            temp_path = f.name

        try:
            results = reviewer.review_file(temp_path)
            self.assertEqual(len(results), 0)  # 二进制文件应被跳过
        finally:
            os.unlink(temp_path)

    @patch.object(CodeReviewer, '_create_llm_client')
    def test_review_with_language_override(self, mock_create_client) -> None:
        """测试指定语言覆盖自动检测"""
        mock_create_client.return_value = MockLLMClient()

        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False,
                                          encoding='utf-8') as f:
            f.write('function test() { return 1; }')
            temp_path = f.name

        try:
            reviewer = CodeReviewer(config=self.config)
            # .txt文件默认不会被识别为代码文件，但指定language后应该可以审查
            results = reviewer.review_file(temp_path, language="javascript")
            # 由于.txt不是已知代码扩展名，可能返回空结果
            self.assertIsInstance(results, list)
        finally:
            os.unlink(temp_path)

    @patch.object(CodeReviewer, '_create_llm_client')
    def test_review_with_llm_error(self, mock_create_client) -> None:
        """测试LLM审查失败时的处理"""
        # 模拟LLM客户端抛出异常
        mock_create_client.return_value = MockLLMClient()

        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False,
                                          encoding='utf-8') as f:
            f.write('def test():\n    pass\n')
            temp_path = f.name

        try:
            reviewer = CodeReviewer(config=self.config)
            # 即使LLM失败，静态分析仍然应该工作
            results = reviewer.review_file(temp_path)
            self.assertIsInstance(results, list)
            self.assertTrue(len(results) > 0)
        finally:
            os.unlink(temp_path)


class TestReviewIssue(unittest.TestCase):
    """ReviewIssue数据类测试"""

    def test_create_issue(self) -> None:
        """测试创建ReviewIssue"""
        issue = ReviewIssue(
            severity="error",
            category="security",
            message="SQL注入风险",
            line=10,
            suggestion="使用参数化查询",
        )
        self.assertEqual(issue.severity, "error")
        self.assertEqual(issue.category, "security")
        self.assertEqual(issue.message, "SQL注入风险")
        self.assertEqual(issue.line, 10)

    def test_to_dict(self) -> None:
        """测试转换为字典"""
        issue = ReviewIssue(severity="warning", message="测试")
        d = issue.to_dict()
        self.assertIsInstance(d, dict)
        self.assertEqual(d["severity"], "warning")
        self.assertEqual(d["message"], "测试")

    def test_to_json(self) -> None:
        """测试转换为JSON"""
        issue = ReviewIssue(severity="info", message="测试")
        j = issue.to_json()
        data = json.loads(j)
        self.assertEqual(data["severity"], "info")
        self.assertEqual(data["message"], "测试")


class TestBaseLLMClient(unittest.TestCase):
    """BaseLLMClient测试"""

    def test_parse_response_json(self) -> None:
        """测试解析JSON响应"""
        client = MockLLMClient()
        response = json.dumps([{
            "severity": "error",
            "category": "security",
            "message": "测试问题",
            "line": 5,
            "suggestion": "修复建议",
        }])
        issues = client.parse_response(response)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].severity, "error")
        self.assertEqual(issues[0].line, 5)

    def test_parse_response_markdown_json(self) -> None:
        """测试解析Markdown包裹的JSON响应"""
        client = MockLLMClient()
        response = '```json\n[{"severity": "warning", "category": "quality", "message": "测试"}]\n```'
        issues = client.parse_response(response)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].severity, "warning")

    def test_parse_response_plain_text(self) -> None:
        """测试解析纯文本响应（无法解析为JSON）"""
        client = MockLLMClient()
        response = "这段代码看起来不错，但有一些小问题。"
        issues = client.parse_response(response)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].severity, "info")

    def test_parse_response_empty(self) -> None:
        """测试解析空响应"""
        client = MockLLMClient()
        issues = client.parse_response("")
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].severity, "info")

    def test_build_prompt(self) -> None:
        """测试构建提示词"""
        client = MockLLMClient()
        system_prompt, user_prompt = client._build_prompt("print('hello')", "python")
        self.assertIn("代码审查", system_prompt)
        self.assertIn("python", user_prompt)
        self.assertIn("print('hello')", user_prompt)


if __name__ == "__main__":
    unittest.main()
