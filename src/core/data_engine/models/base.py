"""
数据容器基类
Data Container Base Class

定义所有数据模型的基础接口和通用功能。
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union
from uuid import uuid4
import copy

import numpy as np


class DataType(Enum):
    """数据类型枚举"""
    IMAGE = auto()          # 2D 图像
    VOLUME = auto()         # 3D 体数据
    TABLE = auto()          # 表格数据
    TIMESERIES = auto()     # 时序数据
    EXPERIMENT = auto()     # 实验数据
    TENSOR = auto()         # 张量数据
    GENERIC = auto()        # 通用数据


@dataclass
class DataMetadata:
    """
    数据元数据
    
    存储数据的描述信息和属性。
    
    Attributes:
        name: 数据名称
        description: 数据描述
        source_path: 数据来源路径
        created_at: 创建时间
        modified_at: 修改时间
        file_size: 文件大小（字节）
        format: 数据格式
        version: 数据版本
        author: 作者
        tags: 标签列表
        custom: 自定义元数据
    """
    name: str = ""
    description: str = ""
    source_path: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    modified_at: datetime = field(default_factory=datetime.now)
    file_size: int = 0
    format: str = ""
    version: str = "1.0"
    author: str = ""
    tags: List[str] = field(default_factory=list)
    custom: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "name": self.name,
            "description": self.description,
            "source_path": self.source_path,
            "created_at": self.created_at.isoformat(),
            "modified_at": self.modified_at.isoformat(),
            "file_size": self.file_size,
            "format": self.format,
            "version": self.version,
            "author": self.author,
            "tags": self.tags,
            "custom": self.custom,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DataMetadata":
        """从字典创建"""
        return cls(
            name=data.get("name", ""),
            description=data.get("description", ""),
            source_path=data.get("source_path"),
            created_at=datetime.fromisoformat(data["created_at"]) if "created_at" in data else datetime.now(),
            modified_at=datetime.fromisoformat(data["modified_at"]) if "modified_at" in data else datetime.now(),
            file_size=data.get("file_size", 0),
            format=data.get("format", ""),
            version=data.get("version", "1.0"),
            author=data.get("author", ""),
            tags=data.get("tags", []),
            custom=data.get("custom", {}),
        )
    
    def update(self, **kwargs) -> None:
        """更新元数据字段"""
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        self.modified_at = datetime.now()


class DataContainer(ABC):
    """
    数据容器基类
    
    所有数据模型的抽象基类，定义统一的接口规范。
    
    Attributes:
        id: 唯一标识符
        data_type: 数据类型
        metadata: 元数据
        _data: 内部数据存储
        _is_loaded: 数据是否已加载
        _is_modified: 数据是否已修改
    """
    
    def __init__(
        self,
        data: Optional[Any] = None,
        metadata: Optional[DataMetadata] = None,
        data_type: DataType = DataType.GENERIC,
    ):
        """
        初始化数据容器
        
        Args:
            data: 原始数据
            metadata: 元数据
            data_type: 数据类型
        """
        self._id: str = str(uuid4())
        self._data_type: DataType = data_type
        self._metadata: DataMetadata = metadata or DataMetadata()
        self._data: Optional[Any] = data
        self._is_loaded: bool = data is not None
        self._is_modified: bool = False
        self._parent_id: Optional[str] = None
        self._children_ids: List[str] = []
        
    # ==================== 属性 ====================
    
    @property
    def id(self) -> str:
        """获取唯一标识符"""
        return self._id
    
    @property
    def data_type(self) -> DataType:
        """获取数据类型"""
        return self._data_type
    
    @property
    def metadata(self) -> DataMetadata:
        """获取元数据"""
        return self._metadata
    
    @metadata.setter
    def metadata(self, value: DataMetadata) -> None:
        """设置元数据"""
        self._metadata = value
        self._is_modified = True
    
    @property
    def name(self) -> str:
        """获取数据名称"""
        return self._metadata.name
    
    @name.setter
    def name(self, value: str) -> None:
        """设置数据名称"""
        self._metadata.name = value
        self._metadata.modified_at = datetime.now()
        self._is_modified = True
    
    @property
    def is_loaded(self) -> bool:
        """检查数据是否已加载"""
        return self._is_loaded
    
    @property
    def is_modified(self) -> bool:
        """检查数据是否已修改"""
        return self._is_modified
    
    @property
    def data(self) -> Optional[Any]:
        """获取原始数据"""
        return self._data
    
    @data.setter
    def data(self, value: Any) -> None:
        """设置原始数据"""
        self._data = value
        self._is_loaded = value is not None
        self._is_modified = True
        self._metadata.modified_at = datetime.now()
    
    # ==================== 抽象方法 ====================
    
    @property
    @abstractmethod
    def shape(self) -> Tuple[int, ...]:
        """
        获取数据形状
        
        Returns:
            数据维度元组
        """
        pass
    
    @property
    @abstractmethod
    def dtype(self) -> np.dtype:
        """
        获取数据类型
        
        Returns:
            NumPy 数据类型
        """
        pass
    
    @property
    @abstractmethod
    def size_bytes(self) -> int:
        """
        获取数据占用内存大小（字节）
        
        Returns:
            内存大小
        """
        pass
    
    @abstractmethod
    def validate(self) -> bool:
        """
        验证数据完整性和有效性
        
        Returns:
            是否有效
        """
        pass
    
    @abstractmethod
    def to_numpy(self) -> np.ndarray:
        """
        转换为 NumPy 数组
        
        Returns:
            NumPy 数组
        """
        pass
    
    @abstractmethod
    def copy(self) -> "DataContainer":
        """
        创建数据的深拷贝
        
        Returns:
            新的数据容器实例
        """
        pass
    
    @abstractmethod
    def get_summary(self) -> Dict[str, Any]:
        """
        获取数据摘要信息
        
        Returns:
            摘要字典
        """
        pass
    
    # ==================== 通用方法 ====================
    
    def mark_modified(self) -> None:
        """标记数据已修改"""
        self._is_modified = True
        self._metadata.modified_at = datetime.now()
    
    def mark_saved(self) -> None:
        """标记数据已保存"""
        self._is_modified = False
    
    def set_parent(self, parent_id: str) -> None:
        """设置父数据 ID"""
        self._parent_id = parent_id
    
    def add_child(self, child_id: str) -> None:
        """添加子数据 ID"""
        if child_id not in self._children_ids:
            self._children_ids.append(child_id)
    
    def remove_child(self, child_id: str) -> None:
        """移除子数据 ID"""
        if child_id in self._children_ids:
            self._children_ids.remove(child_id)
    
    def get_info(self) -> Dict[str, Any]:
        """
        获取数据信息
        
        Returns:
            包含 ID、类型、形状等信息的字典
        """
        return {
            "id": self._id,
            "data_type": self._data_type.name,
            "name": self.name,
            "shape": self.shape,
            "dtype": str(self.dtype),
            "size_bytes": self.size_bytes,
            "is_loaded": self._is_loaded,
            "is_modified": self._is_modified,
            "metadata": self._metadata.to_dict(),
        }
    
    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"id='{self._id[:8]}...', "
            f"name='{self.name}', "
            f"shape={self.shape}, "
            f"dtype={self.dtype})"
        )
    
    def __str__(self) -> str:
        return f"{self.__class__.__name__}: {self.name} {self.shape}"


class DataContainerError(Exception):
    """数据容器异常基类"""
    pass


class DataValidationError(DataContainerError):
    """数据验证错误"""
    pass


class DataLoadError(DataContainerError):
    """数据加载错误"""
    pass


class DataConversionError(DataContainerError):
    """数据转换错误"""
    pass

