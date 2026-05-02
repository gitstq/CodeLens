"""
CLI入口模块

CodeLens的命令行接口，使用argparse解析命令行参数。
"""

import argparse
import sys
from typing import List, Optional

from . import __version__
from .config import Config
from .reviewer import CodeReviewer
from .reporters import JSONReporter, MarkdownReporter, HTMLReporter


def create_parser() -> argparse.ArgumentParser:
    """创建命令行参数解析器

    Returns:
        配置好的ArgumentParser实例
    """
    parser = argparse.ArgumentParser(
        prog="codelens",
        description="CodeLens - 轻量级终端AI代码审查工具",
        epilog="示例: codelens review ./src --provider openai --output markdown",
    )
    parser.add_argument("-V", "--version", action="version", version=f"CodeLens v{__version__}")

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # review 子命令
    review_parser = subparsers.add_parser("review", help="审查代码")
    review_parser.add_argument("path", help="文件或目录路径")
    review_parser.add_argument(
        "--provider", "-p",
        choices=["openai", "anthropic", "ollama"],
        default=None,
        help="LLM提供商 (默认: openai)",
    )
    review_parser.add_argument(
        "--model", "-m",
        default=None,
        help="模型名称 (默认: gpt-4o-mini)",
    )
    review_parser.add_argument(
        "--output", "-o",
        choices=["terminal", "json", "markdown", "html"],
        default="terminal",
        help="输出格式 (默认: terminal)",
    )
    review_parser.add_argument(
        "--output-file",
        default=None,
        help="输出到文件",
    )
    review_parser.add_argument(
        "--rules",
        default=None,
        help="自定义规则YAML文件路径",
    )
    review_parser.add_argument(
        "--diff", "--git-diff",
        action="store_true",
        dest="git_diff",
        help="仅审查Git变更",
    )
    review_parser.add_argument(
        "--staged",
        action="store_true",
        help="仅审查已暂存的Git变更",
    )
    review_parser.add_argument(
        "--severity", "-s",
        choices=["info", "warning", "error", "critical"],
        default=None,
        help="最低严重级别 (默认: info)",
    )
    review_parser.add_argument(
        "--language", "-l",
        default=None,
        help="指定编程语言（自动检测）",
    )
    review_parser.add_argument(
        "--no-color",
        action="store_true",
        help="禁用彩色输出",
    )

    # config 子命令
    config_parser = subparsers.add_parser("config", help="显示或设置配置")
    config_parser.add_argument(
        "--show",
        action="store_true",
        help="显示当前配置",
    )
    config_parser.add_argument(
        "--set",
        nargs=2,
        metavar=("KEY", "VALUE"),
        help="设置配置项",
    )
    config_parser.add_argument(
        "--save",
        action="store_true",
        help="保存当前配置到文件",
    )

    # version 子命令
    subparsers.add_parser("version", help="显示版本信息")

    return parser


def _get_reporter(output_format: str, no_color: bool = False):
    """根据输出格式获取对应的报告生成器

    Args:
        output_format: 输出格式名称
        no_color: 是否禁用彩色输出

    Returns:
        报告生成器实例
    """
    if output_format == "json":
        return JSONReporter(no_color=no_color)
    elif output_format == "markdown":
        return MarkdownReporter(no_color=no_color)
    elif output_format == "html":
        return HTMLReporter(no_color=no_color)
    else:
        # terminal格式使用MarkdownReporter（带Rich高亮）
        return MarkdownReporter(no_color=no_color)


def _output_terminal(results: list, summary: dict, no_color: bool = False) -> None:
    """在终端输出审查结果（使用Rich或普通print）

    Args:
        results: 审查结果列表
        summary: 审查摘要
        no_color: 是否禁用彩色输出
    """
    # 尝试使用Rich输出
    if not no_color:
        try:
            from rich.console import Console
            from rich.table import Table
            from rich.panel import Panel

            console = Console()

            # 打印标题
            console.print("\n[bold cyan]CodeLens 代码审查报告[/bold cyan]\n")

            # 打印摘要
            if summary:
                info_text = (
                    f"[dim]审查时间:[/dim] {summary.get('timestamp', 'N/A')}  "
                    f"[dim]文件数:[/dim] {summary.get('files_count', 0)}  "
                    f"[dim]总问题数:[/dim] {summary.get('total_issues', 0)}  "
                    f"[dim]耗时:[/dim] {summary.get('duration', 'N/A')}"
                )
                console.print(Panel(info_text, title="审查摘要", border_style="blue"))

            if not results:
                console.print("\n[green]未发现问题。代码质量良好！[/green]\n")
                return

            # 按严重级别排序
            severity_order = {"critical": 0, "error": 1, "warning": 2, "info": 3}
            sorted_results = sorted(
                results,
                key=lambda x: severity_order.get(x.get("severity", "info").lower(), 3),
            )

            # 创建表格
            table = Table(show_header=True, header_style="bold magenta", show_lines=False)
            table.add_column("级别", style="bold", width=10)
            table.add_column("分类", width=12)
            table.add_column("文件", width=30, overflow="ellipsis")
            table.add_column("行", width=5, justify="right")
            table.add_column("问题描述", overflow="fold")
            table.add_column("建议", overflow="fold", style="dim")

            severity_colors = {
                "critical": "bold red",
                "error": "red",
                "warning": "yellow",
                "info": "blue",
            }

            for issue in sorted_results:
                severity = issue.get("severity", "info").lower()
                color = severity_colors.get(severity, "white")
                category = issue.get("category", "quality")
                file_path = issue.get("file", "")
                line = str(issue.get("line", ""))
                message = issue.get("message", "")
                suggestion = issue.get("suggestion", "")

                table.add_row(
                    f"[{color}]{severity.upper()}[/{color}]",
                    category,
                    file_path,
                    line,
                    message,
                    suggestion,
                )

            console.print(table)
            console.print()
            return

        except ImportError:
            pass

    # 回退到普通print输出
    print("\n=== CodeLens 代码审查报告 ===\n")

    if summary:
        print(f"审查时间: {summary.get('timestamp', 'N/A')}")
        print(f"文件数: {summary.get('files_count', 0)}")
        print(f"总问题数: {summary.get('total_issues', 0)}")
        print(f"耗时: {summary.get('duration', 'N/A')}")
        print()

    if not results:
        print("未发现问题。代码质量良好！\n")
        return

    severity_order = {"critical": 0, "error": 1, "warning": 2, "info": 3}
    sorted_results = sorted(
        results,
        key=lambda x: severity_order.get(x.get("severity", "info").lower(), 3),
    )

    for issue in sorted_results:
        severity = issue.get("severity", "info").upper()
        category = issue.get("category", "quality")
        file_path = issue.get("file", "")
        line = issue.get("line", "")
        message = issue.get("message", "")
        suggestion = issue.get("suggestion", "")

        location = f"{file_path}" + (f":{line}" if line else "")
        print(f"[{severity}] ({category}) {location}")
        print(f"  {message}")
        if suggestion:
            print(f"  建议: {suggestion}")
        print()


def cmd_review(args: argparse.Namespace) -> int:
    """执行代码审查命令

    Args:
        args: 命令行参数

    Returns:
        退出码（0表示成功）
    """
    # 加载配置
    config = Config()

    # 命令行参数覆盖配置
    if args.provider:
        config.set("provider", args.provider)
    if args.model:
        config.set("model", args.model)
    if args.severity:
        config.set("severity", args.severity)
    if args.rules:
        config.set("rules_file", args.rules)

    # 创建审查引擎
    reviewer = CodeReviewer(config=config)

    # 执行审查
    result = reviewer.review(
        path=args.path,
        git_diff=args.git_diff,
        staged=args.staged,
        language=args.language,
    )

    results = result["results"]
    summary = result["summary"]

    # 输出结果
    if args.output == "terminal":
        _output_terminal(results, summary, no_color=args.no_color)
    else:
        reporter = _get_reporter(args.output, args.no_color)
        reporter.output(results, summary, output_file=args.output_file)

    # 返回退出码（有error或critical级别问题时返回1）
    has_errors = any(
        r.get("severity", "").lower() in ("error", "critical")
        for r in results
    )
    return 1 if has_errors else 0


def cmd_config(args: argparse.Namespace) -> int:
    """执行配置管理命令

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    config = Config()

    if args.set:
        key, value = args.set
        config.set(key, value)
        print(f"已设置: {key} = {value}")

        if args.save:
            config.save()
    elif args.show:
        import json
        print("当前配置:")
        print(json.dumps(config.to_dict(), ensure_ascii=False, indent=2))
        print(f"\n配置文件路径: {config.config_path}")
    else:
        # 默认显示配置
        import json
        print("当前配置:")
        print(json.dumps(config.to_dict(), ensure_ascii=False, indent=2))
        print(f"\n配置文件路径: {config.config_path}")
        print("\n提示: 使用 --set KEY VALUE 设置配置项")
        print("      使用 --save 保存配置到文件")

    return 0


def cmd_version(args: argparse.Namespace) -> int:
    """执行版本显示命令

    Args:
        args: 命令行参数

    Returns:
        退出码
    """
    print(f"CodeLens v{__version__}")
    print(f"作者: {__import__('codelens').__author__}")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    """CLI主入口

    Args:
        argv: 命令行参数列表，为None时使用sys.argv

    Returns:
        退出码
    """
    parser = create_parser()
    args = parser.parse_args(argv)

    if not args.command:
        parser.print_help()
        return 0

    if args.command == "review":
        return cmd_review(args)
    elif args.command == "config":
        return cmd_config(args)
    elif args.command == "version":
        return cmd_version(args)
    else:
        parser.print_help()
        return 0


if __name__ == "__main__":
    sys.exit(main())
