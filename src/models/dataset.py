"""
数据集模型
Dataset Model

定义数据集的数据结构
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import numpy as np
import pandas as pd


class DataType(Enum):
    """数据类型枚举"""
    NUMERIC = auto()      # 数值型
    CATEGORICAL = auto()  # 分类型
    DATETIME = auto()     # 日期时间
    TEXT = auto()         # 文本
    BOOLEAN = auto()      # 布尔
    UNKNOWN = auto()      # 未知


@dataclass
class ColumnInfo:
    """列信息"""
    name: str
    dtype: str
    data_type: DataType
    count: int
    null_count: int
    unique_count: int
    min_value: Optional[Any] = None
    max_value: Optional[Any] = None
    mean: Optional[float] = None
    std: Optional[float] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "name": self.name,
            "dtype": self.dtype,
            "data_type": self.data_type.name,
            "count": self.count,
            "null_count": self.null_count,
            "unique_count": self.unique_count,
            "min_value": self.min_value,
            "max_value": self.max_value,
            "mean": self.mean,
            "std": self.std,
        }


@dataclass
class DatasetMetadata:
    """数据集元数据"""
    name: str
    source_path: Optional[str] = None
    source_type: str = "unknown"
    created_at: datetime = field(default_factory=datetime.now)
    modified_at: datetime = field(default_factory=datetime.now)
    description: str = ""
    shape: tuple = field(default_factory=tuple)
    size_bytes: int = 0
    columns: List[ColumnInfo] = field(default_factory=list)
    custom_metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "name": self.name,
            "source_path": self.source_path,
            "source_type": self.source_type,
            "created_at": self.created_at.isoformat(),
            "modified_at": self.modified_at.isoformat(),
            "description": self.description,
            "shape": list(self.shape),
            "size_bytes": self.size_bytes,
            "columns": [col.to_dict() for col in self.columns],
            "custom_metadata": self.custom_metadata,
        }


class Dataset:
    """
    数据集模型
    
    封装数据及其元信息
    """
    
    def __init__(
        self,
        data: Union[pd.DataFrame, np.ndarray, Dict[str, Any]],
        name: str = "dataset",
        source_path: Optional[Path] = None,
    ):
        """
        初始化数据集
        
        Args:
            data: 数据（DataFrame、数组或字典）
            name: 数据集名称
            source_path: 数据源路径
        """
        self._data = data
        self._metadata = self._create_metadata(data, name, source_path)
        
    @property
    def data(self) -> Union[pd.DataFrame, np.ndarray, Dict[str, Any]]:
        """获取原始数据"""
        return self._data
        
    @property
    def metadata(self) -> DatasetMetadata:
        """获取元数据"""
        return self._metadata
        
    @property
    def name(self) -> str:
        """获取数据集名称"""
        return self._metadata.name
        
    @property
    def shape(self) -> tuple:
        """获取数据形状"""
        return self._metadata.shape
        
    @property
    def columns(self) -> List[str]:
        """获取列名列表"""
        if isinstance(self._data, pd.DataFrame):
            return list(self._data.columns)
        elif isinstance(self._data, dict):
            return list(self._data.keys())
        return []
        
    def _create_metadata(
        self,
        data: Union[pd.DataFrame, np.ndarray, Dict[str, Any]],
        name: str,
        source_path: Optional[Path],
    ) -> DatasetMetadata:
        """创建元数据"""
        metadata = DatasetMetadata(
            name=name,
            source_path=str(source_path) if source_path else None,
        )
        
        if isinstance(data, pd.DataFrame):
            metadata.source_type = "dataframe"
            metadata.shape = data.shape
            metadata.size_bytes = data.memory_usage(deep=True).sum()
            metadata.columns = self._analyze_dataframe_columns(data)
            
        elif isinstance(data, np.ndarray):
            metadata.source_type = "array"
            metadata.shape = data.shape
            metadata.size_bytes = data.nbytes
            
        elif isinstance(data, dict):
            metadata.source_type = "dict"
            metadata.shape = (len(data),)
            
        return metadata
        
    def _analyze_dataframe_columns(self, df: pd.DataFrame) -> List[ColumnInfo]:
        """分析 DataFrame 列信息"""
        columns = []
        
        for col_name in df.columns:
            col = df[col_name]
            
            # 确定数据类型
            if pd.api.types.is_numeric_dtype(col):
                data_type = DataType.NUMERIC
            elif pd.api.types.is_datetime64_any_dtype(col):
                data_type = DataType.DATETIME
            elif pd.api.types.is_bool_dtype(col):
                data_type = DataType.BOOLEAN
            elif pd.api.types.is_categorical_dtype(col):
                data_type = DataType.CATEGORICAL
            else:
                data_type = DataType.TEXT
                
            info = ColumnInfo(
                name=str(col_name),
                dtype=str(col.dtype),
                data_type=data_type,
                count=len(col),
                null_count=col.isna().sum(),
                unique_count=col.nunique(),
            )
            
            # 数值列的额外统计
            if data_type == DataType.NUMERIC:
                info.min_value = float(col.min()) if not col.isna().all() else None
                info.max_value = float(col.max()) if not col.isna().all() else None
                info.mean = float(col.mean()) if not col.isna().all() else None
                info.std = float(col.std()) if not col.isna().all() else None
                
            columns.append(info)
            
        return columns
        
    def get_column(self, name: str) -> Optional[Union[pd.Series, np.ndarray]]:
        """
        获取指定列
        
        Args:
            name: 列名
            
        Returns:
            列数据
        """
        if isinstance(self._data, pd.DataFrame):
            if name in self._data.columns:
                return self._data[name]
        elif isinstance(self._data, dict):
            return self._data.get(name)
        return None
        
    def to_dataframe(self) -> pd.DataFrame:
        """转换为 DataFrame"""
        if isinstance(self._data, pd.DataFrame):
            return self._data
        elif isinstance(self._data, np.ndarray):
            return pd.DataFrame(self._data)
        elif isinstance(self._data, dict):
            return pd.DataFrame(self._data)
        else:
            raise ValueError(f"无法转换类型 {type(self._data)} 为 DataFrame")
            
    def to_numpy(self) -> np.ndarray:
        """转换为 NumPy 数组"""
        if isinstance(self._data, np.ndarray):
            return self._data
        elif isinstance(self._data, pd.DataFrame):
            return self._data.to_numpy()
        elif isinstance(self._data, dict):
            return np.array(list(self._data.values()))
        else:
            raise ValueError(f"无法转换类型 {type(self._data)} 为数组")
            
    def head(self, n: int = 5) -> Union[pd.DataFrame, np.ndarray]:
        """获取前 n 行"""
        if isinstance(self._data, pd.DataFrame):
            return self._data.head(n)
        elif isinstance(self._data, np.ndarray):
            return self._data[:n]
        return self._data
        
    def describe(self) -> pd.DataFrame:
        """获取统计描述"""
        if isinstance(self._data, pd.DataFrame):
            return self._data.describe()
        elif isinstance(self._data, np.ndarray):
            return pd.DataFrame(self._data).describe()
        return pd.DataFrame()

