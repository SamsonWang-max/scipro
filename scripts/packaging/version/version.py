"""
版本号管理
Version Management
"""

import re
from pathlib import Path
from typing import Tuple

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent

# 版本文件位置
VERSION_FILE = PROJECT_ROOT / "src" / "__init__.py"
PYPROJECT_FILE = PROJECT_ROOT / "pyproject.toml"
SETUP_FILE = PROJECT_ROOT / "setup.py"


def get_current_version() -> str:
    """获取当前版本号"""
    # 从 __init__.py 读取
    if VERSION_FILE.exists():
        content = VERSION_FILE.read_text(encoding='utf-8')
        match = re.search(r'__version__\s*=\s*["\']([^"\']+)["\']', content)
        if match:
            return match.group(1)
    
    # 从 pyproject.toml 读取
    if PYPROJECT_FILE.exists():
        content = PYPROJECT_FILE.read_text(encoding='utf-8')
        match = re.search(r'version\s*=\s*["\']([^"\']+)["\']', content)
        if match:
            return match.group(1)
    
    # 默认版本
    return "1.0.0"


def set_version(version: str):
    """设置版本号"""
    version_pattern = r'(\d+)\.(\d+)\.(\d+)(?:-(\w+))?'
    if not re.match(version_pattern, version):
        raise ValueError(f"Invalid version format: {version}. Use X.Y.Z or X.Y.Z-tag")
    
    # 更新 __init__.py
    if VERSION_FILE.exists():
        content = VERSION_FILE.read_text(encoding='utf-8')
        content = re.sub(
            r'__version__\s*=\s*["\'][^"\']+["\']',
            f'__version__ = "{version}"',
            content
        )
        VERSION_FILE.write_text(content, encoding='utf-8')
        print(f"Updated {VERSION_FILE} to version {version}")
    
    # 更新 pyproject.toml
    if PYPROJECT_FILE.exists():
        content = PYPROJECT_FILE.read_text(encoding='utf-8')
        content = re.sub(
            r'version\s*=\s*["\'][^"\']+["\']',
            f'version = "{version}"',
            content
        )
        PYPROJECT_FILE.write_text(content, encoding='utf-8')
        print(f"Updated {PYPROJECT_FILE} to version {version}")
    
    # 更新 setup.py（如果存在）
    if SETUP_FILE.exists():
        content = SETUP_FILE.read_text(encoding='utf-8')
        content = re.sub(
            r'version\s*=\s*["\'][^"\']+["\']',
            f'version = "{version}"',
            content
        )
        SETUP_FILE.write_text(content, encoding='utf-8')
        print(f"Updated {SETUP_FILE} to version {version}")


def increment_version(part: str = "patch") -> str:
    """
    增加版本号
    
    Args:
        part: 'major', 'minor', 或 'patch'
    
    Returns:
        新版本号
    """
    current = get_current_version()
    parts = current.split('.')
    
    major, minor, patch = map(int, parts[:3])
    
    if part == "major":
        major += 1
        minor = 0
        patch = 0
    elif part == "minor":
        minor += 1
        patch = 0
    elif part == "patch":
        patch += 1
    else:
        raise ValueError(f"Invalid part: {part}. Use 'major', 'minor', or 'patch'")
    
    new_version = f"{major}.{minor}.{patch}"
    set_version(new_version)
    return new_version


def parse_version(version: str) -> Tuple[int, int, int, str]:
    """
    解析版本号
    
    Returns:
        (major, minor, patch, tag)
    """
    match = re.match(r'(\d+)\.(\d+)\.(\d+)(?:-(\w+))?', version)
    if not match:
        raise ValueError(f"Invalid version format: {version}")
    
    major, minor, patch = map(int, match.groups()[:3])
    tag = match.group(4) or ""
    
    return major, minor, patch, tag


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print(f"Current version: {get_current_version()}")
        print("\nUsage:")
        print("  python version.py get                    # Get current version")
        print("  python version.py set <version>          # Set version")
        print("  python version.py increment <part>       # Increment version (major/minor/patch)")
    elif sys.argv[1] == "get":
        print(get_current_version())
    elif sys.argv[1] == "set":
        if len(sys.argv) < 3:
            print("Error: Version required")
            sys.exit(1)
        set_version(sys.argv[2])
    elif sys.argv[1] == "increment":
        part = sys.argv[2] if len(sys.argv) > 2 else "patch"
        new_version = increment_version(part)
        print(f"Version incremented to: {new_version}")
    else:
        print(f"Unknown command: {sys.argv[1]}")

