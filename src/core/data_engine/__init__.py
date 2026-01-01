"""
数据管理引擎模块
Data Management Engine Module

提供统一的数据加载、管理、转换功能，支持多种科研数据格式。

主要组件:
    - DataEngine: 数据引擎（高级接口）
    - DataManager: 数据管理器（单例模式）
    - loaders: 各类数据加载器
    - models: 数据模型定义
    - converters: 数据转换器
"""

# 从父目录的 data_engine.py 导入 DataEngine（如果存在）
try:
    import sys
    from pathlib import Path
    # 导入父目录的 data_engine.py 模块
    parent_dir = Path(__file__).parent.parent
    if (parent_dir / "data_engine.py").exists():
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "data_engine_module",
            parent_dir / "data_engine.py"
        )
        data_engine_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(data_engine_module)
        DataEngine = data_engine_module.DataEngine
    else:
        # 如果文件不存在，使用 DataManager 作为别名
        from .manager import DataManager as DataEngine
except Exception:
    # 如果导入失败，使用 DataManager 作为别名
    from .manager import DataManager as DataEngine

from .manager import DataManager
from .models import (
    DataContainer,
    ImageData,
    VolumeData,
    TableData,
    TimeSeriesData,
    ExperimentData,
)
from .loaders import (
    BaseLoader,
    ImageLoader,
    NiftiLoader,
    DicomLoader,
    HDF5Loader,
    MatLoader,
    NumpyLoader,
    TableLoader,
    TensorLoader,
)

__all__ = [
    # Engine
    "DataEngine",
    # Manager
    "DataManager",
    # Models
    "DataContainer",
    "ImageData",
    "VolumeData",
    "TableData",
    "TimeSeriesData",
    "ExperimentData",
    # Loaders
    "BaseLoader",
    "ImageLoader",
    "NiftiLoader",
    "DicomLoader",
    "HDF5Loader",
    "MatLoader",
    "NumpyLoader",
    "TableLoader",
    "TensorLoader",
]

