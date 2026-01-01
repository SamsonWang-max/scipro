#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
构建脚本
Build Script

用于打包和构建 SciVis Pro 应用程序
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path
from datetime import datetime


# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
BUILD_DIR = PROJECT_ROOT / "build"
DIST_DIR = PROJECT_ROOT / "dist"


def clean():
    """清理构建目录"""
    print("清理构建目录...")
    
    dirs_to_clean = [BUILD_DIR, DIST_DIR]
    
    for dir_path in dirs_to_clean:
        if dir_path.exists():
            shutil.rmtree(dir_path)
            print(f"  已删除: {dir_path}")
            
    # 清理 __pycache__
    for cache_dir in PROJECT_ROOT.rglob("__pycache__"):
        shutil.rmtree(cache_dir)
        
    print("清理完成")


def install_dependencies():
    """安装依赖"""
    print("安装依赖...")
    
    subprocess.run([
        sys.executable, "-m", "pip", "install", "-r", 
        str(PROJECT_ROOT / "requirements.txt")
    ], check=True)
    
    print("依赖安装完成")


def run_tests():
    """运行测试"""
    print("运行测试...")
    
    result = subprocess.run([
        sys.executable, "-m", "pytest", 
        str(PROJECT_ROOT / "tests"),
        "-v", "--tb=short"
    ])
    
    if result.returncode != 0:
        print("测试失败！")
        return False
        
    print("测试通过")
    return True


def build_exe():
    """使用 PyInstaller 打包为可执行文件"""
    print("打包应用程序...")
    
    # 确保 PyInstaller 已安装
    subprocess.run([
        sys.executable, "-m", "pip", "install", "pyinstaller"
    ], check=True)
    
    # PyInstaller 参数
    args = [
        sys.executable, "-m", "PyInstaller",
        "--name=SciVisPro",
        "--windowed",
        "--onedir",
        f"--distpath={DIST_DIR}",
        f"--workpath={BUILD_DIR}",
        "--clean",
        # 添加数据文件
        f"--add-data={PROJECT_ROOT / 'src' / 'resources'};src/resources",
        f"--add-data={PROJECT_ROOT / 'config'};config",
        # 隐藏导入
        "--hidden-import=PyQt6.sip",
        "--hidden-import=matplotlib.backends.backend_qt5agg",
        # 图标（如果存在）
        # "--icon=src/resources/icons/app.ico",
        str(PROJECT_ROOT / "main.py"),
    ]
    
    subprocess.run(args, check=True)
    
    print(f"打包完成，输出目录: {DIST_DIR}")


def create_installer():
    """创建安装程序（仅 Windows）"""
    if sys.platform != "win32":
        print("创建安装程序仅支持 Windows")
        return
        
    print("创建安装程序...")
    # 这里可以集成 NSIS 或 Inno Setup
    print("安装程序创建功能待实现")


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="SciVis Pro 构建脚本")
    parser.add_argument("command", choices=["clean", "test", "build", "all"],
                       help="构建命令")
    parser.add_argument("--skip-tests", action="store_true",
                       help="跳过测试")
    
    args = parser.parse_args()
    
    print("=" * 60)
    print(f"SciVis Pro 构建脚本")
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    if args.command == "clean":
        clean()
        
    elif args.command == "test":
        run_tests()
        
    elif args.command == "build":
        if not args.skip_tests:
            if not run_tests():
                print("由于测试失败，构建已取消")
                sys.exit(1)
        build_exe()
        
    elif args.command == "all":
        clean()
        install_dependencies()
        if not args.skip_tests:
            if not run_tests():
                print("由于测试失败，构建已取消")
                sys.exit(1)
        build_exe()
        
    print("\n完成！")


if __name__ == "__main__":
    main()

