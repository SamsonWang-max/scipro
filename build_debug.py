"""
调试版打包脚本（带控制台）
Debug Build Script (with console)
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent
APP_NAME = "SciVis Pro Debug"

def run_command(cmd, check=True):
    """运行命令"""
    print(f"执行: {cmd}")
    result = subprocess.run(cmd, shell=True, check=check)
    return result

def build_debug():
    """构建调试版可执行文件（带控制台）"""
    print("\n开始打包调试版本（带控制台）...")
    
    # 清理旧的构建文件
    build_dir = PROJECT_ROOT / "build"
    dist_dir = PROJECT_ROOT / "dist"
    
    if build_dir.exists():
        print(f"清理构建目录: {build_dir}")
        shutil.rmtree(build_dir)
    
    # 切换到项目根目录
    os.chdir(PROJECT_ROOT)
    
    # 构建命令（注意：去掉了 --noconsole）
    main_script = PROJECT_ROOT / "main.py"
    
    if not main_script.exists():
        print(f"错误: 找不到入口文件 {main_script}")
        return False
    
    # 调试版 PyInstaller 命令（带控制台）
    cmd = f'{sys.executable} -m PyInstaller --name "{APP_NAME}" --onefile --console --clean --clean '
    cmd += f'--add-data "src{os.pathsep}src" '
    cmd += f'--hidden-import PyQt6.QtCore --hidden-import PyQt6.QtGui --hidden-import PyQt6.QtWidgets '
    cmd += f'--hidden-import numpy --hidden-import pandas --hidden-import matplotlib '
    cmd += f'"{main_script}"'
    
    try:
        run_command(cmd)
        print("\n[OK] 调试版打包完成！")
        print(f"输出目录: {dist_dir}")
        if (dist_dir / f"{APP_NAME}.exe").exists():
            print(f"可执行文件: {dist_dir / f'{APP_NAME}.exe'}")
            print("\n提示: 运行此文件可以看到错误信息")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n[X] 打包失败: {e}")
        return False

def main():
    print("=" * 60)
    print(f"SciVis Pro 调试版打包工具")
    print("=" * 60)
    
    if build_debug():
        print("\n调试版打包成功！")
        print("请运行 dist/SciVis Pro Debug.exe 查看错误信息")
    else:
        print("\n打包失败，请检查错误信息")

if __name__ == "__main__":
    main()

