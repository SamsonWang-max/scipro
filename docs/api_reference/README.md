# API 参考

本文档提供 SciVis Pro 的 API 参考。

## 核心模块

### src.core

- [DataEngine](core/data_engine.md) - 数据处理引擎
- [RenderEngine](core/render_engine.md) - 渲染引擎
- [ComputeEngine](core/compute_engine.md) - 计算引擎

### src.models

- [Project](models/project.md) - 项目模型
- [Dataset](models/dataset.md) - 数据集模型
- [Chart](models/chart.md) - 图表模型

### src.services

- [FileService](services/file_service.md) - 文件服务
- [ExportService](services/export_service.md) - 导出服务
- [AnalysisService](services/analysis_service.md) - 分析服务

### src.plugins

- [PluginBase](plugins/plugin_base.md) - 插件基类
- [PluginManager](plugins/plugin_manager.md) - 插件管理器

## 使用示例

### 加载数据

```python
from src.core import DataEngine

engine = DataEngine()
name = engine.load_file("data.csv")
data = engine.get_dataset(name)
```

### 创建图表

```python
from src.core import RenderEngine, ChartType

render = RenderEngine()
context = render.create_figure("my_chart", figsize=(10, 6))
render.render(ChartType.LINE, context, data, title="My Chart")
render.export(context, "output.png", dpi=300)
```

### 统计分析

```python
from src.services import AnalysisService

analysis = AnalysisService()
stats = analysis.descriptive_statistics(data)
corr = analysis.correlation_analysis(data)
```

