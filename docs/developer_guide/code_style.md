# 代码规范

本文档定义 SciVis Pro 项目的代码风格和规范。

## Python 代码风格

### PEP 8 遵循

遵循 Python PEP 8 代码风格指南。

### 工具

使用以下工具检查代码风格：

```bash
# 格式化
black src/

# 检查
flake8 src/
pylint src/
```

### 行长度

- 最大行长度：100 字符
- 使用括号或反斜杠换行

### 导入顺序

1. 标准库
2. 第三方库
3. 本地模块

```python
import os
from pathlib import Path

import numpy as np
from PyQt6.QtWidgets import QWidget

from src.core.data_engine import DataManager
```

## 类型注解

### 函数注解

所有函数应包含类型注解：

```python
def process_image(
    image: np.ndarray,
    width: int,
    height: int
) -> np.ndarray:
    """处理图像"""
    pass
```

### 变量注解

复杂类型应使用类型注解：

```python
from typing import List, Dict, Optional

data: List[Dict[str, Any]] = []
result: Optional[str] = None
```

## 文档字符串

### Google 风格

使用 Google 风格的文档字符串：

```python
def calculate_psnr(
    image1: np.ndarray,
    image2: np.ndarray
) -> float:
    """
    计算两个图像的 PSNR
    
    Args:
        image1: 第一张图像
        image2: 第二张图像
        
    Returns:
        PSNR 值（dB）
        
    Raises:
        ValueError: 如果图像尺寸不匹配
    """
    pass
```

### 类文档

```python
class DataManager:
    """
    数据管理器
    
    负责管理应用程序中的所有数据，提供数据加载、
    存储、查询等功能。
    
    Attributes:
        datasets: 数据集字典
        cache_size: 缓存大小限制
    """
    pass
```

## 命名规范

### 变量和函数

- 使用 `snake_case`
- 描述性名称

```python
def calculate_mean_value():
    data_list = []
    result_value = 0.0
```

### 类名

- 使用 `PascalCase`
- 描述性名称

```python
class ImageRenderer:
    pass

class DataLoaderPlugin:
    pass
```

### 常量

- 使用 `UPPER_SNAKE_CASE`

```python
MAX_FILE_SIZE = 10 * 1024 * 1024
DEFAULT_DPI = 300
```

### 私有成员

- 使用单下划线前缀 `_private`
- 使用双下划线前缀 `__very_private`（很少使用）

## 错误处理

### 异常类型

使用合适的异常类型：

```python
if not file_path.exists():
    raise FileNotFoundError(f"File not found: {file_path}")

if value < 0:
    raise ValueError(f"Value must be non-negative: {value}")
```

### 异常处理

```python
try:
    result = load_data(file_path)
except FileNotFoundError:
    logger.error(f"File not found: {file_path}")
    raise
except Exception as e:
    logger.error(f"Unexpected error: {e}")
    raise
```

## 日志记录

### 使用日志

```python
from src.utils.logger import get_logger

logger = get_logger(__name__)

logger.info("Operation started")
logger.warning("Potential issue")
logger.error("Error occurred")
```

### 日志级别

- `DEBUG`: 调试信息
- `INFO`: 一般信息
- `WARNING`: 警告
- `ERROR`: 错误
- `CRITICAL`: 严重错误

## 测试

### 测试文件命名

- 测试文件：`test_*.py`
- 测试类：`Test*`
- 测试函数：`test_*`

### 测试结构

```python
class TestImageLoader:
    def test_load_png(self, sample_image_file):
        """测试加载 PNG 图像"""
        loader = ImageLoader()
        result = loader.load(sample_image_file)
        assert result is not None
```

## 注释

### 代码注释

- 解释"为什么"而非"是什么"
- 保持注释与代码同步

```python
# 使用 LRU 缓存以提高性能
cached_result = cache.get(key)
```

### TODO 注释

```python
# TODO: 实现 GPU 加速
# FIXME: 修复内存泄漏问题
```

## 文件组织

### 模块结构

```
module/
├── __init__.py      # 模块导出
├── core.py          # 核心功能
├── utils.py         # 工具函数
└── tests/           # 测试
    └── test_core.py
```

### __init__.py

```python
"""模块说明"""

from .core import CoreClass
from .utils import utility_function

__all__ = [
    "CoreClass",
    "utility_function",
]
```

## Git 提交

### 提交信息格式

```
<type>: <subject>

<body>

<footer>
```

### 类型

- `feat`: 新功能
- `fix`: 修复
- `docs`: 文档
- `style`: 格式
- `refactor`: 重构
- `test`: 测试
- `chore`: 构建/工具

## 相关工具

- **black**: 代码格式化
- **flake8**: 代码检查
- **pylint**: 代码质量
- **mypy**: 类型检查
- **pytest**: 测试框架

## 相关文档

- [PEP 8](https://www.python.org/dev/peps/pep-0008/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)

