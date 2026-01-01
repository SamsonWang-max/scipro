# 教程 5: 批量处理流水线

本教程介绍如何使用批处理流水线功能自动化处理大量数据。

## 目标

创建流水线，批量处理图像并生成对比结果。

## 步骤

### 步骤 1: 创建流水线

1. **Tools → Pipeline Editor**
2. 点击 **New Pipeline**
3. 输入名称：`Image Processing Pipeline`

### 步骤 2: 添加节点

#### 输入节点

1. 从节点库拖拽 **File Input** 节点
2. 配置：
   - 文件路径：选择图像文件夹
   - 文件模式：`*.png`
   - 递归扫描：启用

#### 处理节点

1. 添加 **Image Process** 节点
2. 配置：
   - 操作：`resize`
   - 宽度：1024
   - 高度：1024

3. 连接：File Input → Image Process

#### 布局节点

1. 添加 **Layout** 节点
2. 配置：
   - 布局类型：`grid`
   - 行数：3
   - 列数：3

4. 连接：Image Process → Layout

#### 导出节点

1. 添加 **Export** 节点
2. 配置：
   - 输出路径：`output/`
   - 格式：`png`
   - 命名模式：`result_{index:03d}`

5. 连接：Layout → Export

### 步骤 3: 配置参数

#### 参数化配置

1. 点击 **Parameters**
2. 定义参数：
   - `output_width`: 默认值 1024
   - `output_height`: 默认值 1024
   - `output_format`: 默认值 "png"

3. 在节点配置中使用参数：
   - `{output_width}`
   - `{output_height}`

### 步骤 4: 验证流水线

1. 点击 **Validate**
2. 检查：
   - 节点连接是否正确
   - 配置是否完整
   - 是否有循环依赖

### 步骤 5: 执行流水线

1. 点击 **Execute**
2. 查看执行进度
3. 查看执行日志

### 步骤 6: 保存流水线

1. **File → Save Pipeline**
2. 保存为 `.svpipeline` 文件
3. 以后可以重复使用

## 高级功能

### 条件分支

添加条件节点：
1. 添加 **Filter** 节点
2. 设置条件（如文件大小 > 1MB）
3. 分支处理

### 并行处理

1. 流水线自动识别独立分支
2. 并行执行提高效率

### 错误处理

1. 配置错误处理策略
2. 继续执行或停止
3. 记录错误日志

### 进度追踪

1. 查看每个节点的进度
2. 查看总体进度
3. 估算剩余时间

## 使用脚本

### 创建流水线脚本

```python
from src.features.pipeline import Pipeline, PipelineNode, PipelineEdge, NodeType

# 创建流水线
pipeline = Pipeline(name="My Pipeline")

# 添加节点
input_node = PipelineNode(
    name="Input",
    node_type=NodeType.FILE_INPUT,
    config={"folder_path": "input/", "pattern": "*.png"}
)
input_id = pipeline.add_node(input_node)

process_node = PipelineNode(
    name="Resize",
    node_type=NodeType.IMAGE_PROCESS,
    config={"operation": "resize", "width": 1024, "height": 1024}
)
process_id = pipeline.add_node(process_node)

export_node = PipelineNode(
    name="Export",
    node_type=NodeType.EXPORT,
    config={"output_path": "output/", "format": "png"}
)
export_id = pipeline.add_node(export_node)

# 创建连接
pipeline.add_edge(PipelineEdge(source_id=input_id, target_id=process_id))
pipeline.add_edge(PipelineEdge(source_id=process_id, target_id=export_id))

# 执行
from src.features.pipeline import PipelineExecutor
executor = PipelineExecutor(pipeline)
executor.execute()
```

## 预设流水线

### 使用预设

1. **File → Load Pipeline Template**
2. 选择预设：
   - **Image Comparison Grid**
   - **Batch Export**
   - **Metrics Curves**

3. 根据需要修改配置

### 创建自定义预设

1. 完成流水线设计
2. **File → Save as Template**
3. 输入模板名称和描述

## 最佳实践

1. **模块化设计**：将复杂流程分解为简单节点
2. **参数化**：使用参数便于调整
3. **测试小样本**：先用少量数据测试
4. **保存模板**：保存常用流水线
5. **文档说明**：为流水线添加说明

## 结果

您应该能够：
- 批量处理大量图像
- 自动生成对比结果
- 高效完成重复任务

## 相关文档

- [流水线系统文档](../../src/features/pipeline/README.md)
- [脚本编程指南](../user_guide/scripting.md)

