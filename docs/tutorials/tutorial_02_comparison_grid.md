# 教程 2: 创建对比网格

本教程介绍如何创建多方法对比的网格布局。

## 目标

创建 3×3 网格，展示 3 种方法在 3 个样本上的结果。

## 步骤

### 步骤 1: 准备数据

准备 9 张图像：
- 3 种方法：Method A, Method B, Method C
- 3 个样本：Sample 1, Sample 2, Sample 3

文件命名建议：
```
method_a_sample_1.png
method_a_sample_2.png
method_a_sample_3.png
method_b_sample_1.png
...
```

### 步骤 2: 创建项目

1. **File → New from Template**
2. 选择 **"Comparison Grid"** 模板
3. 或创建空白项目，设置画布为双栏尺寸

### 步骤 3: 批量导入图像

1. **File → Import Data → Folder**
2. 选择包含图像的文件夹
3. 配置导入：
   - 文件类型：`*.png`
   - 递归扫描：启用
4. 在预览中选择所有图像
5. 点击 **Import**

### 步骤 4: 创建网格布局

#### 方法 1: 使用网格布局工具

1. 选择所有导入的图像（在项目面板中）
2. **Insert → Image Grid**
3. 配置：
   - 行数：3
   - 列数：3
   - 间距：20px
4. 点击 **Create**

#### 方法 2: 手动排列

1. 依次添加图像到画布
2. 使用对齐工具：
   - **Format → Align → Left**（列对齐）
   - **Format → Align → Top**（行对齐）
3. 使用分布工具：
   - **Format → Distribute → Horizontally**
   - **Format → Distribute → Vertically**

### 步骤 5: 添加标签

#### 行标签（方法名）

1. 在每行左侧添加文本：
   - 第一行：`Method A`
   - 第二行：`Method B`
   - 第三行：`Method C`

#### 列标签（样本名）

1. 在每列顶部添加文本：
   - 第一列：`Sample 1`
   - 第二列：`Sample 2`
   - 第三列：`Sample 3`

#### 使用智能标注

1. **Tools → Smart Annotation**
2. 自动放置标签避免重叠

### 步骤 6: 统一图像尺寸

1. 选择所有图像
2. 在属性面板中：
   - 设置统一宽度：例如 200px
   - 保持宽高比
3. 所有图像自动调整到相同尺寸

### 步骤 7: 应用样式

1. **Format → Theme → Journal Standard**
2. 或自定义：
   - 字体：Arial, 10pt
   - 标签加粗
   - 统一边框样式

### 步骤 8: 导出

1. **File → Export**
2. 选择 **PDF** 格式
3. 配置：
   - 尺寸：双栏（7 英寸）
   - DPI: 300
4. 导出

## 高级技巧

### 添加指标值

在图像下方添加数值：

1. 准备数据表格（方法 × 样本）
2. 在对应位置添加文本元素
3. 使用数据绑定自动更新

### 添加差异可视化

1. 选择两行图像
2. **Tools → Image Comparison**
3. 生成差异图
4. 添加到网格

### 使用模板

1. 保存当前布局为模板
2. 以后可以直接使用

## 结果

您应该得到一个清晰的 3×3 对比网格，展示不同方法在不同样本上的结果。

## 相关教程

- [教程 1](tutorial_01_first_figure.md) - 基础图表创建
- [教程 3](tutorial_03_training_curves.md) - 训练曲线可视化

