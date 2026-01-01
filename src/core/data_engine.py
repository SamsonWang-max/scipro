"""
数据处理引擎
Data Processing Engine

负责数据的加载、转换、处理和管理
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Union, Callable
from dataclasses import dataclass, field
import numpy as np
import pandas as pd

from src.utils.logger import get_logger, LoggerMixin

logger = get_logger(__name__)


@dataclass
class DataInfo:
    """数据信息描述"""
    name: str
    shape: tuple
    dtype: str
    size_bytes: int
    columns: Optional[List[str]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class DataLoader:
    """
    数据加载器
    
    支持多种数据格式的加载
    """
    
    # 支持的文件格式及其加载器
    LOADERS: Dict[str, Callable] = {}
    
    @classmethod
    def register_loader(cls, extension: str, loader: Callable) -> None:
        """注册文件加载器"""
        cls.LOADERS[extension.lower()] = loader
        
    @classmethod
    def load(cls, file_path: Union[str, Path]) -> Any:
        """
        加载数据文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            加载的数据
        """
        file_path = Path(file_path)
        extension = file_path.suffix.lower().lstrip(".")
        
        if extension in cls.LOADERS:
            return cls.LOADERS[extension](file_path)
        else:
            raise ValueError(f"不支持的文件格式: {extension}")


# 注册内置加载器
def _load_csv(path: Path) -> pd.DataFrame:
    """加载 CSV 文件"""
    return pd.read_csv(path)


def _load_excel(path: Path) -> pd.DataFrame:
    """加载 Excel 文件"""
    return pd.read_excel(path)


def _load_numpy(path: Path) -> np.ndarray:
    """加载 NumPy 文件"""
    return np.load(path)


def _load_hdf5(path: Path) -> Dict[str, np.ndarray]:
    """加载 HDF5 文件"""
    import h5py
    data = {}
    with h5py.File(path, "r") as f:
        def load_recursive(group, prefix=""):
            for key in group.keys():
                item = group[key]
                full_key = f"{prefix}/{key}" if prefix else key
                if isinstance(item, h5py.Dataset):
                    data[full_key] = item[:]
                elif isinstance(item, h5py.Group):
                    load_recursive(item, full_key)
        load_recursive(f)
    return data


# 注册加载器
DataLoader.register_loader("csv", _load_csv)
DataLoader.register_loader("xlsx", _load_excel)
DataLoader.register_loader("xls", _load_excel)
DataLoader.register_loader("npy", _load_numpy)
DataLoader.register_loader("npz", _load_numpy)
DataLoader.register_loader("h5", _load_hdf5)
DataLoader.register_loader("hdf5", _load_hdf5)


class DataEngine(LoggerMixin):
    """
    数据引擎
    
    负责管理应用程序中的所有数据
    """
    
    def __init__(self):
        """初始化数据引擎"""
        self._datasets: Dict[str, Any] = {}
        self._data_info: Dict[str, DataInfo] = {}
        self._history: List[Dict[str, Any]] = []
        self._max_history = 50
        
        self.logger.info("数据引擎初始化完成")
        
    @property
    def datasets(self) -> Dict[str, Any]:
        """获取所有数据集"""
        return self._datasets.copy()
        
    @property
    def dataset_names(self) -> List[str]:
        """获取所有数据集名称"""
        return list(self._datasets.keys())
        
    def load_file(self, file_path: Union[str, Path], name: Optional[str] = None) -> str:
        """
        从文件加载数据
        
        Args:
            file_path: 文件路径
            name: 数据集名称，默认使用文件名
            
        Returns:
            数据集名称
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")
            
        # 使用文件名作为默认名称
        if name is None:
            name = file_path.stem
            
        # 确保名称唯一
        name = self._get_unique_name(name)
        
        # 加载数据
        self.logger.info(f"正在加载文件: {file_path}")
        data = DataLoader.load(file_path)
        
        # 添加到数据集
        self.add_dataset(name, data)
        
        self.logger.info(f"文件加载完成: {name}")
        return name
        
    def add_dataset(self, name: str, data: Any) -> None:
        """
        添加数据集
        
        Args:
            name: 数据集名称
            data: 数据
        """
        # 存储数据
        self._datasets[name] = data
        
        # 生成数据信息
        self._data_info[name] = self._create_data_info(name, data)
        
        # 记录历史
        self._add_history("add", name)
        
        self.logger.debug(f"添加数据集: {name}")
        
    def remove_dataset(self, name: str) -> None:
        """
        移除数据集
        
        Args:
            name: 数据集名称
        """
        if name not in self._datasets:
            raise KeyError(f"数据集不存在: {name}")
            
        del self._datasets[name]
        del self._data_info[name]
        
        self._add_history("remove", name)
        
        self.logger.debug(f"移除数据集: {name}")
        
    def get_dataset(self, name: str) -> Any:
        """
        获取数据集
        
        Args:
            name: 数据集名称
            
        Returns:
            数据
        """
        if name not in self._datasets:
            raise KeyError(f"数据集不存在: {name}")
            
        return self._datasets[name]
        
    def get_info(self, name: str) -> DataInfo:
        """
        获取数据集信息
        
        Args:
            name: 数据集名称
            
        Returns:
            数据信息
        """
        if name not in self._data_info:
            raise KeyError(f"数据集不存在: {name}")
            
        return self._data_info[name]
        
    def transform(
        self, 
        name: str, 
        transform_func: Callable[[Any], Any],
        new_name: Optional[str] = None,
    ) -> str:
        """
        对数据集应用转换
        
        Args:
            name: 源数据集名称
            transform_func: 转换函数
            new_name: 新数据集名称，默认覆盖原数据集
            
        Returns:
            结果数据集名称
        """
        data = self.get_dataset(name)
        result = transform_func(data)
        
        target_name = new_name or name
        if new_name:
            target_name = self._get_unique_name(new_name)
            
        self._datasets[target_name] = result
        self._data_info[target_name] = self._create_data_info(target_name, result)
        
        self._add_history("transform", target_name)
        
        return target_name
        
    def clear(self) -> None:
        """清除所有数据集"""
        self._datasets.clear()
        self._data_info.clear()
        self.logger.info("已清除所有数据集")
        
    def _get_unique_name(self, name: str) -> str:
        """获取唯一的数据集名称"""
        if name not in self._datasets:
            return name
            
        counter = 1
        while f"{name}_{counter}" in self._datasets:
            counter += 1
            
        return f"{name}_{counter}"
        
    def _create_data_info(self, name: str, data: Any) -> DataInfo:
        """创建数据信息对象"""
        if isinstance(data, pd.DataFrame):
            return DataInfo(
                name=name,
                shape=data.shape,
                dtype="DataFrame",
                size_bytes=data.memory_usage(deep=True).sum(),
                columns=list(data.columns),
            )
        elif isinstance(data, np.ndarray):
            return DataInfo(
                name=name,
                shape=data.shape,
                dtype=str(data.dtype),
                size_bytes=data.nbytes,
            )
        elif isinstance(data, dict):
            return DataInfo(
                name=name,
                shape=(len(data),),
                dtype="dict",
                size_bytes=0,
                columns=list(data.keys()),
            )
        else:
            return DataInfo(
                name=name,
                shape=(),
                dtype=type(data).__name__,
                size_bytes=0,
            )
            
    def _add_history(self, action: str, name: str) -> None:
        """添加历史记录"""
        from datetime import datetime
        
        self._history.append({
            "action": action,
            "name": name,
            "timestamp": datetime.now(),
        })
        
        # 限制历史记录数量
        if len(self._history) > self._max_history:
            self._history = self._history[-self._max_history:]

