"""
Linux 构建脚本
Linux Build Script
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

APP_NAME = "scivis-pro"
APP_VERSION = "1.0.0"
APP_DISPLAY_NAME = "SciVis Pro"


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


def build_appimage():
    """构建 AppImage"""
    print("Building AppImage...")
    
    spec_file = PACKAGING_DIR.parent / "pyinstaller.spec"
    
    # 切换到项目根目录
    os.chdir(PROJECT_ROOT)
    
    # 运行 PyInstaller（目录模式）
    cmd = f'pyinstaller --clean --onedir "{spec_file}"'
    run_command(cmd)
    
    # 创建 AppDir 结构
    appdir = DIST_DIR / "AppDir"
    if appdir.exists():
        shutil.rmtree(appdir)
    appdir.mkdir()
    
    # 复制文件
    app_bin = DIST_DIR / APP_DISPLAY_NAME
    if app_bin.exists():
        # 复制到 AppDir/usr/bin
        usr_bin = appdir / "usr" / "bin"
        usr_bin.mkdir(parents=True)
        shutil.copytree(str(app_bin), str(usr_bin / APP_NAME))
        
        # 复制 desktop 文件
        desktop_file = PACKAGING_DIR / "scivis-pro.desktop"
        if desktop_file.exists():
            apps_dir = appdir / "usr" / "share" / "applications"
            apps_dir.mkdir(parents=True)
            shutil.copy(str(desktop_file), str(apps_dir / "scivis-pro.desktop"))
        
        # 复制图标
        icon_dir = appdir / "usr" / "share" / "icons" / "hicolor" / "256x256" / "apps"
        icon_dir.mkdir(parents=True)
        icon_src = PROJECT_ROOT / "src" / "resources" / "icons" / "app.png"
        if icon_src.exists():
            shutil.copy(str(icon_src), str(icon_dir / "scivis-pro.png"))
        
        # AppRun 脚本
        apprun = appdir / "AppRun"
        apprun.write_text(f"""#!/bin/bash
cd "$(dirname "$0")"
exec ./usr/bin/{APP_NAME}/{APP_DISPLAY_NAME} "$@"
""")
        apprun.chmod(0o755)
        
        # AppImage 工具
        appimagetool = os.environ.get('APPIMAGE_TOOL', 'appimagetool')
        if shutil.which(appimagetool):
            # 创建 AppImage
            appimage_name = f"{APP_NAME}-{APP_VERSION}-x86_64.AppImage"
            appimage_path = DIST_DIR / appimage_name
            
            cmd = f'{appimagetool} "{appdir}" "{appimage_path}"'
            run_command(cmd)
            
            # 设置可执行权限
            appimage_path.chmod(0o755)
            
            print(f"AppImage created: {appimage_path}")
        else:
            print("Warning: appimagetool not found. AppImage creation skipped.")
            print("Install appimagetool from https://github.com/AppImage/AppImageKit")


def build_deb():
    """构建 .deb 包"""
    print("Building .deb package...")
    
    # 检查是否在 Debian/Ubuntu 系统上
    if not Path("/usr/bin/dpkg-deb").exists():
        print("Warning: dpkg-deb not found. .deb package creation skipped.")
        return
    
    deb_dir = DIST_DIR / "deb"
    if deb_dir.exists():
        shutil.rmtree(deb_dir)
    deb_dir.mkdir()
    
    # 创建 DEBIAN 目录
    debian_dir = deb_dir / "DEBIAN"
    debian_dir.mkdir()
    
    # control 文件
    control = debian_dir / "control"
    control.write_text(f"""Package: {APP_NAME}
Version: {APP_VERSION}
Section: science
Priority: optional
Architecture: amd64
Depends: libqt6gui6, libqt6widgets6, libqt6core6
Maintainer: SciVis Pro Team <support@scivispro.com>
Description: Professional scientific visualization software
 SciVis Pro is a professional scientific visualization software
 for creating publication-quality figures and charts.
""")
    
    # 安装文件结构
    usr = deb_dir / "usr"
    bin_dir = usr / "bin"
    bin_dir.mkdir(parents=True)
    
    # 复制应用
    app_bin = DIST_DIR / APP_DISPLAY_NAME
    if app_bin.exists():
        shutil.copytree(str(app_bin), str(bin_dir / APP_NAME))
        
        # 创建符号链接
        link = bin_dir / APP_NAME
        if link.exists():
            link.unlink()
        link.symlink_to(f"{APP_NAME}/{APP_DISPLAY_NAME}")
    
    # 复制 desktop 文件
    desktop_file = PACKAGING_DIR / "scivis-pro.desktop"
    if desktop_file.exists():
        apps_dir = usr / "share" / "applications"
        apps_dir.mkdir(parents=True)
        shutil.copy(str(desktop_file), str(apps_dir / "scivis-pro.desktop"))
    
    # 复制图标
    icon_dir = usr / "share" / "icons" / "hicolor" / "256x256" / "apps"
    icon_dir.mkdir(parents=True)
    icon_src = PROJECT_ROOT / "src" / "resources" / "icons" / "app.png"
    if icon_src.exists():
        shutil.copy(str(icon_src), str(icon_dir / "scivis-pro.png"))
    
    # 构建 .deb
    deb_file = DIST_DIR / f"{APP_NAME}_{APP_VERSION}_amd64.deb"
    cmd = f'dpkg-deb --build "{deb_dir}" "{deb_file}"'
    run_command(cmd)
    
    print(f".deb package created: {deb_file}")


def build_rpm():
    """构建 .rpm 包"""
    print("Building .rpm package...")
    
    # 检查 rpmbuild
    if not shutil.which("rpmbuild"):
        print("Warning: rpmbuild not found. .rpm package creation skipped.")
        return
    
    # 创建 RPM 构建目录结构
    rpmbuild_dir = Path.home() / "rpmbuild"
    for subdir in ["BUILD", "BUILDROOT", "RPMS", "SOURCES", "SPECS", "SRPMS"]:
        (rpmbuild_dir / subdir).mkdir(parents=True, exist_ok=True)
    
    # 创建 spec 文件（简化版）
    spec_content = f"""
Name:           {APP_NAME}
Version:        {APP_VERSION}
Release:        1%{{?dist}}
Summary:        Professional scientific visualization software
License:        MIT
URL:            https://github.com/scivispro/scivis-pro
Source0:        %{{name}}-%{{version}}.tar.gz

%description
SciVis Pro is a professional scientific visualization software
for creating publication-quality figures and charts.

%prep
%setup -q

%build
# Build steps

%install
mkdir -p %{{buildroot}}/usr/bin
mkdir -p %{{buildroot}}/usr/share/applications
# Copy files

%files
/usr/bin/{APP_NAME}
/usr/share/applications/scivis-pro.desktop

%changelog
* {subprocess.check_output(["date", "+%a %b %d %Y"]).decode().strip()} SciVis Pro Team <support@scivispro.com> - {APP_VERSION}-1
- Initial package
"""
    
    spec_file = rpmbuild_dir / "SPECS" / f"{APP_NAME}.spec"
    spec_file.write_text(spec_content)
    
    print("Warning: .rpm package creation requires additional setup.")
    print("Please complete the spec file and build manually:")
    print(f"  rpmbuild -ba {spec_file}")


def main():
    """主函数"""
    print(f"Building {APP_DISPLAY_NAME} {APP_VERSION} for Linux...")
    
    # 清理
    clean_build()
    
    # 构建 AppImage
    build_appimage()
    
    # 构建 .deb（如果在 Debian/Ubuntu 系统上）
    if Path("/usr/bin/dpkg-deb").exists():
        build_deb()
    
    # 构建 .rpm（如果在 RPM 系统上）
    if shutil.which("rpmbuild"):
        build_rpm()
    
    print("\nBuild complete!")
    print(f"Output: {DIST_DIR}")


if __name__ == "__main__":
    main()

