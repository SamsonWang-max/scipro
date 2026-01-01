"""
macOS 构建脚本
macOS Build Script
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent.parent
BUILD_DIR = PROJECT_ROOT / "build"
DIST_DIR = PROJECT_ROOT / "dist"
PACKAGING_DIR = Path(__file__).parent

APP_NAME = "SciVis Pro"
APP_VERSION = "1.0.0"
APP_BUNDLE = f"{APP_NAME}.app"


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


def build_app():
    """使用 PyInstaller 构建 .app 包"""
    print("Building .app bundle with PyInstaller...")
    
    spec_file = PACKAGING_DIR.parent / "pyinstaller.spec"
    
    # 切换到项目根目录
    os.chdir(PROJECT_ROOT)
    
    # 运行 PyInstaller（目录模式）
    cmd = f'pyinstaller --clean --windowed --onedir "{spec_file}"'
    run_command(cmd)
    
    # 重命名并移动到正确位置
    app_source = DIST_DIR / APP_NAME
    app_dest = DIST_DIR / APP_BUNDLE
    
    if app_dest.exists():
        shutil.rmtree(app_dest)
    
    if app_source.exists():
        shutil.move(str(app_source), str(app_dest))
    
    print("App bundle created.")


def setup_app_bundle():
    """设置 .app 包结构"""
    print("Setting up app bundle structure...")
    
    app_path = DIST_DIR / APP_BUNDLE
    if not app_path.exists():
        print("Error: App bundle not found!")
        return
    
    # 复制 Info.plist
    info_plist = PACKAGING_DIR / "Info.plist"
    if info_plist.exists():
        contents_dir = app_path / "Contents"
        if not contents_dir.exists():
            # 如果 PyInstaller 没有创建 Contents 目录，需要手动调整
            print("Warning: Contents directory not found. App structure may need manual adjustment.")
        else:
            plist_dest = contents_dir / "Info.plist"
            shutil.copy(str(info_plist), str(plist_dest))
            print("Info.plist copied.")
    
    # 设置权限
    run_command(f'chmod +x "{app_path}/Contents/MacOS/{APP_NAME}"')
    
    print("App bundle setup complete.")


def code_sign():
    """代码签名（需要开发者证书）"""
    print("Code signing...")
    
    app_path = DIST_DIR / APP_BUNDLE
    if not app_path.exists():
        print("Error: App bundle not found!")
        return
    
    # 检查是否有签名证书
    identity = os.environ.get('CODESIGN_IDENTITY')
    if not identity:
        print("Warning: CODESIGN_IDENTITY not set. Skipping code signing.")
        print("Set CODESIGN_IDENTITY environment variable to enable code signing.")
        return
    
    # 签名
    cmd = f'codesign --deep --force --verify --verbose --sign "{identity}" "{app_path}"'
    run_command(cmd)
    
    # 验证签名
    run_command(f'codesign --verify --deep --strict --verbose=2 "{app_path}"')
    
    print("Code signing complete.")


def create_dmg():
    """创建 DMG 镜像"""
    print("Creating DMG image...")
    
    app_path = DIST_DIR / APP_BUNDLE
    dmg_name = f"{APP_NAME}-{APP_VERSION}.dmg"
    dmg_path = DIST_DIR / dmg_name
    
    if not app_path.exists():
        print("Error: App bundle not found!")
        return
    
    # 创建临时目录用于 DMG
    temp_dir = DIST_DIR / "dmg_temp"
    if temp_dir.exists():
        shutil.rmtree(temp_dir)
    temp_dir.mkdir()
    
    # 复制应用
    shutil.copytree(str(app_path), str(temp_dir / APP_BUNDLE))
    
    # 创建 Applications 链接
    applications_link = temp_dir / "Applications"
    run_command(f'ln -s /Applications "{applications_link}"')
    
    # 创建 DMG
    if dmg_path.exists():
        os.remove(str(dmg_path))
    
    cmd = f'hdiutil create -volname "{APP_NAME}" -srcfolder "{temp_dir}" -ov -format UDZO "{dmg_path}"'
    run_command(cmd)
    
    # 清理临时目录
    shutil.rmtree(temp_dir)
    
    print(f"DMG created: {dmg_path}")


def notarize():
    """公证（需要 Apple Developer 账号）"""
    print("Notarizing...")
    
    app_path = DIST_DIR / APP_BUNDLE
    dmg_path = DIST_DIR / f"{APP_NAME}-{APP_VERSION}.dmg"
    
    # 检查环境变量
    apple_id = os.environ.get('APPLE_ID')
    app_specific_password = os.environ.get('APPLE_APP_SPECIFIC_PASSWORD')
    team_id = os.environ.get('APPLE_TEAM_ID')
    
    if not all([apple_id, app_specific_password, team_id]):
        print("Warning: Notarization credentials not set. Skipping notarization.")
        print("Set APPLE_ID, APPLE_APP_SPECIFIC_PASSWORD, and APPLE_TEAM_ID to enable notarization.")
        return
    
    # 上传公证
    cmd = f'xcrun altool --notarize-app --primary-bundle-id "com.scivispro.app" --username "{apple_id}" --password "{app_specific_password}" --team-id "{team_id}" --file "{dmg_path}"'
    run_command(cmd)
    
    print("Notarization submitted. Check status with xcrun altool --notarization-info")


def main():
    """主函数"""
    print(f"Building {APP_NAME} {APP_VERSION} for macOS...")
    
    # 清理
    clean_build()
    
    # 构建应用包
    build_app()
    
    # 设置应用包
    setup_app_bundle()
    
    # 代码签名（可选）
    if os.environ.get('CODESIGN_IDENTITY'):
        code_sign()
    
    # 创建 DMG
    create_dmg()
    
    # 公证（可选）
    if os.environ.get('APPLE_ID'):
        notarize()
    
    print("\nBuild complete!")
    print(f"App bundle: {DIST_DIR / APP_BUNDLE}")
    print(f"DMG: {DIST_DIR / f'{APP_NAME}-{APP_VERSION}.dmg'}")


if __name__ == "__main__":
    main()

