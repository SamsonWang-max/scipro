# 教程 3: 训练曲线可视化

本教程介绍如何创建训练曲线图表，包括损失曲线和准确率曲线。

## 目标

创建包含多个实验的训练曲线对比图，带有置信区间。

## 步骤

### 步骤 1: 准备数据

准备实验数据（CSV 格式）：

```csv
epoch,exp1_loss,exp1_acc,exp2_loss,exp2_acc,exp3_loss,exp3_acc
0,0.5,0.6,0.52,0.58,0.48,0.62
1,0.4,0.7,0.42,0.68,0.38,0.72
...
```

或使用 TensorBoard 日志。

### 步骤 2: 导入数据

#### 方法 1: CSV 导入

1. **File → Import Data**
2. 选择 CSV 文件
3. 确认列类型（数值类型）
4. 导入

#### 方法 2: TensorBoard 导入

1. **File → Import Data → TensorBoard**
2. 选择日志目录
3. 选择要导入的指标（loss, accuracy）
4. 配置实验命名
5. 导入

### 步骤 3: 创建图表

1. **Insert → Chart**
2. 在图表编辑器中配置：

**数据配置**：
- 数据源：导入的实验数据
- X 轴：`epoch`
- 系列 1：
  - Y 轴：`exp1_loss`
  - 名称：`Experiment 1 (Loss)`
- 系列 2：
  - Y 轴：`exp1_acc`
  - 名称：`Experiment 1 (Accuracy)`
- 添加更多系列（exp2, exp3）

**图表类型**：
- 选择 **Line Chart**
- 启用 **Confidence Interval**（如果有多次运行）

**样式配置**：
- 损失曲线：红色系，实线
- 准确率曲线：蓝色系，虚线
- 不同实验：不同颜色

**坐标轴**：
- X 轴标题：`Epoch`
- Y 轴标题：`Loss / Accuracy`
- 设置合适的范围

**图例**：
- 位置：右上角
- 显示所有系列

3. 点击 **OK**

### 步骤 4: 添加统计信息

#### 添加最终值标注

1. 在图表上添加文本元素
2. 显示每个实验的最终准确率
3. 使用数据绑定自动更新

#### 添加最佳结果标记

1. **Tools → Highlight Rules**
2. 添加规则：
   - 类型：最优值高亮
   - 目标：准确率列
   - 样式：加粗、不同颜色
3. 应用规则

### 步骤 5: 多子图布局

如果需要分别显示损失和准确率：

1. 创建两个图表
2. 损失图表：只显示损失曲线
3. 准确率图表：只显示准确率曲线
4. 使用网格布局排列

### 步骤 6: 样式优化

1. **Format → Theme → Conference**
2. 或自定义：
   - 线条宽度：2pt
   - 标记大小：适当大小
   - 网格线：浅灰色
   - 背景：白色

### 步骤 7: 添加说明

1. 添加图表标题
2. 添加图例说明
3. 添加方法说明（如有必要）

### 步骤 8: 导出

1. **File → Export**
2. 选择 **PDF**
3. DPI: 300
4. 导出

## 高级功能

### 平滑曲线

在图表配置中启用平滑：
- 移动平均
- 样条插值

### 置信区间

如果有多次运行：
1. 计算均值和标准差
2. 在图表中显示置信区间
3. 使用阴影区域表示

### 对比基线

添加基线方法：
1. 导入基线数据
2. 添加到图表
3. 使用不同样式（虚线）区分

## 脚本自动化

使用脚本批量生成：

```python
# 加载所有实验数据
experiments = data.list_data(type="experiment")

# 为每个实验创建图表
for exp in experiments:
    chart_id = canvas.add_chart(
        chart_type="line",
        data=exp,
        x=100, y=100
    )
    
    # 应用样式
    style.apply_style(chart_id, chart_style)
    
    # 导出
    export.export_png(f"{exp.name}_curves.png")
```

## 结果

您应该得到一张清晰的训练曲线图，展示多个实验的对比，带有适当的样式和标注。

## 相关教程

- [教程 1](tutorial_01_first_figure.md) - 基础图表
- [教程 5](tutorial_05_batch_processing.md) - 批量处理

