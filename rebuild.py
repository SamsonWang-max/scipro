"""
重新打包脚本（自动关闭旧进程）
"""

import os
import sys
import subprocess
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent

def kill_existing_processes():
    """关闭正在运行的 SciVis Pro 进程"""
    print("检查并关闭正在运行的进程...")
    
    try:
        # Windows 命令：查找并关闭进程
        result = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq SciVis Pro.exe"],
            capture_output=True,
            text=True
        )
        
        if "SciVis Pro.exe" in result.stdout:
            print("发现正在运行的进程，正在关闭...")
            subprocess.run(["taskkill", "/F", "/IM", "SciVis Pro.exe"], 
                         capture_output=True)
            time.sleep(2)  # 等待进程完全关闭
            print("进程已关闭")
        else:
            print("没有发现正在运行的进程")
    except Exception as e:
        print(f"关闭进程时出错（可能没有运行）: {e}")

def main():
    print("=" * 60)
    print("SciVis Pro 重新打包")
    print("=" * 60)
    
    # 关闭旧进程
    kill_existing_processes()
    
    # 运行打包脚本
    print("\n开始打包...")
    os.chdir(PROJECT_ROOT)
    subprocess.run([sys.executable, "build.py"])

if __name__ == "__main__":
    main()

