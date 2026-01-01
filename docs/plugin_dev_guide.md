# SciVis Pro 插件开发指南

本文档介绍如何为 SciVis Pro 开发插件。

## 目录

1. [概述](#概述)
2. [快速开始](#快速开始)
3. [插件类型](#插件类型)
4. [API 参考](#api-参考)
5. [最佳实践](#最佳实践)
6. [示例代码](#示例代码)

## 概述

SciVis Pro 提供了强大的插件系统，允许开发者扩展应用的功能。插件系统支持：

- **多种插件类型**：数据加载器、渲染器、导出器、工具、滤镜、主题、模板
- **生命周期管理**：激活、停用、配置、热重载
- **依赖管理**：插件间依赖检查和版本兼容性
- **沙箱隔离**：插件错误不影响主程序稳定性
- **钩子系统**：扩展点和事件钩子

## 快速开始

### 1. 创建插件目录结构

插件应该放在以下目录之一：

- 内置插件：`src/plugins/builtin/`
- 用户插件：`~/.scivis/plugins/`

插件目录结构：

```
my_plugin/
├── plugin.py          # 插件主文件（必需）
├── __init__.py        # Python 包标识（可选）
└── resources/         # 资源文件（可选）
    ├── icons/
    └── templates/
```

### 2. 创建基础插件

在 `plugin.py` 中创建插件类：

```python
from src.plugins.base_plugin import BasePlugin, PluginMetadata

class MyPlugin(BasePlugin):
    @property
    def metadata(self) -> PluginMetadata:
        return PluginMetadata(
            name="my_plugin",
            version="1.0.0",
            author="Your Name",
            description="我的第一个插件",
            dependencies=[],
            min_app_version="1.0.0",
        )
    
    def on_activate(self):
        """插件激活时调用"""
        self.log_info("插件已激活")
    
    def on_deactivate(self):
        """插件停用时调用"""
        self.log_info("插件已停用")
```

### 3. 测试插件

1. 将插件目录放到 `~/.scivis/plugins/`
2. 在 SciVis Pro 中打开"插件管理"
3. 点击"刷新"按钮
4. 找到你的插件并启用

## 插件类型

### 数据加载器插件 (DataLoaderPlugin)

用于添加自定义数据格式支持：

```python
from src.plugins.plugin_types.data_loader_plugin import DataLoaderPlugin
from pathlib import Path

class MyDataLoader(DataLoaderPlugin):
    def get_supported_formats(self) -> List[str]:
        return ['.xyz']
    
    def can_load(self, file_path: Path) -> bool:
        return file_path.suffix == '.xyz'
    
    def load(self, file_path: Path, **kwargs):
        # 加载数据
        with open(file_path) as f:
            data = f.read()
        return data
```

### 渲染器插件 (RendererPlugin)

用于添加自定义渲染器：

```python
from src.plugins.plugin_types.renderer_plugin import RendererPlugin

class MyRenderer(RendererPlugin):
    def get_supported_types(self) -> List[str]:
        return ['custom_chart']
    
    def render(self, data, config):
        # 渲染数据
        return rendered_result
```

### 导出器插件 (ExporterPlugin)

用于添加自定义导出格式：

```python
from src.plugins.plugin_types.exporter_plugin import ExporterPlugin

class MyExporter(ExporterPlugin):
    def get_format_name(self) -> str:
        return "我的格式"
    
    def get_file_extension(self) -> str:
        return ".myfmt"
    
    def export(self, data, file_path, config):
        # 导出数据
        with open(file_path, 'w') as f:
            f.write(data)
        return True
```

### 工具插件 (ToolPlugin)

用于添加自定义工具：

```python
from src.plugins.plugin_types.tool_plugin import ToolPlugin

class MyTool(ToolPlugin):
    def get_tool_name(self) -> str:
        return "我的工具"
    
    def execute(self, *args, **kwargs):
        # 执行工具逻辑
        pass
```

### 滤镜插件 (FilterPlugin)

用于添加图像处理滤镜：

```python
from src.plugins.plugin_types.filter_plugin import FilterPlugin
import numpy as np

class MyFilter(FilterPlugin):
    def get_filter_name(self) -> str:
        return "我的滤镜"
    
    def apply(self, image: np.ndarray, params):
        # 应用滤镜
        return filtered_image
    
    def get_parameters(self):
        return {
            "threshold": {
                "type": "float",
                "default": 0.5,
                "min": 0.0,
                "max": 1.0,
            }
        }
```

### 主题插件 (ThemePlugin)

用于添加自定义主题：

```python
from src.plugins.plugin_types.theme_plugin import ThemePlugin

class MyTheme(ThemePlugin):
    def get_theme_name(self) -> str:
        return "我的主题"
    
    def get_theme_config(self):
        return {
            "colors": {...},
            "fonts": {...},
        }
```

### 模板插件 (TemplatePlugin)

用于添加自定义模板：

```python
from src.plugins.plugin_types.template_plugin import TemplatePlugin

class MyTemplates(TemplatePlugin):
    def get_templates(self):
        return [
            {
                "name": "模板1",
                "description": "描述",
                "config": {...},
            }
        ]
```

## API 参考

### 插件上下文 API

通过 `self.context` 访问：

#### AppAPI

```python
app_api = self.get_api("app")
app_api.show_message("Hello")
version = app_api.get_version()
```

#### DataAPI

```python
data_api = self.get_api("data")
data = data_api.load_data(Path("file.txt"))
data_id = data_api.register_data(data, "my_data")
```

#### UIAPI

```python
ui_api = self.get_api("ui")
action = ui_api.add_menu_action(
    "工具/我的工具",
    "执行",
    self.on_action_clicked
)
```

#### RenderAPI

```python
render_api = self.get_api("render")
image = render_api.render_image(data, config)
```

#### ConfigAPI

```python
config_api = self.get_api("config")
value = config_api.get_config("plugin.my_plugin.setting")
config_api.set_config("plugin.my_plugin.setting", "value")
```

### 钩子系统

注册钩子：

```python
def on_hook_called(data):
    # 处理数据
    return modified_data

self.register_hook("before_render", on_hook_called)
```

调用钩子：

```python
results = self.call_hook("my_hook", arg1, arg2, key=value)
```

### 日志记录

```python
self.log_info("信息消息")
self.log_warning("警告消息")
self.log_error("错误消息")
```

## 最佳实践

### 1. 错误处理

始终使用 try-except 处理可能失败的操作：

```python
def load(self, file_path):
    try:
        # 加载逻辑
        return data
    except Exception as e:
        self.log_error(f"加载失败: {e}")
        return None
```

### 2. 配置管理

使用配置 API 存储和读取插件设置：

```python
def on_activate(self):
    config_api = self.get_api("config")
    default_value = config_api.get_config(
        "plugin.my_plugin.setting",
        default="default_value"
    )
```

### 3. 资源管理

清理资源：

```python
def on_deactivate(self):
    # 清理资源
    self._my_resource = None
```

### 4. 依赖检查

在元数据中声明依赖：

```python
def metadata(self):
    return PluginMetadata(
        name="my_plugin",
        dependencies=["required_plugin", "another_plugin"],
        ...
    )
```

### 5. 版本兼容性

指定最小应用版本：

```python
def metadata(self):
    return PluginMetadata(
        name="my_plugin",
        min_app_version="1.2.0",  # 需要应用版本 >= 1.2.0
        ...
    )
```

## 示例代码

完整示例请参考 `src/plugins/examples/` 目录：

- `simple_data_loader.py` - 数据加载器示例
- `simple_filter.py` - 滤镜示例
- `custom_exporter.py` - 导出器示例

## 常见问题

### Q: 如何调试插件？

A: 使用日志记录：

```python
self.log_info(f"调试信息: {variable}")
```

日志会出现在应用日志中。

### Q: 插件可以访问哪些模块？

A: 插件可以访问所有已安装的 Python 包，但建议只使用 SciVis Pro 提供的 API。

### Q: 如何处理插件之间的通信？

A: 使用钩子系统或通过注册表查询其他插件：

```python
registry = self.context.get_api("registry")
other_plugin = registry.get_plugin("other_plugin")
```

### Q: 插件可以修改主程序 UI 吗？

A: 可以，但建议通过 UI API 添加新的 UI 元素，而不是修改现有元素。

## 更多信息

- API 文档：`docs/api/`
- 示例插件：`src/plugins/examples/`
- 问题反馈：请提交 Issue

