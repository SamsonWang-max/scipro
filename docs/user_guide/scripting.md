# 脚本编程指南

SciVis Pro 提供强大的 Python 脚本接口，支持自动化处理和批量操作。

## 脚本控制台

### 打开控制台

1. **Tools → Script Console**
2. 或使用快捷键 `Ctrl+Shift+C`

### 控制台界面

```
┌─────────────────────────────────┐
│  Script Console                 │
├─────────────────────────────────┤
│  >>> # 输入代码                 │
│  >>> app.new_project()          │
│  [输出结果]                     │
│                                 │
├─────────────────────────────────┤
│  [历史记录]                     │
└─────────────────────────────────┘
```

### 基本使用

**执行单行代码**：
```python
>>> app.new_project("My Project")
```

**执行多行代码**：
- 使用 `Shift+Enter` 换行
- 或使用脚本编辑器

## 脚本编辑器

### 打开编辑器

1. **Tools → Script Editor**
2. 创建新脚本或打开现有脚本

### 编辑器功能

- **语法高亮**：Python 语法高亮
- **代码补全**：自动补全 API
- **错误标记**：实时标记错误
- **代码片段**：快速插入代码片段

### 运行脚本

- **F5**：运行脚本
- **Ctrl+R**：运行并显示结果
- **Ctrl+Shift+R**：运行选中代码

## 预定义变量

脚本环境中自动提供：

- `app`: 应用程序对象
- `project`: 当前项目
- `canvas`: 当前画布
- `selection`: 选中的元素
- `data`: 数据管理器
- `style`: 样式管理器

## API 参考

### 项目 API

```python
# 新建项目
app.new_project(name="My Project")

# 打开项目
app.open_project("path/to/project.svproj")

# 保存项目
app.save_project()

# 获取当前项目
project = app.get_current_project()
```

### 数据 API

```python
# 加载数据
data_id = data.load_file("image.png", name="My Image")

# 获取数据
image_data = data.get_data(data_id)

# 列出所有数据
all_data = data.list_data()

# 删除数据
data.delete_data(data_id)
```

### 画布 API

```python
# 添加图像
image_id = canvas.add_image(data_id, x=100, y=100)

# 添加图表
chart_id = canvas.add_chart(
    chart_type="line",
    data=data_id,
    x=200, y=200
)

# 添加文本
text_id = canvas.add_text("Hello", x=300, y=300)

# 获取元素
element = canvas.get_element(image_id)

# 设置位置
canvas.set_position(image_id, x=150, y=150)

# 设置大小
canvas.set_size(image_id, width=400, height=300)

# 删除元素
canvas.remove_element(image_id)
```

### 样式 API

```python
# 设置主题
style.set_theme("IEEE")

# 获取颜色
colors = style.get_colors("viridis", count=5)

# 设置字体
style.set_font(family="Arial", size=12)

# 应用样式到元素
style.apply_style(element_id, {
    "font_color": "#000000",
    "background_color": "#FFFFFF"
})
```

### 渲染 API

```python
# 渲染图像
image = render.render_image(
    data_id,
    colormap="viridis",
    width=800, height=600
)

# 渲染图表
chart = render.render_chart(
    chart_type="line",
    data=data_id,
    style={"color": "#FF0000"}
)
```

### 导出 API

```python
# 导出为 PDF
export.export_pdf("output.pdf", dpi=300)

# 导出为 PNG
export.export_png("output.png", dpi=300)

# 导出为 SVG
export.export_svg("output.svg")

# 批量导出
export.batch_export(
    pages=["page1", "page2"],
    format="png",
    output_dir="output/"
)
```

## 批处理脚本

### 创建批处理脚本

1. **Tools → Batch Scripting**
2. 选择脚本模板
3. 配置参数
4. 运行脚本

### 脚本模板

**批量图像处理**：
```python
# 加载所有图像
images = data.list_data(type="image")

# 处理每个图像
for img_id in images:
    # 调整大小
    processed = image_engine.resize(img_id, width=1024, height=1024)
    
    # 应用增强
    enhanced = image_engine.enhance(processed, contrast=1.2)
    
    # 保存结果
    data.save_data(enhanced, f"processed_{img_id}")
```

**批量导出**：
```python
# 获取所有页面
pages = project.get_pages()

# 导出每个页面
for page in pages:
    canvas.set_current_page(page)
    export.export_png(
        f"page_{page.name}.png",
        dpi=300
    )
```

**批量图表生成**：
```python
# 遍历数据
for exp_name, exp_data in experiments.items():
    # 创建图表
    chart_id = canvas.add_chart(
        chart_type="line",
        data=exp_data,
        x=100, y=100
    )
    
    # 应用样式
    style.apply_style(chart_id, chart_style)
    
    # 导出
    export.export_png(f"{exp_name}_chart.png")
```

## 宏录制

### 录制操作

1. **Tools → Macro → Start Recording**
2. 执行操作（添加元素、修改属性等）
3. **Tools → Macro → Stop Recording**
4. 生成的 Python 代码自动保存

### 编辑宏

1. 打开录制的宏
2. 在脚本编辑器中编辑
3. 添加循环、条件等逻辑
4. 保存为脚本

### 播放宏

1. 选择录制的宏
2. 点击 **Play**
3. 或使用快捷键

## 代码片段库

### 使用代码片段

1. 在脚本编辑器中
2. 输入片段名称
3. 按 `Tab` 自动补全

### 常用片段

**添加图像**：
```python
# 片段: add_image
image_id = canvas.add_image(
    data.load_file("{file_path}"),
    x={x}, y={y},
    width={width}, height={height}
)
```

**创建图表**：
```python
# 片段: create_chart
chart_id = canvas.add_chart(
    chart_type="{chart_type}",
    data={data_id},
    x={x}, y={y}
)
```

## 错误处理

### 捕获错误

```python
try:
    result = canvas.add_image(data_id)
except Exception as e:
    print(f"Error: {e}")
    # 处理错误
```

### 调试

**打印调试信息**：
```python
print(f"Data ID: {data_id}")
print(f"Element: {element}")
```

**使用断点**：
- 在代码中添加 `breakpoint()`
- 调试器自动启动

## 示例脚本

### 示例 1: 创建对比网格

```python
# 加载图像
images = [
    data.load_file(f"method_{i}_result.png")
    for i in range(3)
]

# 创建网格布局
for i, img_id in enumerate(images):
    row = i // 3
    col = i % 3
    canvas.add_image(
        img_id,
        x=col * 300,
        y=row * 300,
        width=280, height=280
    )

# 添加标签
for i in range(3):
    canvas.add_text(
        f"Method {i+1}",
        x=i * 300 + 140,
        y=900
    )
```

### 示例 2: 批量处理实验数据

```python
# 加载实验数据
experiments = data.load_file("experiments.json")

# 为每个实验创建图表
for exp_name, exp_data in experiments.items():
    # 创建图表
    chart_id = canvas.add_chart(
        chart_type="line",
        data=exp_data,
        x=100, y=100
    )
    
    # 设置标题
    canvas.set_property(chart_id, "title", exp_name)
    
    # 导出
    export.export_png(f"{exp_name}.png")
```

## 最佳实践

1. **使用函数**：将重复代码封装为函数
2. **错误处理**：添加 try-except 块
3. **注释代码**：添加清晰的注释
4. **保存脚本**：保存常用脚本供以后使用
5. **分享脚本**：与社区分享有用的脚本

## 相关文档

- [API 参考](../api_reference/) - 完整的 API 文档
- [开发者文档](../developer_guide/) - 深入了解系统架构

