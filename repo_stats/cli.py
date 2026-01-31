"""CLI 入口和彩色输出"""

import argparse
import sys
from typing import Dict, List

from .stats import (
    is_git_repo,
    get_all_stats,
    count_lines_by_language,
    get_commit_stats,
    get_repo_size,
    get_recent_commits,
    get_branch_info,
)
from . import __version__


# ANSI 颜色码
class Colors:
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'

    # 前景色
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'

    # 背景色
    BG_BLUE = '\033[44m'


def colorize(text: str, color: str) -> str:
    """添加颜色"""
    return f"{color}{text}{Colors.RESET}"


def print_header(title: str):
    """打印标题"""
    print()
    print(colorize(f"{'═' * 50}", Colors.BLUE))
    print(colorize(f"  {title}", Colors.BOLD + Colors.CYAN))
    print(colorize(f"{'═' * 50}", Colors.BLUE))


def print_section(title: str):
    """打印小节标题"""
    print()
    print(colorize(f"▸ {title}", Colors.BOLD + Colors.YELLOW))
    print(colorize(f"{'─' * 40}", Colors.DIM))


def print_key_value(key: str, value: str, key_width: int = 20):
    """打印键值对"""
    print(f"  {colorize(key.ljust(key_width), Colors.CYAN)}: {value}")


def print_table(headers: List[str], rows: List[List[str]], col_widths: List[int] = None):
    """打印表格"""
    if not col_widths:
        col_widths = [max(len(str(row[i])) for row in [headers] + rows) + 2 for i in range(len(headers))]

    # 打印表头
    header_line = '  '.join(
        colorize(str(h).ljust(col_widths[i]), Colors.BOLD + Colors.GREEN)
        for i, h in enumerate(headers)
    )
    print(f"  {header_line}")

    # 打印分隔线
    sep_line = '  '.join('─' * w for w in col_widths)
    print(colorize(f"  {sep_line}", Colors.DIM))

    # 打印数据行
    for row in rows:
        row_line = '  '.join(str(cell).ljust(col_widths[i]) for i, cell in enumerate(row))
        print(f"  {row_line}")


def display_stats(stats: Dict, show_all: bool = True):
    """显示统计信息"""
    print_header("📊 Git Repository Statistics")

    # 分支信息
    branch_info = stats.get('branch_info', {})
    print_section("Branch Info")
    print_key_value("Current Branch", colorize(branch_info.get('current_branch', 'unknown'), Colors.GREEN))
    print_key_value("Total Branches", str(branch_info.get('branch_count', 0)))
    print_key_value("First Commit", stats.get('first_commit_date', 'unknown'))

    # 仓库大小
    repo_size = stats.get('repo_size', {})
    print_section("Repository Size")
    print_key_value("Code Size", colorize(repo_size.get('repo_size', 'unknown'), Colors.GREEN))
    print_key_value(".git Size", repo_size.get('git_size', 'unknown'))
    print_key_value("Total Size", colorize(repo_size.get('total_size', 'unknown'), Colors.BOLD))

    # 代码行数统计
    lines_by_lang = stats.get('lines_by_language', {})
    if lines_by_lang:
        print_section("Lines of Code by Language")
        rows = []
        total_files = 0
        total_lines = 0
        for lang, data in lines_by_lang.items():
            rows.append([lang, str(data['files']), f"{data['lines']:,}"])
            total_files += data['files']
            total_lines += data['lines']

        print_table(['Language', 'Files', 'Lines'], rows, [20, 8, 12])
        print()
        print(f"  {colorize('Total:', Colors.BOLD)} {total_files} files, {colorize(f'{total_lines:,}', Colors.GREEN)} lines")

    # Commit 统计
    commit_stats = stats.get('commit_stats', {})
    print_section("Commit Statistics")
    print_key_value("Total Commits", colorize(str(commit_stats.get('total_commits', 0)), Colors.GREEN))

    contributors = commit_stats.get('contributors', {})
    if contributors:
        print()
        print(f"  {colorize('Contributors:', Colors.BOLD)}")
        rows = [[name, str(count)] for name, count in list(contributors.items())[:10]]
        print_table(['Author', 'Commits'], rows, [30, 10])
        if len(contributors) > 10:
            print(colorize(f"  ... and {len(contributors) - 10} more contributors", Colors.DIM))

    # 最近的 commit
    recent_commits = stats.get('recent_commits', [])
    if recent_commits:
        print_section("Recent Commits")
        for commit in recent_commits:
            hash_str = colorize(commit['hash'], Colors.YELLOW)
            date_str = colorize(commit['date'], Colors.DIM)
            author_str = colorize(commit['author'], Colors.CYAN)
            print(f"  {hash_str} {date_str} {author_str}")
            print(f"         {commit['message']}")

    print()


def main():
    """CLI 主入口"""
    parser = argparse.ArgumentParser(
        description='快速统计 Git 仓库信息',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  repo-stats              # 统计当前目录的 git 仓库
  repo-stats /path/to/repo  # 统计指定路径的仓库
  repo-stats --lines      # 只显示代码行数统计
  repo-stats --commits    # 只显示 commit 统计
        '''
    )

    parser.add_argument('path', nargs='?', default='.', help='仓库路径 (默认: 当前目录)')
    parser.add_argument('-v', '--version', action='version', version=f'repo-stats {__version__}')
    parser.add_argument('-l', '--lines', action='store_true', help='只显示代码行数统计')
    parser.add_argument('-c', '--commits', action='store_true', help='只显示 commit 统计')
    parser.add_argument('-s', '--size', action='store_true', help='只显示仓库大小')
    parser.add_argument('-r', '--recent', type=int, default=5, metavar='N', help='显示最近 N 条 commit (默认: 5)')
    parser.add_argument('--no-color', action='store_true', help='禁用彩色输出')

    args = parser.parse_args()

    # 禁用颜色
    if args.no_color:
        for attr in dir(Colors):
            if not attr.startswith('_'):
                setattr(Colors, attr, '')

    # 检查是否为 git 仓库
    if not is_git_repo(args.path):
        print(colorize(f"错误: '{args.path}' 不是一个有效的 git 仓库", Colors.RED))
        sys.exit(1)

    # 获取并显示统计信息
    try:
        stats = get_all_stats(args.path)

        # 如果指定了特定选项，只显示对应部分
        if args.lines:
            print_section("Lines of Code by Language")
            lines_by_lang = stats.get('lines_by_language', {})
            rows = [[lang, str(data['files']), f"{data['lines']:,}"] for lang, data in lines_by_lang.items()]
            print_table(['Language', 'Files', 'Lines'], rows, [20, 8, 12])
        elif args.commits:
            commit_stats = stats.get('commit_stats', {})
            print_section("Commit Statistics")
            print_key_value("Total Commits", str(commit_stats.get('total_commits', 0)))
            contributors = commit_stats.get('contributors', {})
            if contributors:
                print()
                rows = [[name, str(count)] for name, count in contributors.items()]
                print_table(['Author', 'Commits'], rows, [30, 10])
        elif args.size:
            repo_size = stats.get('repo_size', {})
            print_section("Repository Size")
            print_key_value("Code Size", repo_size.get('repo_size', 'unknown'))
            print_key_value(".git Size", repo_size.get('git_size', 'unknown'))
            print_key_value("Total Size", repo_size.get('total_size', 'unknown'))
        else:
            display_stats(stats)

        print()

    except Exception as e:
        print(colorize(f"错误: {e}", Colors.RED))
        sys.exit(1)


if __name__ == '__main__':
    main()
