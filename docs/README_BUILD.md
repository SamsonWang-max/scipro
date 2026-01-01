# 文档构建说明

## 构建 API 文档

### 前置要求

安装 Sphinx 和相关扩展：

```bash
pip install sphinx sphinx-rtd-theme sphinx-autodoc-typehints
```

### 构建 HTML 文档

```bash
cd docs/api_reference
sphinx-build -b html . _build/html
```

或使用 Makefile：

```bash
cd docs
make html
```

生成的 HTML 文档在 `docs/api_reference/_build/html/` 目录。

### 构建 PDF 文档

```bash
cd docs/api_reference
sphinx-build -b latex . _build/latex
cd _build/latex
make
```

或使用 Makefile：

```bash
cd docs
make latexpdf
```

### 清理构建文件

```bash
cd docs
make clean
```

## 自动生成 API 文档

API 文档使用 Sphinx autodoc 自动从源代码生成。

### 更新文档

1. 确保源代码有完整的文档字符串
2. 运行构建命令
3. 文档自动更新

### 添加新模块

在 `api_reference/index.rst` 中添加：

```rst
.. automodule:: src.your_module
   :members:
   :undoc-members:
   :show-inheritance:
```

## 文档结构

```
docs/
├── README.md                    # 文档首页
├── user_guide/                  # 用户指南
├── api_reference/               # API 参考（Sphinx）
│   ├── conf.py                  # Sphinx 配置
│   ├── index.rst                # 主索引
│   └── _build/                  # 构建输出
├── developer_guide/             # 开发者文档
├── tutorials/                   # 教程
└── faq.md                       # 常见问题
```

## 在线文档

文档可以部署到：
- Read the Docs
- GitHub Pages
- 自定义服务器

### Read the Docs

1. 连接 GitHub 仓库
2. 配置构建命令：`cd docs/api_reference && sphinx-build -b html . _build/html`
3. 自动构建和部署

## 维护

- 保持文档与代码同步
- 定期更新示例
- 检查链接有效性
- 更新版本号

