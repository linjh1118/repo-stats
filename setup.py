#!/usr/bin/env python3
"""repo-stats 安装脚本"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="repo-stats",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="快速统计 Git 仓库信息的 CLI 工具",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/repo-stats",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Version Control :: Git",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
        "Environment :: Console",
    ],
    python_requires=">=3.7",
    entry_points={
        "console_scripts": [
            "repo-stats=repo_stats.cli:main",
        ],
    },
    keywords="git statistics cli repository code-analysis",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/repo-stats/issues",
        "Source": "https://github.com/yourusername/repo-stats",
    },
)
