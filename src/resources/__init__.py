"""
资源文件模块
Resources module

包含图标、样式表、模板等资源
"""

from pathlib import Path

# 资源目录路径
RESOURCES_DIR = Path(__file__).parent

ICONS_DIR = RESOURCES_DIR / "icons"
STYLES_DIR = RESOURCES_DIR / "styles"
TEMPLATES_DIR = RESOURCES_DIR / "templates"

