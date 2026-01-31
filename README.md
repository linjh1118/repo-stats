# repo-stats

快速统计 Git 仓库信息的 CLI 工具。

## 功能特性

- 按语言分类统计代码行数
- 统计 commit 数量和贡献者
- 显示仓库大小（代码/Git/.git 目录）
- 显示最近的 commit 记录
- 彩色终端输出
- 支持多种编程语言识别

## 安装

```bash
# 从源码安装
git clone https://github.com/yourusername/repo-stats.git
cd repo-stats
pip install -e .

# 或者直接安装
pip install .
```

## 使用方法

```bash
# 统计当前目录的 git 仓库
repo-stats

# 统计指定路径的仓库
repo-stats /path/to/repo

# 只显示代码行数统计
repo-stats --lines

# 只显示 commit 统计
repo-stats --commits

# 只显示仓库大小
repo-stats --size

# 显示最近 10 条 commit
repo-stats --recent 10

# 禁用彩色输出
repo-stats --no-color

# 查看帮助
repo-stats --help
```

## 输出示例

```
══════════════════════════════════════════════════
  Git Repository Statistics
══════════════════════════════════════════════════

▸ Branch Info
────────────────────────────────────────
  Current Branch      : main
  Total Branches      : 3
  First Commit        : 2024-01-15

▸ Repository Size
────────────────────────────────────────
  Code Size           : 125.3 KB
  .git Size           : 1.2 MB
  Total Size          : 1.3 MB

▸ Lines of Code by Language
────────────────────────────────────────
  Language              Files     Lines
  ─────────────────────────────────────
  Python                12        1,234
  JavaScript            5         567
  Markdown              3         89

  Total: 20 files, 1,890 lines

▸ Commit Statistics
────────────────────────────────────────
  Total Commits       : 42

  Contributors:
  Author                          Commits
  ──────────────────────────────────────
  John Doe                        25
  Jane Smith                      17

▸ Recent Commits
────────────────────────────────────────
  abc1234 2024-01-20 John Doe
         Add new feature for user authentication
  def5678 2024-01-19 Jane Smith
         Fix bug in data processing module
```

## 支持的语言

支持 50+ 种编程语言和文件类型，包括：

- Python, JavaScript, TypeScript
- Java, C, C++, C#
- Go, Rust, Ruby, PHP
- Swift, Kotlin, Scala
- HTML, CSS, SCSS
- JSON, YAML, XML
- Markdown, Shell 脚本
- 等等...

## 开发

```bash
# 克隆仓库
git clone https://github.com/yourusername/repo-stats.git
cd repo-stats

# 开发模式安装
pip install -e .

# 运行测试
python3 -m repo_stats.cli
```

## 许可证

MIT License
