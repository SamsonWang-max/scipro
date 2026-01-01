#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
部署脚本
Deploy Script

用于发布和部署 SciVis Pro
"""

import os
import sys
import subprocess
from pathlib import Path
from datetime import datetime


# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent


def get_version():
    """获取当前版本号"""
    # 从 pyproject.toml 读取版本
    pyproject = PROJECT_ROOT / "pyproject.toml"
    
    with open(pyproject, "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("version"):
                # version = "1.0.0"
                version = line.split("=")[1].strip().strip('"')
                return version
                
    return "0.0.0"


def update_version(new_version: str):
    """更新版本号"""
    files_to_update = [
        PROJECT_ROOT / "pyproject.toml",
        PROJECT_ROOT / "src" / "__init__.py",
    ]
    
    old_version = get_version()
    
    for file_path in files_to_update:
        if file_path.exists():
            content = file_path.read_text(encoding="utf-8")
            content = content.replace(f'version = "{old_version}"', f'version = "{new_version}"')
            content = content.replace(f'__version__ = "{old_version}"', f'__version__ = "{new_version}"')
            file_path.write_text(content, encoding="utf-8")
            print(f"已更新: {file_path}")
            
    print(f"版本号已从 {old_version} 更新为 {new_version}")


def build_package():
    """构建发布包"""
    print("构建发布包...")
    
    # 清理旧的构建
    dist_dir = PROJECT_ROOT / "dist"
    if dist_dir.exists():
        import shutil
        shutil.rmtree(dist_dir)
        
    # 使用 poetry 构建
    subprocess.run([
        "poetry", "build"
    ], cwd=PROJECT_ROOT, check=True)
    
    print("发布包构建完成")


def publish_pypi(test: bool = True):
    """发布到 PyPI"""
    print(f"发布到 {'TestPyPI' if test else 'PyPI'}...")
    
    if test:
        subprocess.run([
            "poetry", "publish", "-r", "testpypi"
        ], cwd=PROJECT_ROOT)
    else:
        subprocess.run([
            "poetry", "publish"
        ], cwd=PROJECT_ROOT)
        
    print("发布完成")


def create_release_notes(version: str):
    """创建发布说明"""
    template = f"""# SciVis Pro v{version} 发布说明

发布日期: {datetime.now().strftime('%Y-%m-%d')}

## 新功能

- 

## 改进

- 

## 修复

- 

## 已知问题

- 

## 升级说明

```bash
pip install --upgrade scivis-pro
```

## 感谢

感谢所有贡献者和用户的支持！
"""
    
    release_notes_dir = PROJECT_ROOT / "docs" / "releases"
    release_notes_dir.mkdir(parents=True, exist_ok=True)
    
    release_file = release_notes_dir / f"v{version}.md"
    release_file.write_text(template, encoding="utf-8")
    
    print(f"发布说明已创建: {release_file}")
    return release_file


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="SciVis Pro 部署脚本")
    parser.add_argument("command", 
                       choices=["version", "bump", "build", "publish", "release"],
                       help="部署命令")
    parser.add_argument("--version", type=str, help="新版本号")
    parser.add_argument("--test", action="store_true", help="发布到测试 PyPI")
    
    args = parser.parse_args()
    
    print("=" * 60)
    print(f"SciVis Pro 部署脚本")
    print(f"当前版本: {get_version()}")
    print("=" * 60)
    
    if args.command == "version":
        print(f"当前版本: {get_version()}")
        
    elif args.command == "bump":
        if not args.version:
            print("请使用 --version 指定新版本号")
            sys.exit(1)
        update_version(args.version)
        
    elif args.command == "build":
        build_package()
        
    elif args.command == "publish":
        build_package()
        publish_pypi(test=args.test)
        
    elif args.command == "release":
        if not args.version:
            print("请使用 --version 指定版本号")
            sys.exit(1)
            
        # 完整发布流程
        update_version(args.version)
        create_release_notes(args.version)
        build_package()
        
        print("\n发布准备完成！")
        print("请执行以下步骤完成发布：")
        print(f"1. 检查并编辑发布说明: docs/releases/v{args.version}.md")
        print("2. 提交所有更改并推送到远程仓库")
        print(f"3. 创建 Git 标签: git tag v{args.version}")
        print(f"4. 推送标签: git push origin v{args.version}")
        print("5. 运行 'python scripts/deploy.py publish' 发布到 PyPI")


if __name__ == "__main__":
    main()

