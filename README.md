# 🔬 SciVis Pro

<p align="center">
  <img src="src/resources/icons/logo.png" alt="SciVis Pro Logo" width="200">
</p>

<p align="center">
  <strong>专业科研绘图软件 | Professional Scientific Visualization Software</strong>
</p>

<p align="center">
  <a href="#功能特性">功能特性</a> •
  <a href="#快速开始">快速开始</a> •
  <a href="#项目结构">项目结构</a> •
  <a href="#开发指南">开发指南</a> •
  <a href="#插件开发">插件开发</a> •
  <a href="#许可证">许可证</a>
</p>

---

## ✨ 功能特性

SciVis Pro 是一款专为科研人员设计的专业绘图软件，提供强大的数据可视化和图像处理能力。

### 核心功能

- 📊 **多维数据可视化** - 支持 2D/3D 图表、热图、等高线图、向量场等
- 🖼️ **高级图像处理** - 基于 OpenCV 和 scikit-image 的专业图像处理工具
- 📈 **统计分析图表** - 箱线图、小提琴图、散点矩阵、相关性分析
- 🎨 **出版级别输出** - 支持 PDF、SVG、EPS 等矢量格式导出
- 🔌 **插件化扩展** - 灵活的插件系统，支持自定义功能扩展
- 💾 **多格式数据支持** - CSV、Excel、HDF5、MATLAB、NetCDF 等

### 技术特点

- 🖥️ **跨平台** - Windows、macOS、Linux 全平台支持
- ⚡ **高性能** - NumPy/SciPy 加速的数值计算
- 🎯 **MVC 架构** - 清晰的代码组织，易于维护和扩展
- 🌍 **国际化** - 支持中英文界面切换

---

## 🚀 快速开始

### 系统要求

- Python 3.10 或更高版本
- 4GB 以上内存
- 支持 OpenGL 的显卡

### 安装方式

#### 使用 Poetry（推荐）

```bash
# 克隆项目
git clone https://github.com/scivis-pro/scivis-pro.git
cd scivis-pro

# 安装依赖
poetry install

# 运行应用
poetry run scivis-pro
```

#### 使用 pip

```bash
# 克隆项目
git clone https://github.com/scivis-pro/scivis-pro.git
cd scivis-pro

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 运行应用
python main.py
```

---

## 📁 项目结构

```
scivis-pro/
├── main.py                 # 应用入口
├── pyproject.toml          # Poetry 项目配置
├── requirements.txt        # pip 依赖文件
├── README.md               # 项目说明
│
├── src/                    # 源代码主目录
│   ├── core/               # 核心引擎
│   │   ├── data_engine.py      # 数据处理引擎
│   │   ├── render_engine.py    # 渲染引擎
│   │   └── compute_engine.py   # 计算引擎
│   │
│   ├── ui/                 # 用户界面
│   │   ├── main_window.py      # 主窗口
│   │   ├── components/         # UI 组件
│   │   └── dialogs/            # 对话框
│   │
│   ├── models/             # 数据模型
│   │   ├── project.py          # 项目模型
│   │   ├── dataset.py          # 数据集模型
│   │   └── chart.py            # 图表模型
│   │
│   ├── services/           # 业务服务
│   │   ├── file_service.py     # 文件服务
│   │   ├── export_service.py   # 导出服务
│   │   └── analysis_service.py # 分析服务
│   │
│   ├── plugins/            # 插件系统
│   │   ├── plugin_manager.py   # 插件管理器
│   │   ├── plugin_base.py      # 插件基类
│   │   └── builtin/            # 内置插件
│   │
│   ├── utils/              # 工具函数
│   │   ├── logger.py           # 日志配置
│   │   ├── config.py           # 配置管理
│   │   └── helpers.py          # 辅助函数
│   │
│   └── resources/          # 资源文件
│       ├── icons/              # 图标
│       ├── styles/             # 样式表
│       └── templates/          # 模板
│
├── tests/                  # 单元测试
│   ├── test_core/
│   ├── test_models/
│   └── test_services/
│
├── docs/                   # 文档
│   ├── user_guide/
│   ├── api_reference/
│   └── plugin_development/
│
├── config/                 # 配置文件
│   ├── default_config.yaml
│   └── logging_config.yaml
│
└── scripts/                # 构建脚本
    ├── build.py
    └── deploy.py
```

---

## 🛠️ 开发指南

### 开发环境设置

```bash
# 安装开发依赖
poetry install --with dev

# 设置 pre-commit hooks
pre-commit install

# 运行测试
pytest

# 代码格式化
black src tests
isort src tests

# 类型检查
mypy src
```

### 架构说明

SciVis Pro 采用 **MVC（Model-View-Controller）** 架构模式：

| 层级 | 目录 | 职责 |
|------|------|------|
| **Model** | `src/models/` | 数据模型定义、数据验证 |
| **View** | `src/ui/` | 用户界面渲染、用户交互 |
| **Controller** | `src/services/` | 业务逻辑、协调 Model 和 View |
| **Core** | `src/core/` | 核心计算引擎、底层功能 |

---

## 🔌 插件开发

SciVis Pro 提供灵活的插件系统，支持自定义功能扩展。

### 创建插件

```python
from src.plugins.plugin_base import PluginBase, PluginMetadata

class MyCustomPlugin(PluginBase):
    """自定义插件示例"""
    
    @property
    def metadata(self) -> PluginMetadata:
        return PluginMetadata(
            name="My Custom Plugin",
            version="1.0.0",
            author="Your Name",
            description="插件描述"
        )
    
    def activate(self) -> None:
        """插件激活时调用"""
        self.register_menu_action("工具", "我的功能", self.my_action)
    
    def deactivate(self) -> None:
        """插件停用时调用"""
        pass
    
    def my_action(self):
        """自定义功能实现"""
        pass
```

### 插件目录结构

```
my_plugin/
├── __init__.py
├── plugin.py           # 插件主类
├── ui/                 # 插件 UI 组件
├── resources/          # 插件资源
└── manifest.yaml       # 插件清单
```

---

## 📋 开发路线图

- [x] 基础框架搭建
- [x] 核心渲染引擎
- [ ] 2D 图表模块
- [ ] 3D 可视化模块
- [ ] 图像处理工具
- [ ] 插件市场
- [ ] 云同步功能

---

## 🤝 贡献指南

我们欢迎任何形式的贡献！请查阅 [CONTRIBUTING.md](docs/CONTRIBUTING.md) 了解详情。

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 发起 Pull Request

---

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件。

---

## 📬 联系方式

- 📧 Email: team@scivis.pro
- 🐛 Issues: [GitHub Issues](https://github.com/scivis-pro/scivis-pro/issues)
- 💬 Discussions: [GitHub Discussions](https://github.com/scivis-pro/scivis-pro/discussions)

---

<p align="center">
  Made with ❤️ by SciVis Team
</p>

