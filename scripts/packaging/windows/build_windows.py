"""
Windows 构建脚本
Windows Build Script
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
BUILD_DIR = PROJECT_ROOT / "build"
DIST_DIR = PROJECT_ROOT / "dist"
PACKAGING_DIR = Path(__file__).parent

APP_NAME = "SciVis Pro"
APP_VERSION = "1.0.0"


def run_command(cmd, check=True):
    """运行命令"""
    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=True, check=check)
    return result


def clean_build():
    """清理构建目录"""
    print("Cleaning build directories...")
    if BUILD_DIR.exists():
        shutil.rmtree(BUILD_DIR)
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    print("Clean complete.")


def build_exe():
    """使用 PyInstaller 构建可执行文件"""
    print("Building executable with PyInstaller...")
    
    spec_file = PACKAGING_DIR.parent / "pyinstaller.spec"
    config_file = PACKAGING_DIR.parent / "pyinstaller_config.py"
    
    if not spec_file.exists():
        print(f"Warning: Spec file not found: {spec_file}")
        print("Creating basic PyInstaller command instead...")
        # 使用基本命令
        cmd = f'pyinstaller --name "{APP_NAME}" --onefile --windowed --clean main.py'
        run_command(cmd)
        return
    
    # 切换到项目根目录
    os.chdir(PROJECT_ROOT)
    
    # 运行 PyInstaller
    cmd = f'pyinstaller --clean "{spec_file}"'
    run_command(cmd)
    
    print("Build complete.")


def create_installer():
    """使用 Inno Setup 创建安装程序"""
    print("Creating installer with Inno Setup...")
    
    iss_file = PACKAGING_DIR / "installer.iss"
    
    # 检查 Inno Setup 是否安装
    inno_compiler = r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
    if not os.path.exists(inno_compiler):
        inno_compiler = r"C:\Program Files\Inno Setup 6\ISCC.exe"
    
    if not os.path.exists(inno_compiler):
        print("Warning: Inno Setup not found. Installer creation skipped.")
        print("Please install Inno Setup and run this script again.")
        return
    
    # 编译安装程序
    cmd = f'"{inno_compiler}" "{iss_file}"'
    run_command(cmd)
    
    print("Installer created.")


def main():
    """主函数"""
    print(f"Building {APP_NAME} {APP_VERSION} for Windows...")
    
    # 清理
    clean_build()
    
    # 构建可执行文件
    build_exe()
    
    # 创建安装程序
    create_installer()
    
    print("\nBuild complete!")
    print(f"Output: {DIST_DIR}")
    print(f"Installer: {DIST_DIR / f'{APP_NAME}_Setup.exe'}")


if __name__ == "__main__":
    main()

