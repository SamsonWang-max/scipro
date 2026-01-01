"""
发布准备脚本
Release Preparation Script
"""

import argparse
import subprocess
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
CHANGELOG_FILE = PROJECT_ROOT / "CHANGELOG.md"
RELEASE_NOTES_FILE = PROJECT_ROOT / "RELEASE_NOTES.md"


def get_git_log(since_tag=None):
    """获取 git 提交日志"""
    cmd = ["git", "log", "--pretty=format:%h - %s (%an, %ar)"]
    
    if since_tag:
        cmd.append(f"{since_tag}..HEAD")
    
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return result.stdout.split('\n')


def get_latest_tag():
    """获取最新标签"""
    result = subprocess.run(
        ["git", "describe", "--tags", "--abbrev=0"],
        capture_output=True,
        text=True
    )
    return result.stdout.strip() if result.returncode == 0 else None


def generate_changelog(version, since_tag=None):
    """生成更新日志"""
    commits = get_git_log(since_tag)
    
    changelog_entry = f"""## [{version}] - {datetime.now().strftime('%Y-%m-%d')}

### Added
- 

### Changed
- 

### Fixed
- 

### Removed
- 

### Commit History
"""
    
    for commit in commits[:20]:  # 限制最近 20 个提交
        if commit.strip():
            changelog_entry += f"- {commit}\n"
    
    changelog_entry += "\n"
    
    # 读取现有 changelog
    if CHANGELOG_FILE.exists():
        content = CHANGELOG_FILE.read_text(encoding='utf-8')
        
        # 插入新条目到文件开头
        if "# Changelog" in content:
            content = content.replace("# Changelog", f"# Changelog\n\n{changelog_entry}")
        else:
            content = f"# Changelog\n\n{changelog_entry}{content}"
    else:
        content = f"# Changelog\n\n{changelog_entry}"
    
    CHANGELOG_FILE.write_text(content, encoding='utf-8')
    print(f"Changelog updated: {CHANGELOG_FILE}")


def generate_release_notes(version):
    """生成发布说明"""
    latest_tag = get_latest_tag()
    commits = get_git_log(latest_tag)
    
    notes = f"""# SciVis Pro {version}

Release Date: {datetime.now().strftime('%Y-%m-%d')}

## What's New

### Features
- 

### Improvements
- 

### Bug Fixes
- 

## Installation

### Windows
Download and run the installer: `SciVis Pro_Setup_{version}.exe`

### macOS
Download and open the DMG: `SciVis Pro-{version}.dmg`

### Linux
Download the AppImage or install the .deb/.rpm package.

## Upgrade Notes

- 

## Full Changelog

"""
    
    for commit in commits[:30]:
        if commit.strip():
            notes += f"- {commit}\n"
    
    RELEASE_NOTES_FILE.write_text(notes, encoding='utf-8')
    print(f"Release notes generated: {RELEASE_NOTES_FILE}")


def main():
    parser = argparse.ArgumentParser(description="Prepare release")
    parser.add_argument("--version", required=True, help="Release version")
    parser.add_argument("--since", help="Tag to generate changelog since")
    
    args = parser.parse_args()
    
    version = args.version
    since_tag = args.since or get_latest_tag()
    
    print(f"Preparing release {version}...")
    print(f"Generating changelog since: {since_tag or 'beginning'}")
    
    # 生成更新日志
    generate_changelog(version, since_tag)
    
    # 生成发布说明
    generate_release_notes(version)
    
    print("\nRelease preparation complete!")
    print(f"\nNext steps:")
    print(f"1. Review {CHANGELOG_FILE}")
    print(f"2. Review {RELEASE_NOTES_FILE}")
    print(f"3. Commit changes: git add . && git commit -m 'Prepare release {version}'")
    print(f"4. Create tag: git tag -a v{version} -m 'Release {version}'")
    print(f"5. Push: git push && git push --tags")


if __name__ == "__main__":
    main()

