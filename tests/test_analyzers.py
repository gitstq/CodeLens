"""
静态分析器测试模块

测试各静态分析器的检测功能。
"""

import os
import sys
import unittest

# 将项目根目录添加到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from codelens.analyzers.quality import QualityAnalyzer
from codelens.analyzers.security import SecurityAnalyzer
from codelens.analyzers.performance import PerformanceAnalyzer
from codelens.analyzers.style import StyleAnalyzer


class TestQualityAnalyzer(unittest.TestCase):
    """代码质量分析器测试"""

    def setUp(self) -> None:
        """测试前准备"""
        self.analyzer = QualityAnalyzer(
            max_function_length=10,
            max_complexity=5,
            max_nesting=3,
        )

    def test_long_function_detection(self) -> None:
        """测试长函数检测"""
        code = """
def long_function():
    x = 1
    y = 2
    z = 3
    a = 4
    b = 5
    c = 6
    d = 7
    e = 8
    f = 9
    g = 10
    h = 11
    i = 12
    return x + y + z + a + b + c + d + e + f + g + h + i
"""
        issues = self.analyzer.analyze(code, "python")
        long_func_issues = [i for i in issues if "函数过长" in i["message"]]
        self.assertTrue(len(long_func_issues) > 0)

    def test_complexity_detection(self) -> None:
        """测试圈复杂度检测"""
        code = """
def complex_func(x):
    if x > 0:
        if x > 10:
            if x > 100:
                if x > 1000:
                    return "big"
                else:
                    return "medium"
            else:
                return "small"
        else:
            return "tiny"
    else:
        return "negative"
"""
        issues = self.analyzer.analyze(code, "python")
        complexity_issues = [i for i in issues if "复杂度" in i["message"]]
        self.assertTrue(len(complexity_issues) > 0)

    def test_deep_nesting_detection(self) -> None:
        """测试深层嵌套检测"""
        code = """
def nested():
    if True:
        if True:
            if True:
                if True:
                    if True:
                        pass
"""
        issues = self.analyzer.analyze(code, "python")
        nesting_issues = [i for i in issues if "嵌套" in i["message"]]
        self.assertTrue(len(nesting_issues) > 0)

    def test_duplicate_code_detection(self) -> None:
        """测试重复代码检测"""
        code = """
def func_a():
    x = 1
    y = 2
    z = x + y
    return z

def func_b():
    x = 1
    y = 2
    z = x + y
    return z
"""
        issues = self.analyzer.analyze(code, "python")
        duplicate_issues = [i for i in issues if "重复" in i["message"]]
        self.assertTrue(len(duplicate_issues) > 0)

    def test_clean_code(self) -> None:
        """测试干净代码（不应有问题）"""
        code = """
def add(a, b):
    return a + b
"""
        issues = self.analyzer.analyze(code, "python")
        # 干净代码应该没有warning或error级别的问题
        serious_issues = [i for i in issues if i["severity"] in ("warning", "error")]
        self.assertEqual(len(serious_issues), 0)


class TestSecurityAnalyzer(unittest.TestCase):
    """安全分析器测试"""

    def setUp(self) -> None:
        """测试前准备"""
        self.analyzer = SecurityAnalyzer()

    def test_hardcoded_password(self) -> None:
        """测试硬编码密码检测"""
        code = """
password = "mysecretpassword123"
api_key = "sk-1234567890abcdef"
"""
        issues = self.analyzer.analyze(code, "python")
        secret_issues = [i for i in issues if "硬编码" in i["message"]]
        self.assertTrue(len(secret_issues) > 0)

    def test_sql_injection(self) -> None:
        """测试SQL注入检测"""
        code = """
def get_user(user_id):
    query = f"SELECT * FROM users WHERE id={user_id}"
    cursor.execute(query)
"""
        issues = self.analyzer.analyze(code, "python")
        sql_issues = [i for i in issues if "SQL注入" in i["message"]]
        self.assertTrue(len(sql_issues) > 0)

    def test_eval_detection(self) -> None:
        """测试eval检测"""
        code = """
def process(data):
    result = eval(data)
    return result
"""
        issues = self.analyzer.analyze(code, "python")
        eval_issues = [i for i in issues if "eval" in i["message"]]
        self.assertTrue(len(eval_issues) > 0)

    def test_pickle_detection(self) -> None:
        """测试pickle反序列化检测"""
        code = """
import pickle
data = pickle.loads(user_input)
"""
        issues = self.analyzer.analyze(code, "python")
        pickle_issues = [i for i in issues if "pickle" in i["message"]]
        self.assertTrue(len(pickle_issues) > 0)

    def test_command_injection(self) -> None:
        """测试命令注入检测"""
        code = """
import os
user_input = "test"
os.system(f"echo {user_input}")
"""
        issues = self.analyzer.analyze(code, "python")
        cmd_issues = [i for i in issues if "命令注入" in i["message"]]
        self.assertTrue(len(cmd_issues) > 0)

    def test_safe_code(self) -> None:
        """测试安全代码（不应有安全问题）"""
        code = """
import os
password = os.environ.get("DB_PASSWORD")
cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
"""
        issues = self.analyzer.analyze(code, "python")
        serious_issues = [i for i in issues if i["severity"] in ("error", "critical")]
        self.assertEqual(len(serious_issues), 0)


class TestPerformanceAnalyzer(unittest.TestCase):
    """性能分析器测试"""

    def setUp(self) -> None:
        """测试前准备"""
        self.analyzer = PerformanceAnalyzer()

    def test_string_concatenation(self) -> None:
        """测试字符串拼接检测"""
        code = """
result = ""
for i in range(100):
    result += str(i)
"""
        issues = self.analyzer.analyze(code, "python")
        concat_issues = [i for i in issues if "字符串拼接" in i["message"]]
        self.assertTrue(len(concat_issues) > 0)

    def test_range_len_detection(self) -> None:
        """测试range(len())检测"""
        code = """
items = [1, 2, 3]
for i in range(len(items)):
    print(items[i])
"""
        issues = self.analyzer.analyze(code, "python")
        range_issues = [i for i in issues if "range(len())" in i["message"]]
        self.assertTrue(len(range_issues) > 0)

    def test_large_list_creation(self) -> None:
        """测试大列表创建检测"""
        code = """
big_list = list(range(100000))
"""
        issues = self.analyzer.analyze(code, "python")
        memory_issues = [i for i in issues if "内存" in i["message"]]
        self.assertTrue(len(memory_issues) > 0)

    def test_list_in_operation(self) -> None:
        """测试列表in操作检测"""
        code = """
if 3 in [1, 2, 3, 4, 5]:
    pass
"""
        issues = self.analyzer.analyze(code, "python")
        in_issues = [i for i in issues if "O(n)" in i["message"]]
        self.assertTrue(len(in_issues) > 0)


class TestStyleAnalyzer(unittest.TestCase):
    """代码风格分析器测试"""

    def setUp(self) -> None:
        """测试前准备"""
        self.analyzer = StyleAnalyzer(max_line_length=80)

    def test_long_line_detection(self) -> None:
        """测试长行检测"""
        code = "x = " + "a" * 100 + "\n"
        issues = self.analyzer.analyze(code, "python")
        long_line_issues = [i for i in issues if "行过长" in i["message"]]
        self.assertTrue(len(long_line_issues) > 0)

    def test_trailing_whitespace(self) -> None:
        """测试尾部空格检测"""
        code = "x = 1   \ny = 2\n"
        issues = self.analyzer.analyze(code, "python")
        ws_issues = [i for i in issues if "空白字符" in i["message"]]
        self.assertTrue(len(ws_issues) > 0)

    def test_missing_docstring(self) -> None:
        """测试缺少docstring检测"""
        code = """
def my_function():
    pass

class MyClass:
    pass
"""
        issues = self.analyzer.analyze(code, "python")
        docstring_issues = [i for i in issues if "docstring" in i["message"]]
        self.assertTrue(len(docstring_issues) > 0)

    def test_naming_convention(self) -> None:
        """测试命名规范检测"""
        code = """
def MyFunction():
    pass

def my_function():
    pass
"""
        issues = self.analyzer.analyze(code, "python")
        naming_issues = [i for i in issues if "命名" in i["message"]]
        self.assertTrue(len(naming_issues) > 0)

    def test_file_ending_newline(self) -> None:
        """测试文件末尾换行检测"""
        code = "x = 1\ny = 2"  # 没有末尾换行
        issues = self.analyzer.analyze(code, "python")
        ending_issues = [i for i in issues if "换行" in i["message"]]
        self.assertTrue(len(ending_issues) > 0)

    def test_blank_lines(self) -> None:
        """测试连续空行检测"""
        code = "x = 1\n\n\n\n\ny = 2\n"
        issues = self.analyzer.analyze(code, "python")
        blank_issues = [i for i in issues if "空行" in i["message"]]
        self.assertTrue(len(blank_issues) > 0)

    def test_clean_code(self) -> None:
        """测试干净代码"""
        code = '''"""模块文档字符串"""


def my_function():
    """函数文档字符串"""
    return 1
'''
        issues = self.analyzer.analyze(code, "python")
        # 应该没有info以上的问题
        serious_issues = [i for i in issues if i["severity"] in ("warning", "error", "critical")]
        self.assertEqual(len(serious_issues), 0)


if __name__ == "__main__":
    unittest.main()
