# SciVis Pro 测试套件

本目录包含 SciVis Pro 的单元测试和集成测试。

## 测试结构

```
tests/
├── conftest.py                    # pytest fixtures 和配置
├── pytest.ini                     # pytest 配置文件
├── test_data_engine/             # 数据管理引擎测试
│   ├── test_loaders.py
│   └── test_data_manager.py
├── test_image_engine/             # 图像处理引擎测试
│   ├── test_basic_ops.py
│   └── test_analysis.py
├── test_render_engine/            # 渲染引擎测试
│   ├── test_image_renderer.py
│   └── test_chart_renderer.py
├── test_layout_engine/            # 布局引擎测试
│   ├── test_containers.py
│   └── test_elements.py
└── test_stats_engine/             # 统计引擎测试
    ├── test_metrics.py
    └── test_curves.py
```

## 运行测试

### 运行所有测试

```bash
pytest
```

### 运行特定模块的测试

```bash
pytest tests/test_data_engine/
pytest tests/test_image_engine/
```

### 运行特定测试文件

```bash
pytest tests/test_data_engine/test_loaders.py
```

### 运行特定测试函数

```bash
pytest tests/test_data_engine/test_loaders.py::TestImageLoader::test_load_png
```

### 运行并显示覆盖率

```bash
pytest --cov=src --cov-report=html --cov-report=term
```

### 运行快速测试（跳过慢速测试）

```bash
pytest -m "not slow"
```

## 测试标记

- `@pytest.mark.slow`: 标记为慢速测试
- `@pytest.mark.integration`: 标记为集成测试
- `@pytest.mark.unit`: 标记为单元测试

## 测试 Fixtures

`conftest.py` 提供了以下常用 fixtures：

- `temp_dir`: 临时目录
- `sample_image_array`: 示例图像数组
- `sample_pil_image`: 示例 PIL Image
- `sample_qpixmap`: 示例 QPixmap
- `sample_dataframe`: 示例 DataFrame
- `sample_image_file`: 示例图像文件
- `sample_csv_file`: 示例 CSV 文件
- `sample_classification_data`: 示例分类数据
- `sample_regression_data`: 示例回归数据
- `sample_segmentation_data`: 示例分割数据

## 测试覆盖率目标

- 总体覆盖率 > 80%
- 核心模块覆盖率 > 90%
- 关键功能覆盖率 > 95%

## 编写新测试

1. 在对应的测试目录中创建测试文件
2. 使用 `test_` 前缀命名测试函数
3. 使用 fixtures 提供测试数据
4. 包含正常流程和异常流程测试
5. 确保测试独立且可重复

## 注意事项

- 测试应该快速运行（< 1 秒每个测试）
- 避免依赖外部资源（网络、文件系统等）
- 使用临时目录进行文件操作
- 清理测试产生的临时文件

