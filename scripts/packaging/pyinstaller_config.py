"""
PyInstaller 打包配置
PyInstaller Packaging Configuration
"""

import os
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent.parent
SRC_DIR = PROJECT_ROOT / "src"
RESOURCES_DIR = SRC_DIR / "resources"

# 隐藏导入
HIDDEN_IMPORTS = [
    'PyQt6.QtCore',
    'PyQt6.QtGui',
    'PyQt6.QtWidgets',
    'numpy',
    'pandas',
    'matplotlib',
    'cv2',
    'PIL',
    'h5py',
    'scipy',
    'skimage',
    'loguru',
    'yaml',
    'json',
    'logging',
    'threading',
    'multiprocessing',
    # 可选依赖
    'cupy',  # GPU 加速
    'sklearn',
    'statsmodels',
]

# 数据文件（需要包含的资源）
DATAS = [
    # 资源文件
    (str(RESOURCES_DIR / "icons"), "resources/icons"),
    (str(RESOURCES_DIR / "styles"), "resources/styles"),
    (str(RESOURCES_DIR / "templates"), "resources/templates"),
    # 配置文件
    (str(PROJECT_ROOT / "config"), "config"),
]

# 二进制文件
BINARIES = []

# 排除的模块（减小体积）
EXCLUDES = [
    'tkinter',
    'test',
    'unittest',
    'pydoc',
    'doctest',
    'argparse',
    'email',
    'html',
    'http',
    'urllib',
    'xml',
    'pydoc_data',
    'distutils',
]

# 图标文件
ICON_FILE = str(RESOURCES_DIR / "icons" / "app.ico") if os.path.exists(RESOURCES_DIR / "icons" / "app.ico") else None

# 应用名称
APP_NAME = "SciVis Pro"

# 应用版本
APP_VERSION = "1.0.0"

# 单文件模式配置
ONE_FILE_CONFIG = {
    'onefile': True,
    'console': False,  # Windows/macOS GUI 应用不显示控制台
    'windowed': True,  # macOS
}

# 目录模式配置
DIR_CONFIG = {
    'onefile': False,
    'console': False,
    'windowed': True,
}

# 附加参数
ADDITIONAL_ARGS = [
    '--clean',
    '--noconfirm',
    '--noupx',  # 如果不使用 UPX 压缩
]


def get_hidden_imports():
    """获取隐藏导入列表"""
    return HIDDEN_IMPORTS


def get_datas():
    """获取数据文件列表"""
    # 过滤不存在的路径
    existing_datas = []
    for src, dst in DATAS:
        src_path = Path(src)
        if src_path.exists():
            existing_datas.append((src, dst))
        else:
            print(f"Warning: Data path not found: {src}")
    return existing_datas


def get_binaries():
    """获取二进制文件列表"""
    return BINARIES


def get_excludes():
    """获取排除模块列表"""
    return EXCLUDES


def get_icon():
    """获取图标文件路径"""
    return ICON_FILE


def get_pyinstaller_args(mode='onefile'):
    """获取 PyInstaller 命令行参数"""
    args = ADDITIONAL_ARGS.copy()
    
    # 添加隐藏导入
    for imp in get_hidden_imports():
        args.extend(['--hidden-import', imp])
    
    # 添加数据文件
    for src, dst in get_datas():
        args.extend(['--add-data', f'{src}{os.pathsep}{dst}'])
    
    # 添加二进制文件
    for binary in get_binaries():
        args.extend(['--add-binary', binary])
    
    # 排除模块
    for excl in get_excludes():
        args.extend(['--exclude-module', excl])
    
    # 图标
    icon = get_icon()
    if icon:
        args.extend(['--icon', icon])
    
    # 模式
    if mode == 'onefile':
        args.append('--onefile')
        if not ONE_FILE_CONFIG['console']:
            args.append('--noconsole' if os.name == 'nt' else '--windowed')
    else:
        if not DIR_CONFIG['console']:
            args.append('--noconsole' if os.name == 'nt' else '--windowed')
    
    return args


if __name__ == '__main__':
    # 测试配置
    print("Hidden Imports:")
    for imp in get_hidden_imports():
        print(f"  - {imp}")
    
    print("\nData Files:")
    for src, dst in get_datas():
        print(f"  {src} -> {dst}")
    
    print("\nExcluded Modules:")
    for excl in get_excludes():
        print(f"  - {excl}")

