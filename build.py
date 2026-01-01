"""
快速打包脚本
Quick Build Script
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent
APP_NAME = "SciVis Pro"

def run_command(cmd, check=True):
    """运行命令"""
    print(f"执行: {cmd}")
    result = subprocess.run(cmd, shell=True, check=check)
    return result

def check_dependencies():
    """检查依赖"""
    print("检查依赖...")
    
    # 检查 PyInstaller
    try:
        import PyInstaller
        print(f"[OK] PyInstaller 已安装: {PyInstaller.__version__}")
    except ImportError:
        print("[X] PyInstaller 未安装")
        print("正在安装 PyInstaller...")
        run_command(f"{sys.executable} -m pip install pyinstaller")
    
    # 检查主要依赖
    try:
        import PyQt6
        print("[OK] PyQt6 已安装")
    except ImportError:
        print("[X] PyQt6 未安装，请先安装依赖: pip install -r requirements.txt")
        return False
    
    return True

def build():
    """构建可执行文件"""
    print("\n开始打包...")
    
    # 清理旧的构建文件
    build_dir = PROJECT_ROOT / "build"
    dist_dir = PROJECT_ROOT / "dist"
    
    if build_dir.exists():
        print(f"清理构建目录: {build_dir}")
        shutil.rmtree(build_dir)
    
    # 切换到项目根目录
    os.chdir(PROJECT_ROOT)
    
    # 构建命令
    main_script = PROJECT_ROOT / "main.py"
    
    if not main_script.exists():
        print(f"错误: 找不到入口文件 {main_script}")
        return False
    
    # 基本 PyInstaller 命令（使用 python -m PyInstaller）
    cmd = f'{sys.executable} -m PyInstaller --name "{APP_NAME}" --onefile --noconsole --clean --clean '
    cmd += f'--add-data "src{os.pathsep}src" '
    cmd += f'--hidden-import PyQt6.QtCore --hidden-import PyQt6.QtGui --hidden-import PyQt6.QtWidgets '
    cmd += f'--hidden-import numpy --hidden-import pandas --hidden-import matplotlib '
    cmd += f'"{main_script}"'
    
    try:
        run_command(cmd)
        print("\n[OK] 打包完成！")
        print(f"输出目录: {dist_dir}")
        if (dist_dir / f"{APP_NAME}.exe").exists():
            print(f"可执行文件: {dist_dir / f'{APP_NAME}.exe'}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n[X] 打包失败: {e}")
        return False

def main():
    print("=" * 60)
    print(f"SciVis Pro 打包工具")
    print("=" * 60)
    
    if not check_dependencies():
        print("\n请先安装依赖:")
        print("  pip install -r requirements.txt")
        return
    
    if build():
        print("\n打包成功！")
    else:
        print("\n打包失败，请检查错误信息")

if __name__ == "__main__":
    main()

