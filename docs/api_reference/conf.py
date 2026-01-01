# Sphinx 配置文件
# Configuration file for the Sphinx documentation builder.

import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root / "src"))

# 项目信息
project = 'SciVis Pro'
copyright = '2024, SciVis Pro Team'
author = 'SciVis Pro Team'
release = '1.0.0'

# 扩展
extensions = [
    'sphinx.ext.autodoc',
    'sphinx.ext.viewcode',
    'sphinx.ext.napoleon',
    'sphinx.ext.intersphinx',
    'sphinx.ext.todo',
]

# 模板路径
templates_path = ['_templates']

# 排除模式
exclude_patterns = ['_build', 'Thumbs.db', '.DS_Store']

# HTML 主题
html_theme = 'sphinx_rtd_theme'

# HTML 选项
html_static_path = ['_static']
html_logo = '_static/logo.png'
html_favicon = '_static/favicon.ico'

# autodoc 选项
autodoc_default_options = {
    'members': True,
    'undoc-members': True,
    'show-inheritance': True,
}

# Napoleon 选项（Google/NumPy 风格文档字符串）
napoleon_google_docstring = True
napoleon_numpy_docstring = True

