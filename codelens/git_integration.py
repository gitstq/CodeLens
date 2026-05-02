"""
Git集成模块

提供与Git仓库交互的功能，包括获取变更文件列表、
解析diff格式等。
"""

import os
import re
import subprocess
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class DiffFile:
    """Git diff文件信息

    Attributes:
        file_path: 文件路径
        old_path: 原始文件路径（重命名时可能不同）
        status: 变更状态 (added/modified/deleted/renamed)
        additions: 新增行数
        deletions: 删除行数
        hunks: 变更块列表
    """
    file_path: str = ""
    old_path: str = ""
    status: str = "modified"
    additions: int = 0
    deletions: int = 0
    hunks: List[Dict] = field(default_factory=list)


@dataclass
class DiffHunk:
    """Git diff变更块

    Attributes:
        old_start: 原始文件起始行号
        old_count: 原始文件行数
        new_start: 新文件起始行号
        new_count: 新文件行数
        content: 变更内容
    """
    old_start: int = 0
    old_count: int = 0
    new_start: int = 0
    new_count: int = 0
    content: str = ""


class GitIntegration:
    """Git集成工具

    提供与Git仓库交互的功能，支持获取staged/committed变更，
    解析unified diff格式，提取变更的文件列表和具体行。
    """

    def __init__(self, repo_path: Optional[str] = None) -> None:
        """初始化Git集成工具

        Args:
            repo_path: 仓库路径，为None时使用当前目录
        """
        self.repo_path = repo_path or os.getcwd()

    def is_git_repo(self) -> bool:
        """检查当前目录是否为Git仓库

        Returns:
            True表示是Git仓库
        """
        try:
            result = subprocess.run(
                ["git", "rev-parse", "--is-inside-work-tree"],
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                timeout=10,
            )
            return result.returncode == 0 and result.stdout.strip() == "true"
        except (subprocess.SubprocessError, FileNotFoundError):
            return False

    def get_staged_files(self) -> List[str]:
        """获取已暂存的文件列表

        Returns:
            已暂存文件的路径列表
        """
        return self._get_files(["git", "diff", "--cached", "--name-only"])

    def get_modified_files(self) -> List[str]:
        """获取已修改但未暂存的文件列表

        Returns:
            修改文件的路径列表
        """
        return self._get_files(["git", "diff", "--name-only"])

    def get_uncommitted_files(self) -> List[str]:
        """获取所有未提交的变更文件（包括已暂存和未暂存）

        Returns:
            变更文件的路径列表
        """
        return self._get_files(["git", "diff", "HEAD", "--name-only"])

    def get_last_commit_files(self) -> List[str]:
        """获取最近一次提交修改的文件

        Returns:
            文件路径列表
        """
        return self._get_files(["git", "diff", "HEAD~1", "HEAD", "--name-only"])

    def _get_files(self, cmd: List[str]) -> List[str]:
        """执行Git命令获取文件列表

        Args:
            cmd: Git命令列表

        Returns:
            文件路径列表
        """
        try:
            result = subprocess.run(
                cmd,
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                timeout=30,
            )
            if result.returncode == 0:
                files = result.stdout.strip().split("\n")
                return [f for f in files if f.strip()]
        except (subprocess.SubprocessError, FileNotFoundError):
            pass
        return []

    def get_diff(self, staged: bool = False) -> str:
        """获取Git diff内容

        Args:
            staged: 是否获取已暂存的变更

        Returns:
            diff文本
        """
        cmd = ["git", "diff"]
        if staged:
            cmd.append("--cached")

        try:
            result = subprocess.run(
                cmd,
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                timeout=60,
            )
            if result.returncode == 0:
                return result.stdout
        except (subprocess.SubprocessError, FileNotFoundError):
            pass
        return ""

    def get_diff_for_files(self, file_paths: List[str]) -> Dict[str, str]:
        """获取指定文件的diff内容

        Args:
            file_paths: 文件路径列表

        Returns:
            文件路径到diff内容的映射
        """
        diffs: Dict[str, str] = {}

        for file_path in file_paths:
            try:
                result = subprocess.run(
                    ["git", "diff", "HEAD", "--", file_path],
                    cwd=self.repo_path,
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                if result.returncode == 0 and result.stdout.strip():
                    diffs[file_path] = result.stdout
            except (subprocess.SubprocessError, FileNotFoundError):
                continue

        return diffs

    def parse_diff(self, diff_text: str) -> List[DiffFile]:
        """解析unified diff格式文本

        Args:
            diff_text: diff文本

        Returns:
            解析后的DiffFile列表
        """
        if not diff_text.strip():
            return []

        diff_files: List[DiffFile] = []
        current_file: Optional[DiffFile] = None

        lines = diff_text.split("\n")
        i = 0

        while i < len(lines):
            line = lines[i]

            # 匹配diff头部: diff --git a/path b/path
            if line.startswith("diff --git "):
                if current_file:
                    diff_files.append(current_file)

                current_file = DiffFile()
                # 提取文件路径
                match = re.match(r"diff --git a/(.*) b/(.*)", line)
                if match:
                    current_file.old_path = match.group(1)
                    current_file.file_path = match.group(2)

            # 匹配文件状态: new file, deleted file, rename
            elif line.startswith("new file") and current_file:
                current_file.status = "added"
            elif line.startswith("deleted file") and current_file:
                current_file.status = "deleted"
            elif line.startswith("rename from") and current_file:
                current_file.status = "renamed"

            # 匹配变更块: @@ -old_start,old_count +new_start,new_count @@
            elif line.startswith("@@") and current_file:
                hunk_match = re.match(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line)
                if hunk_match:
                    hunk = DiffHunk(
                        old_start=int(hunk_match.group(1)),
                        old_count=int(hunk_match.group(2)) if hunk_match.group(2) else 1,
                        new_start=int(hunk_match.group(3)),
                        new_count=int(hunk_match.group(4)) if hunk_match.group(4) else 1,
                    )

                    # 收集变更块内容
                    hunk_lines: List[str] = []
                    i += 1
                    while i < len(lines) and not lines[i].startswith(("diff --git", "@@", "index ")):
                        hunk_line = lines[i]
                        hunk_lines.append(hunk_line)

                        # 统计增删行数
                        if hunk_line.startswith("+") and not hunk_line.startswith("+++"):
                            current_file.additions += 1
                        elif hunk_line.startswith("-") and not hunk_line.startswith("---"):
                            current_file.deletions += 1

                        i += 1

                    hunk.content = "\n".join(hunk_lines)
                    current_file.hunks.append({
                        "old_start": hunk.old_start,
                        "old_count": hunk.old_count,
                        "new_start": hunk.new_start,
                        "new_count": hunk.new_count,
                        "content": hunk.content,
                    })
                    continue  # 跳过i的自增

            i += 1

        if current_file:
            diff_files.append(current_file)

        return diff_files

    def get_changed_lines(self, diff_text: str) -> Dict[str, List[int]]:
        """从diff中提取变更的行号

        Args:
            diff_text: diff文本

        Returns:
            文件路径到变更行号列表的映射
        """
        diff_files = self.parse_diff(diff_text)
        changed_lines: Dict[str, List[int]] = {}

        for diff_file in diff_files:
            if diff_file.status == "deleted":
                continue

            file_lines: List[int] = []
            for hunk in diff_file.hunks:
                current_line = hunk["new_start"]
                for line in hunk["content"].split("\n"):
                    if line.startswith("+") and not line.startswith("+++"):
                        file_lines.append(current_line)
                    if not line.startswith("-"):
                        current_line += 1

            if file_lines:
                changed_lines[diff_file.file_path] = file_lines

        return changed_lines

    def get_file_content_at_head(self, file_path: str) -> Optional[str]:
        """获取文件在HEAD版本的内容

        Args:
            file_path: 文件路径

        Returns:
            文件内容，失败时返回None
        """
        try:
            result = subprocess.run(
                ["git", "show", f"HEAD:{file_path}"],
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                timeout=30,
            )
            if result.returncode == 0:
                return result.stdout
        except (subprocess.SubprocessError, FileNotFoundError):
            pass
        return None
