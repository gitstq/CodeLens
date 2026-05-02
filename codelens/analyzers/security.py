"""
安全漏洞检测模块

检查代码中的安全漏洞，包括硬编码密码、SQL注入风险、
不安全的eval/exec、路径遍历等安全问题。
"""

import re
from typing import Dict, List


class SecurityAnalyzer:
    """安全漏洞分析器

    检查代码中的安全问题，包括：
    - 硬编码密码和密钥
    - SQL注入风险
    - 不安全的eval/exec使用
    - 路径遍历漏洞
    - 不安全的反序列化
    - 命令注入风险
    """

    # 硬编码密码/密钥的模式
    SECRET_PATTERNS: List[Dict[str, str]] = [
        {"pattern": r'(?:password|passwd|pwd)\s*=\s*["\'][^"\']{3,}["\']', "name": "密码"},
        {"pattern": r'(?:api_key|apikey|api_secret)\s*=\s*["\'][^"\']{10,}["\']', "name": "API密钥"},
        {"pattern": r'(?:secret|token|auth)\s*=\s*["\'][^"\']{10,}["\']', "name": "密钥/令牌"},
        {"pattern": r'(?:private_key|secret_key)\s*=\s*["\'][^"\']{10,}["\']', "name": "私钥"},
        {"pattern": r'["\'][A-Za-z0-9]{32,}["\']', "name": "疑似硬编码密钥"},  # 长随机字符串
    ]

    # SQL注入风险模式
    SQL_INJECTION_PATTERNS: List[re.Pattern] = [
        re.compile(r'(?:execute|query|cursor\.execute)\s*\(\s*f["\'].*\{.*\}.*["\']', re.IGNORECASE),
        re.compile(r'(?:execute|query|cursor\.execute)\s*\(\s*["\'].*%[sd].*["\']', re.IGNORECASE),
        re.compile(r'(?:execute|query|cursor\.execute)\s*\(\s*["\'].*\+\s*\w+.*["\']', re.IGNORECASE),
        re.compile(r'SELECT.*FROM.*\+\s*\w+', re.IGNORECASE),
        re.compile(r'INSERT.*INTO.*\+\s*\w+', re.IGNORECASE),
        re.compile(r'UPDATE.*SET.*\+\s*\w+', re.IGNORECASE),
        re.compile(r'DELETE.*FROM.*\+\s*\w+', re.IGNORECASE),
        re.compile(r'\.format\s*\(.*(?:SELECT|INSERT|UPDATE|DELETE)', re.IGNORECASE),
        re.compile(r'=\s*f["\'].*(?:SELECT|INSERT|UPDATE|DELETE).*\{', re.IGNORECASE),
    ]

    # 不安全函数
    UNSAFE_FUNCTIONS: List[Dict[str, str]] = [
        {"pattern": r'\beval\s*\(', "name": "eval()", "suggestion": "避免使用eval()，它可能执行任意代码。使用ast.literal_eval()或json.loads()替代"},
        {"pattern": r'\bexec\s*\(', "name": "exec()", "suggestion": "避免使用exec()，它可能执行任意代码。考虑使用更安全的替代方案"},
        {"pattern": r'\bpickle\.loads?\s*\(', "name": "pickle.loads()", "suggestion": "pickle反序列化不安全，可能执行任意代码。使用json或msgpack替代"},
        {"pattern": r'\byaml\.load\s*\(', "name": "yaml.load()", "suggestion": "yaml.load()不安全，使用yaml.safe_load()替代"},
        {"pattern": r'\bsubprocess\.call\s*\(\s*shell\s*=\s*True', "name": "subprocess with shell=True", "suggestion": "避免shell=True，使用列表形式传递参数以防止命令注入"},
        {"pattern": r'\bos\.system\s*\(', "name": "os.system()", "suggestion": "os.system()不安全，使用subprocess.run()替代"},
    ]

    # 路径遍历模式
    PATH_TRAVERSAL_PATTERNS: List[re.Pattern] = [
        re.compile(r'open\s*\(\s*(?:f|r|b)?["\'].*\.\./'),
        re.compile(r'open\s*\(\s*(?:f|r|b)?["\'].*\.\.\\\\'),
        re.compile(r'(?:read|write)\s*\(\s*(?:f|r|b)?["\'].*\.\./'),
    ]

    # 命令注入模式
    COMMAND_INJECTION_PATTERNS: List[re.Pattern] = [
        re.compile(r'os\.system\s*\(\s*(?:f|r|b)?["\'].*\{.*\}'),
        re.compile(r'subprocess\.\w+\s*\(\s*(?:f|r|b)?["\'].*\{.*\}'),
        re.compile(r'subprocess\.\w+\s*\(\s*(?:f|r|b)?["\'].*\+.*\w+'),
    ]

    def analyze(self, code: str, language: str = "python") -> List[Dict]:
        """分析代码安全性

        Args:
            code: 源代码
            language: 编程语言

        Returns:
            问题列表
        """
        issues: List[Dict] = []
        lines = code.split("\n")

        issues.extend(self._check_hardcoded_secrets(lines))
        issues.extend(self._check_sql_injection(lines))
        issues.extend(self._check_unsafe_functions(lines))
        issues.extend(self._check_path_traversal(lines))
        issues.extend(self._check_command_injection(lines))

        return issues

    def _check_hardcoded_secrets(self, lines: List[str]) -> List[Dict]:
        """检查硬编码的密码和密钥

        Args:
            lines: 代码行列表

        Returns:
            问题列表
        """
        issues: List[Dict] = []

        for i, line in enumerate(lines):
            stripped = line.strip()
            # 跳过注释行
            if stripped.startswith(("#", "//", "/*", "*", "\"\"\"", "'''")):
                continue
            # 跳过空字符串、None、False等占位值
            if any(x in stripped for x in ['""', "''", "None", "False", "os.environ", "getenv"]):
                continue

            for secret_def in self.SECRET_PATTERNS:
                if re.search(secret_def["pattern"], stripped, re.IGNORECASE):
                    # 排除示例代码和测试代码
                    if any(x in stripped for x in ["example", "test", "mock", "dummy", "sample", "placeholder"]):
                        continue

                    issues.append({
                        "severity": "error",
                        "category": "security",
                        "message": f"发现硬编码的{secret_def['name']}",
                        "line": i + 1,
                        "suggestion": "使用环境变量或配置管理工具存储敏感信息，不要硬编码在源代码中",
                        "code_snippet": stripped[:80],
                    })
                    break  # 每行只报告一次

        return issues

    def _check_sql_injection(self, lines: List[str]) -> List[Dict]:
        """检查SQL注入风险

        Args:
            lines: 代码行列表

        Returns:
            问题列表
        """
        issues: List[Dict] = []

        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith(("#", "//")):
                continue

            for pattern in self.SQL_INJECTION_PATTERNS:
                if pattern.search(stripped):
                    # 排除参数化查询（execute中有逗号分隔的第二个参数）
                    if re.search(r'execute\s*\(.*,\s*\(', stripped):
                        continue
                    issues.append({
                        "severity": "error",
                        "category": "security",
                        "message": "存在SQL注入风险：使用了字符串拼接构建SQL查询",
                        "line": i + 1,
                        "suggestion": "使用参数化查询（prepared statement）替代字符串拼接",
                        "code_snippet": stripped[:80],
                    })
                    break

        return issues

    def _check_unsafe_functions(self, lines: List[str]) -> List[Dict]:
        """检查不安全的函数调用

        Args:
            lines: 代码行列表

        Returns:
            问题列表
        """
        issues: List[Dict] = []

        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith(("#", "//")):
                continue

            for unsafe_func in self.UNSAFE_FUNCTIONS:
                if re.search(unsafe_func["pattern"], stripped):
                    issues.append({
                        "severity": "warning",
                        "category": "security",
                        "message": f"使用了不安全的函数: {unsafe_func['name']}",
                        "line": i + 1,
                        "suggestion": unsafe_func["suggestion"],
                        "code_snippet": stripped[:80],
                    })
                    break

        return issues

    def _check_path_traversal(self, lines: List[str]) -> List[Dict]:
        """检查路径遍历漏洞

        Args:
            lines: 代码行列表

        Returns:
            问题列表
        """
        issues: List[Dict] = []

        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith(("#", "//")):
                continue

            for pattern in self.PATH_TRAVERSAL_PATTERNS:
                if pattern.search(stripped):
                    issues.append({
                        "severity": "warning",
                        "category": "security",
                        "message": "存在路径遍历风险：文件路径中包含用户可控的../序列",
                        "line": i + 1,
                        "suggestion": "使用os.path.realpath()验证路径，确保文件访问限制在预期目录内",
                        "code_snippet": stripped[:80],
                    })
                    break

        return issues

    def _check_command_injection(self, lines: List[str]) -> List[Dict]:
        """检查命令注入风险

        Args:
            lines: 代码行列表

        Returns:
            问题列表
        """
        issues: List[Dict] = []

        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith(("#", "//")):
                continue

            for pattern in self.COMMAND_INJECTION_PATTERNS:
                if pattern.search(stripped):
                    issues.append({
                        "severity": "critical",
                        "category": "security",
                        "message": "存在命令注入风险：用户输入可能被注入到系统命令中",
                        "line": i + 1,
                        "suggestion": "使用subprocess.run()并传入列表参数，避免shell=True和字符串拼接",
                        "code_snippet": stripped[:80],
                    })
                    break

        return issues
