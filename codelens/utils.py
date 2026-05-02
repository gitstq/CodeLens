"""
工具函数模块

提供CodeLens项目中使用的通用工具函数。
"""

import os
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple


# 文件扩展名到编程语言的映射
EXTENSION_TO_LANGUAGE: Dict[str, str] = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".java": "java",
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".hpp": "cpp",
    ".cc": "cpp",
    ".cs": "csharp",
    ".go": "go",
    ".rs": "rust",
    ".rb": "ruby",
    ".php": "php",
    ".swift": "swift",
    ".kt": "kotlin",
    ".scala": "scala",
    ".r": "r",
    ".R": "r",
    ".m": "objective-c",
    ".mm": "objective-c",
    ".sh": "shell",
    ".bash": "shell",
    ".zsh": "shell",
    ".ps1": "powershell",
    ".sql": "sql",
    ".html": "html",
    ".htm": "html",
    ".css": "css",
    ".scss": "scss",
    ".less": "less",
    ".vue": "vue",
    ".svelte": "svelte",
    ".lua": "lua",
    ".perl": "perl",
    ".pl": "perl",
    ".ex": "elixir",
    ".exs": "elixir",
    ".erl": "erlang",
    ".hs": "haskell",
    ".ml": "ocaml",
    ".fs": "fsharp",
    ".dart": "dart",
    ".groovy": "groovy",
    ".gradle": "groovy",
    ".proto": "protobuf",
    ".tf": "hcl",
    ".yml": "yaml",
    ".yaml": "yaml",
    ".toml": "toml",
    ".json": "json",
    ".xml": "xml",
    ".md": "markdown",
    ".dockerfile": "dockerfile",
}

# 严重级别排序（从低到高）
SEVERITY_ORDER: Dict[str, int] = {
    "info": 0,
    "warning": 1,
    "error": 2,
    "critical": 3,
}

# 严重级别对应的颜色（用于终端输出）
SEVERITY_COLORS: Dict[str, str] = {
    "info": "blue",
    "warning": "yellow",
    "error": "red",
    "critical": "bold red",
}


def detect_language(file_path: str) -> Optional[str]:
    """根据文件扩展名自动检测编程语言

    Args:
        file_path: 文件路径

    Returns:
        编程语言名称，无法识别时返回None
    """
    ext = Path(file_path).suffix.lower()
    return EXTENSION_TO_LANGUAGE.get(ext)


def should_exclude(file_path: str, exclude_dirs: Optional[List[str]] = None,
                   exclude_extensions: Optional[List[str]] = None) -> bool:
    """判断文件是否应该被排除

    Args:
        file_path: 文件路径
        exclude_dirs: 要排除的目录名列表
        exclude_extensions: 要排除的文件扩展名列表

    Returns:
        True表示应该排除，False表示不排除
    """
    path = Path(file_path)

    # 检查扩展名
    if exclude_extensions and path.suffix.lower() in exclude_extensions:
        return True

    # 检查目录
    if exclude_dirs:
        for part in path.parts:
            if part in exclude_dirs:
                return True

    return False


def get_code_files(directory: str, exclude_dirs: Optional[List[str]] = None,
                   exclude_extensions: Optional[List[str]] = None) -> List[str]:
    """递归获取目录中的代码文件列表

    Args:
        directory: 目录路径
        exclude_dirs: 要排除的目录名列表
        exclude_extensions: 要排除的文件扩展名列表

    Returns:
        代码文件路径列表
    """
    code_files: List[str] = []
    dir_path = Path(directory)

    if not dir_path.exists() or not dir_path.is_dir():
        return code_files

    for root, dirs, files in os.walk(directory):
        # 过滤排除的目录
        if exclude_dirs:
            dirs[:] = [d for d in dirs if d not in exclude_dirs]

        for file in files:
            file_path = os.path.join(root, file)
            if not should_exclude(file_path, exclude_dirs, exclude_extensions):
                # 只包含有已知扩展名的文件
                if detect_language(file_path) is not None:
                    code_files.append(file_path)

    return code_files


def chunk_code(code: str, chunk_size: int = 50) -> List[Tuple[int, int, str]]:
    """将代码按行数分块

    Args:
        code: 源代码文本
        chunk_size: 每块的行数

    Returns:
        分块列表，每项为 (起始行号, 结束行号, 代码块文本)
    """
    lines = code.split("\n")
    chunks: List[Tuple[int, int, str]] = []

    for i in range(0, len(lines), chunk_size):
        start_line = i + 1  # 行号从1开始
        end_line = min(i + chunk_size, len(lines))
        chunk_text = "\n".join(lines[i:end_line])
        chunks.append((start_line, end_line, chunk_text))

    return chunks


def filter_by_severity(issues: List[dict], min_severity: str) -> List[dict]:
    """根据最低严重级别过滤问题列表

    Args:
        issues: 问题列表
        min_severity: 最低严重级别 (info/warning/error/critical)

    Returns:
        过滤后的问题列表
    """
    min_level = SEVERITY_ORDER.get(min_severity.lower(), 0)
    return [
        issue for issue in issues
        if SEVERITY_ORDER.get(issue.get("severity", "info").lower(), 0) >= min_level
    ]


def count_severity(issues: List[dict]) -> Dict[str, int]:
    """统计各严重级别的问题数量

    Args:
        issues: 问题列表

    Returns:
        各级别的问题数量字典
    """
    counts: Dict[str, int] = {"info": 0, "warning": 0, "error": 0, "critical": 0}
    for issue in issues:
        severity = issue.get("severity", "info").lower()
        if severity in counts:
            counts[severity] += 1
    return counts


def truncate_string(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """截断过长的字符串

    Args:
        text: 原始字符串
        max_length: 最大长度
        suffix: 截断后缀

    Returns:
        截断后的字符串
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def is_binary_file(file_path: str) -> bool:
    """判断文件是否为二进制文件

    Args:
        file_path: 文件路径

    Returns:
        True表示是二进制文件
    """
    try:
        with open(file_path, "rb") as f:
            chunk = f.read(8192)
            if b"\x00" in chunk:
                return True
        return False
    except IOError:
        return True


def read_file_safely(file_path: str, encoding: str = "utf-8") -> Optional[str]:
    """安全地读取文件内容

    Args:
        file_path: 文件路径
        encoding: 文件编码

    Returns:
        文件内容，读取失败时返回None
    """
    try:
        with open(file_path, "r", encoding=encoding) as f:
            return f.read()
    except (IOError, UnicodeDecodeError):
        return None
