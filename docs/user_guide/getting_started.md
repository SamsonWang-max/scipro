# 快速开始

欢迎使用 SciVis Pro！本指南将帮助您快速上手。

## 安装

### 系统要求

- Python 3.10 或更高版本
- Windows 10/11, macOS 10.14+, 或 Linux
- 至少 4GB RAM（推荐 8GB+）
- 至少 2GB 可用磁盘空间

### 安装步骤

#### 1. 使用 pip 安装

```bash
pip install scivis-pro
```

#### 2. 使用 Poetry 安装（推荐）

```bash
poetry add scivis-pro
```

#### 3. 从源码安装

```bash
git clone https://github.com/scivispro/scivis-pro.git
cd scivis-pro
pip install -e .
```

### 验证安装

```bash
python -c "import scivispro; print(scivispro.__version__)"
```

## 启动应用

### 命令行启动

```bash
scivis-pro
```

或

```bash
python -m scivispro
```

### 首次启动

首次启动时，SciVis Pro 会：

1. 创建配置目录（`~/.scivis/`）
2. 初始化默认设置
3. 显示欢迎界面

## 界面概览

### 主窗口布局

```
┌─────────────────────────────────────────────────────────┐
│  菜单栏  File  Edit  View  Insert  Format  Tools  Help  │
├─────────────────────────────────────────────────────────┤
│  工具栏  [新建] [打开] [保存] [导出] ...                │
├──────┬──────────────────────────────────────┬──────────┤
│      │                                      │          │
│ 项目 │          画布区域                     │  属性    │
│ 面板 │                                      │  面板    │
│      │                                      │          │
│      │                                      │          │
├──────┼──────────────────────────────────────┼──────────┤
│      │          状态栏                        │          │
└──────┴──────────────────────────────────────┴──────────┘
```

### 主要组件

1. **菜单栏**：提供所有主要功能
2. **工具栏**：常用操作的快捷按钮
3. **项目面板**：管理项目文件和数据资源
4. **画布区域**：主要的编辑区域
5. **属性面板**：编辑选中元素的属性
6. **状态栏**：显示当前状态和提示信息

## 快速开始教程

### 步骤 1: 创建新项目

1. 点击 **File → New Project**
2. 选择项目模板（如 "Blank Project"）
3. 设置项目名称和保存位置
4. 点击 **Create**

### 步骤 2: 导入数据

1. 点击 **File → Import Data**
2. 选择数据文件（支持图像、表格、数据文件等）
3. 在导入向导中配置选项
4. 点击 **Import**

### 步骤 3: 创建可视化

#### 添加图像

1. 点击 **Insert → Image**
2. 选择已导入的图像数据
3. 图像将出现在画布上

#### 创建图表

1. 点击 **Insert → Chart**
2. 在图表编辑器中：
   - 选择数据源
   - 选择图表类型
   - 配置样式
3. 点击 **OK**

### 步骤 4: 调整布局

1. 选中画布上的元素
2. 在属性面板中调整位置和大小
3. 使用对齐工具对齐元素
4. 使用智能布局建议优化布局

### 步骤 5: 应用样式

1. 选择元素
2. 在属性面板中：
   - 设置字体和颜色
   - 调整线条样式
   - 应用预设样式
3. 使用样式面板快速应用主题

### 步骤 6: 导出

1. 点击 **File → Export**
2. 选择导出格式（PDF、PNG、SVG 等）
3. 配置导出选项：
   - 尺寸和 DPI
   - 质量设置
   - 期刊预设
4. 点击 **Export**

## 快捷键

常用快捷键：

- `Ctrl+N`: 新建项目
- `Ctrl+O`: 打开项目
- `Ctrl+S`: 保存项目
- `Ctrl+Z`: 撤销
- `Ctrl+Y`: 重做
- `Ctrl+C`: 复制
- `Ctrl+V`: 粘贴
- `Delete`: 删除选中元素
- `Ctrl+A`: 全选
- `Ctrl+E`: 导出
- `F1`: 帮助

完整快捷键列表：**Help → Keyboard Shortcuts**

## 下一步

- 阅读 [数据导入指南](data_import.md) 了解如何导入各种数据格式
- 查看 [可视化指南](visualization.md) 学习创建不同类型的可视化
- 浏览 [教程](../tutorials/) 获取详细的使用示例

## 获取帮助

- **帮助菜单**：Help → Documentation
- **在线文档**：https://docs.scivispro.com
- **社区论坛**：https://forum.scivispro.com
- **GitHub Issues**：https://github.com/scivispro/scivis-pro/issues

