# 系统架构

本文档介绍 SciVis Pro 的系统架构设计。

## 架构概述

SciVis Pro 采用 **MVC（Model-View-Controller）** 架构模式，严格分离界面、业务逻辑和数据层。

```
┌─────────────────────────────────────────┐
│           UI Layer (View)               │
│  MainWindow, Canvas, Panels, Dialogs    │
└──────────────┬──────────────────────────┘
               │
┌──────────────┴──────────────────────────┐
│      Services Layer (Controller)         │
│  Project, Config, Scripting, Undo/Redo   │
└──────────────┬──────────────────────────┘
               │
┌──────────────┴──────────────────────────┐
│        Core Layer (Model)                │
│  Data, Image, Render, Layout, Stats      │
└─────────────────────────────────────────┘
```

## 核心层（Core Layer）

### 数据管理引擎（Data Engine）

**职责**：
- 数据加载和验证
- 数据存储和管理
- 数据转换和格式化

**主要组件**：
- `DataManager`: 数据管理器（单例）
- `Loaders`: 各种格式的加载器
- `Models`: 数据模型定义
- `Converters`: 数据转换器

### 图像处理引擎（Image Engine）

**职责**：
- 基础图像操作
- 图像增强
- 图像分析

**主要组件**：
- `basic_ops`: 基础操作（裁剪、缩放、旋转等）
- `enhancement`: 图像增强
- `analysis`: 图像分析
- `batch_processor`: 批处理

### 渲染引擎（Render Engine）

**职责**：
- 图像渲染
- 图表渲染
- 标注渲染

**主要组件**：
- `ImageRenderer`: 图像渲染器
- `ChartRenderer`: 图表渲染器
- `AnnotationRenderer`: 标注渲染器
- `CompositeRenderer`: 组合渲染器

### 布局引擎（Layout Engine）

**职责**：
- 布局计算
- 约束求解
- 元素管理

**主要组件**：
- `LayoutManager`: 布局管理器
- `Containers`: 布局容器
- `Elements`: 布局元素
- `Constraints`: 约束系统

### 统计引擎（Stats Engine）

**职责**：
- 统计计算
- 假设检验
- 性能评估

**主要组件**：
- `descriptive`: 描述统计
- `hypothesis`: 假设检验
- `metrics`: 评估指标
- `curves`: 曲线计算

## 服务层（Services Layer）

### 项目管理（Project）

**职责**：
- 项目生命周期管理
- 项目文件格式
- 自动保存

### 配置管理（Config）

**职责**：
- 应用配置
- 用户配置
- 项目配置

### 脚本接口（Scripting）

**职责**：
- 脚本执行环境
- API 暴露
- 宏录制

### 撤销/重做（Undo/Redo）

**职责**：
- 命令历史管理
- 撤销/重做操作

## UI 层（UI Layer）

### 主窗口（Main Window）

**组件**：
- 菜单栏
- 工具栏
- 状态栏
- 停靠面板
- 画布区域

### 画布编辑器（Canvas Editor）

**组件**：
- CanvasView: 画布视图
- CanvasScene: 画布场景
- GraphicsItems: 图形元素
- Tools: 交互工具

### 对话框（Dialogs）

**组件**：
- 导入向导
- 图表编辑器
- 导出对话框
- 设置对话框

## 功能模块（Features）

### 架构可视化（Architecture Visualization）

- 网络解析
- 架构渲染
- 交互编辑

### 图像对比（Image Comparison）

- 对比布局
- 差异可视化
- 缩放框系统

### 表格生成（Table Generator）

- 表格模型
- 数据绑定
- LaTeX 导出

### 批处理流水线（Pipeline）

- 流水线模型
- 节点系统
- 执行引擎

### 智能辅助（Smart Assist）

- 自动布局建议
- 配色优化
- 质量检查

## 插件系统

### 插件架构

```
PluginBase
  ├── DataLoaderPlugin
  ├── RendererPlugin
  ├── ExporterPlugin
  ├── ToolPlugin
  └── FilterPlugin
```

### 插件管理

- `PluginManager`: 插件管理器
- `PluginRegistry`: 插件注册表
- `PluginAPI`: 插件 API

## 数据流

### 数据导入流程

```
文件 → Loader → DataManager → UI 显示
```

### 渲染流程

```
数据 → Renderer → QPixmap → Canvas 显示
```

### 导出流程

```
Canvas → Renderer → 格式转换 → 文件
```

## 设计模式

### 单例模式

- `DataManager`
- `StyleManager`
- `ConfigManager`
- `PluginManager`
- `UndoManager`

### 命令模式

- 撤销/重做系统
- 操作历史

### 观察者模式

- 属性绑定
- 事件通知

### 工厂模式

- 节点创建
- 渲染器创建

## 扩展点

### 插件扩展

- 自定义数据加载器
- 自定义渲染器
- 自定义导出格式
- 自定义工具

### API 扩展

- 脚本 API
- 插件 API

## 性能优化

### 内存管理

- LRU 缓存
- 数据懒加载
- 大文件流式处理

### 渲染优化

- 虚拟化
- 裁剪优化
- 异步渲染

### 计算优化

- 批量处理
- 并行计算
- GPU 加速（可选）

## 相关文档

- [插件开发指南](plugin_development.md)
- [代码规范](code_style.md)

