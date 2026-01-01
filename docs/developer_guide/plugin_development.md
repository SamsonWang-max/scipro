# 插件开发指南

本指南介绍如何为 SciVis Pro 开发插件。

## 插件系统概述

SciVis Pro 的插件系统允许您：
- 扩展数据加载功能
- 添加自定义渲染器
- 创建新的导出格式
- 添加交互工具
- 提供图像滤镜

## 插件类型

### DataLoaderPlugin

自定义数据格式加载器。

```python
from src.plugins import DataLoaderPlugin, LoadResult

class MyDataLoader(DataLoaderPlugin):
    def load(self, file_path):
        # 加载数据
        data = load_my_format(file_path)
        return LoadResult(data=data, success=True)
    
    def supported_extensions(self):
        return [".myformat"]
```

### RendererPlugin

自定义渲染器。

```python
from src.plugins import RendererPlugin

class MyRenderer(RendererPlugin):
    def render(self, data, **kwargs):
        # 渲染逻辑
        return rendered_image
```

### ExporterPlugin

自定义导出格式。

```python
from src.plugins import ExporterPlugin

class MyExporter(ExporterPlugin):
    def export(self, canvas, output_path, **options):
        # 导出逻辑
        save_my_format(canvas, output_path)
```

## 创建插件

### 步骤 1: 创建插件类

```python
from src.plugins import PluginBase, PluginMetadata

class MyPlugin(PluginBase):
    metadata = PluginMetadata(
        name="My Plugin",
        version="1.0.0",
        description="My custom plugin",
        author="Your Name"
    )
    
    def activate(self):
        # 插件激活时的操作
        pass
    
    def deactivate(self):
        # 插件停用时的操作
        pass
```

### 步骤 2: 实现功能

根据插件类型实现相应的方法。

### 步骤 3: 注册插件

在插件目录中创建 `__init__.py`：

```python
from .my_plugin import MyPlugin

__all__ = ["MyPlugin"]
```

### 步骤 4: 安装插件

将插件目录复制到插件目录：
- Windows: `%APPDATA%/SciVis Pro/plugins/`
- macOS: `~/Library/Application Support/SciVis Pro/plugins/`
- Linux: `~/.scivis/plugins/`

## 插件 API

### 访问应用组件

```python
# 通过 context 访问
data_manager = self.context.get_data_manager()
style_manager = self.context.get_style_manager()
```

### 注册扩展点

```python
# 注册数据加载器
self.register_loader(".myformat", my_loader_function)

# 注册渲染器
self.register_renderer("my_type", MyRenderer)

# 注册工具
self.register_tool("my_tool", MyTool)
```

## 插件配置

### 配置文件

插件可以有自己的配置文件：

```python
def configure(self, config):
    # 读取配置
    self.my_setting = config.get("my_setting", default_value)
```

### 配置 UI

提供配置界面：

```python
def get_config_widget(self):
    # 返回配置 Widget
    return MyConfigWidget()
```

## 最佳实践

1. **错误处理**：完善的异常处理
2. **日志记录**：使用日志系统
3. **文档**：提供清晰的文档
4. **测试**：编写单元测试
5. **版本管理**：遵循语义化版本

## 示例插件

参考 `src/plugins/examples/` 中的示例插件。

## 相关文档

- [插件开发文档](../../src/plugins/plugin_dev_guide.md)
- [API 参考](../api_reference/)

