# 插件开发指南

本指南将帮助您开发 SciVis Pro 插件。

## 插件系统概述

SciVis Pro 使用灵活的插件系统，允许开发者扩展应用程序功能。

### 插件类型

- **可视化插件** - 添加新的图表类型
- **分析插件** - 添加数据分析功能
- **IO 插件** - 支持新的文件格式
- **工具插件** - 添加辅助工具
- **主题插件** - 自定义界面外观

## 创建插件

### 1. 插件目录结构

```
my_plugin/
├── __init__.py
├── plugin.py           # 插件主类
├── ui/                 # UI 组件（可选）
├── resources/          # 资源文件（可选）
└── manifest.yaml       # 插件清单
```

### 2. 插件主类

```python
from src.plugins.plugin_base import PluginBase, PluginMetadata, PluginCategory

class MyPlugin(PluginBase):
    """我的自定义插件"""
    
    @property
    def metadata(self) -> PluginMetadata:
        return PluginMetadata(
            name="My Plugin",
            version="1.0.0",
            author="Your Name",
            description="插件描述",
            category=PluginCategory.TOOLS,
        )
    
    def on_load(self) -> None:
        """插件加载时调用"""
        pass
    
    def on_activate(self) -> None:
        """插件激活时调用"""
        # 注册菜单项
        self.register_menu_action(
            "工具",
            "我的功能",
            self.my_action,
            shortcut="Ctrl+Shift+M"
        )
    
    def on_deactivate(self) -> None:
        """插件停用时调用"""
        pass
    
    def my_action(self):
        """自定义功能实现"""
        print("Hello from my plugin!")
```

### 3. 插件清单

```yaml
# manifest.yaml
name: My Plugin
version: 1.0.0
author: Your Name
description: 插件描述
category: tools
min_app_version: 1.0.0
dependencies: []
```

## 插件 API

### PluginContext

插件上下文提供与主应用交互的接口：

```python
# 注册服务
self.context.register_service("my_service", my_service_instance)

# 获取服务
data_engine = self.get_service("data_engine")

# 添加菜单项
self.register_menu_action("菜单路径", "动作名称", callback)

# 添加工具栏按钮
self.register_toolbar_action("按钮名称", callback, tooltip="提示")
```

### 访问核心服务

```python
def on_activate(self):
    # 获取数据引擎
    data_engine = self.get_service("data_engine")
    
    # 获取渲染引擎
    render_engine = self.get_service("render_engine")
    
    # 获取计算引擎
    compute_engine = self.get_service("compute_engine")
```

## 发布插件

1. 确保插件通过所有测试
2. 更新版本号和文档
3. 创建发布包
4. 提交到插件市场（即将推出）

## 最佳实践

1. **错误处理** - 捕获所有异常，避免影响主应用
2. **资源清理** - 在 `on_deactivate` 中清理所有资源
3. **配置持久化** - 使用配置管理器保存插件设置
4. **国际化** - 支持多语言
5. **文档** - 提供清晰的使用说明

