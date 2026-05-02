"""
报告基类模块

定义报告生成器的抽象基类。
"""

import sys
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class BaseReporter(ABC):
    """报告生成器抽象基类

    所有格式的报告生成器都需要继承此类并实现抽象方法。
    """

    def __init__(self, no_color: bool = False) -> None:
        """初始化报告生成器

        Args:
            no_color: 是否禁用彩色输出
        """
        self.no_color = no_color
        self._rich_available = False
        self._console = None

        # 尝试导入Rich库
        if not no_color:
            try:
                from rich.console import Console
                self._console = Console()
                self._rich_available = True
            except ImportError:
                self._rich_available = False

    @abstractmethod
    def generate(self, results: List[Dict[str, Any]], summary: Optional[Dict[str, Any]] = None) -> str:
        """生成报告

        Args:
            results: 审查结果列表
            summary: 审查摘要信息（可选）

        Returns:
            格式化的报告文本
        """
        ...

    def output(self, results: List[Dict[str, Any]], summary: Optional[Dict[str, Any]] = None,
               output_file: Optional[str] = None) -> None:
        """输出报告到终端或文件

        Args:
            results: 审查结果列表
            summary: 审查摘要信息
            output_file: 输出文件路径，为None时输出到终端
        """
        report = self.generate(results, summary)

        if output_file:
            try:
                with open(output_file, "w", encoding="utf-8") as f:
                    f.write(report)
                print(f"报告已保存到: {output_file}")
            except IOError as e:
                print(f"[错误] 无法写入文件 {output_file}: {e}", file=sys.stderr)
        else:
            print(report)

    def _print_rich(self, message: str, style: str = "") -> None:
        """使用Rich库打印带样式的文本

        Args:
            message: 要打印的消息
            style: Rich样式字符串
        """
        if self._rich_available and self._console:
            if style:
                self._console.print(message, style=style)
            else:
                self._console.print(message)
        else:
            print(message)

    def _severity_to_style(self, severity: str) -> str:
        """将严重级别转换为Rich样式

        Args:
            severity: 严重级别

        Returns:
            Rich样式字符串
        """
        style_map = {
            "info": "blue",
            "warning": "yellow",
            "error": "red",
            "critical": "bold red",
        }
        return style_map.get(severity.lower(), "")

    def _severity_to_ansi(self, severity: str) -> str:
        """将严重级别转换为ANSI颜色代码

        Args:
            severity: 严重级别

        Returns:
            ANSI颜色代码
        """
        color_map = {
            "info": "\033[94m",     # 蓝色
            "warning": "\033[93m",  # 黄色
            "error": "\033[91m",    # 红色
            "critical": "\033[1;91m",  # 加粗红色
        }
        reset = "\033[0m"
        return color_map.get(severity.lower(), "") + reset
