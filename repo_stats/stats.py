"""核心统计功能模块"""

import os
import subprocess
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Tuple
from datetime import datetime


# 语言扩展名映射
LANGUAGE_EXTENSIONS = {
    '.py': 'Python',
    '.js': 'JavaScript',
    '.ts': 'TypeScript',
    '.jsx': 'JavaScript (JSX)',
    '.tsx': 'TypeScript (TSX)',
    '.java': 'Java',
    '.c': 'C',
    '.cpp': 'C++',
    '.cc': 'C++',
    '.h': 'C/C++ Header',
    '.hpp': 'C++ Header',
    '.go': 'Go',
    '.rs': 'Rust',
    '.rb': 'Ruby',
    '.php': 'PHP',
    '.swift': 'Swift',
    '.kt': 'Kotlin',
    '.scala': 'Scala',
    '.cs': 'C#',
    '.m': 'Objective-C',
    '.mm': 'Objective-C++',
    '.lua': 'Lua',
    '.pl': 'Perl',
    '.r': 'R',
    '.R': 'R',
    '.sh': 'Shell',
    '.bash': 'Bash',
    '.zsh': 'Zsh',
    '.sql': 'SQL',
    '.html': 'HTML',
    '.htm': 'HTML',
    '.css': 'CSS',
    '.scss': 'SCSS',
    '.sass': 'Sass',
    '.less': 'Less',
    '.json': 'JSON',
    '.xml': 'XML',
    '.yaml': 'YAML',
    '.yml': 'YAML',
    '.md': 'Markdown',
    '.rst': 'reStructuredText',
    '.vue': 'Vue',
    '.svelte': 'Svelte',
    '.dart': 'Dart',
    '.ex': 'Elixir',
    '.exs': 'Elixir',
    '.erl': 'Erlang',
    '.hs': 'Haskell',
    '.clj': 'Clojure',
    '.lisp': 'Lisp',
    '.el': 'Emacs Lisp',
    '.vim': 'Vim Script',
    '.tf': 'Terraform',
    '.dockerfile': 'Dockerfile',
}

# 忽略的目录
IGNORE_DIRS = {
    '.git', 'node_modules', '__pycache__', '.venv', 'venv', 'env',
    '.idea', '.vscode', 'dist', 'build', '.tox', '.pytest_cache',
    '.mypy_cache', '.eggs', '*.egg-info', 'target', 'vendor',
}


def is_git_repo(path: str = '.') -> bool:
    """检查是否为 git 仓库"""
    try:
        subprocess.run(
            ['git', 'rev-parse', '--git-dir'],
            cwd=path,
            capture_output=True,
            check=True
        )
        return True
    except subprocess.CalledProcessError:
        return False


def get_repo_root(path: str = '.') -> str:
    """获取 git 仓库根目录"""
    result = subprocess.run(
        ['git', 'rev-parse', '--show-toplevel'],
        cwd=path,
        capture_output=True,
        text=True
    )
    return result.stdout.strip()


def count_lines_by_language(repo_path: str = '.') -> Dict[str, Dict[str, int]]:
    """
    统计代码行数（按语言分类）

    返回格式: {语言: {'files': 文件数, 'lines': 行数}}
    """
    stats = defaultdict(lambda: {'files': 0, 'lines': 0})
    repo_root = get_repo_root(repo_path)

    for root, dirs, files in os.walk(repo_root):
        # 过滤忽略的目录
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS and not d.endswith('.egg-info')]

        for filename in files:
            filepath = os.path.join(root, filename)
            ext = os.path.splitext(filename)[1].lower()

            # 特殊处理 Dockerfile
            if filename.lower() == 'dockerfile':
                ext = '.dockerfile'

            if ext in LANGUAGE_EXTENSIONS:
                language = LANGUAGE_EXTENSIONS[ext]
                try:
                    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                        line_count = sum(1 for _ in f)
                    stats[language]['files'] += 1
                    stats[language]['lines'] += line_count
                except (IOError, OSError):
                    pass

    # 按行数排序
    sorted_stats = dict(sorted(stats.items(), key=lambda x: x[1]['lines'], reverse=True))
    return sorted_stats


def get_commit_stats(repo_path: str = '.') -> Dict[str, any]:
    """
    获取 commit 统计信息

    返回: {'total_commits': 总数, 'contributors': {作者: commit数}}
    """
    # 获取总 commit 数
    result = subprocess.run(
        ['git', 'rev-list', '--count', 'HEAD'],
        cwd=repo_path,
        capture_output=True,
        text=True
    )
    total_commits = int(result.stdout.strip()) if result.returncode == 0 else 0

    # 获取贡献者统计
    result = subprocess.run(
        ['git', 'shortlog', '-sn', '--no-merges', 'HEAD'],
        cwd=repo_path,
        capture_output=True,
        text=True
    )

    contributors = {}
    if result.returncode == 0:
        for line in result.stdout.strip().split('\n'):
            if line.strip():
                parts = line.strip().split('\t', 1)
                if len(parts) == 2:
                    count, name = parts
                    contributors[name.strip()] = int(count.strip())

    return {
        'total_commits': total_commits,
        'contributors': contributors
    }


def get_repo_size(repo_path: str = '.') -> Dict[str, str]:
    """
    获取仓库大小信息

    返回: {'repo_size': 仓库大小, 'git_size': .git 目录大小}
    """
    repo_root = get_repo_root(repo_path)

    # 计算仓库总大小（不包含 .git）
    total_size = 0
    git_size = 0

    for root, dirs, files in os.walk(repo_root):
        # 计算 .git 目录大小
        if '.git' in root:
            for f in files:
                fp = os.path.join(root, f)
                try:
                    git_size += os.path.getsize(fp)
                except OSError:
                    pass
            continue

        # 过滤 .git 目录
        if '.git' in dirs:
            dirs.remove('.git')

        for f in files:
            fp = os.path.join(root, f)
            try:
                total_size += os.path.getsize(fp)
            except OSError:
                pass

    return {
        'repo_size': format_size(total_size),
        'git_size': format_size(git_size),
        'total_size': format_size(total_size + git_size)
    }


def format_size(size_bytes: int) -> str:
    """格式化文件大小"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} PB"


def get_recent_commits(repo_path: str = '.', count: int = 5) -> List[Dict[str, str]]:
    """
    获取最近的 commit 记录

    返回: [{'hash': 短哈希, 'author': 作者, 'date': 日期, 'message': 消息}]
    """
    result = subprocess.run(
        ['git', 'log', f'-{count}', '--pretty=format:%h|%an|%ad|%s', '--date=short'],
        cwd=repo_path,
        capture_output=True,
        text=True
    )

    commits = []
    if result.returncode == 0:
        for line in result.stdout.strip().split('\n'):
            if line:
                parts = line.split('|', 3)
                if len(parts) == 4:
                    commits.append({
                        'hash': parts[0],
                        'author': parts[1],
                        'date': parts[2],
                        'message': parts[3][:50] + ('...' if len(parts[3]) > 50 else '')
                    })

    return commits


def get_branch_info(repo_path: str = '.') -> Dict[str, any]:
    """获取分支信息"""
    # 当前分支
    result = subprocess.run(
        ['git', 'branch', '--show-current'],
        cwd=repo_path,
        capture_output=True,
        text=True
    )
    current_branch = result.stdout.strip() if result.returncode == 0 else 'unknown'

    # 分支数量
    result = subprocess.run(
        ['git', 'branch', '-a'],
        cwd=repo_path,
        capture_output=True,
        text=True
    )
    branch_count = len([b for b in result.stdout.strip().split('\n') if b.strip()]) if result.returncode == 0 else 0

    return {
        'current_branch': current_branch,
        'branch_count': branch_count
    }


def get_first_commit_date(repo_path: str = '.') -> str:
    """获取首次 commit 日期"""
    result = subprocess.run(
        ['git', 'log', '--reverse', '--format=%ad', '--date=short', '-1'],
        cwd=repo_path,
        capture_output=True,
        text=True
    )
    return result.stdout.strip() if result.returncode == 0 else 'unknown'


def get_all_stats(repo_path: str = '.') -> Dict[str, any]:
    """获取所有统计信息"""
    return {
        'lines_by_language': count_lines_by_language(repo_path),
        'commit_stats': get_commit_stats(repo_path),
        'repo_size': get_repo_size(repo_path),
        'recent_commits': get_recent_commits(repo_path),
        'branch_info': get_branch_info(repo_path),
        'first_commit_date': get_first_commit_date(repo_path),
    }
