"""
图像处理引擎基类
Image Processing Engine Base Classes

定义操作基类、操作历史管理等。
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum, auto
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

import numpy as np


class OperationMode(Enum):
    """操作模式"""
    IN_PLACE = auto()  # 原地操作
    COPY = auto()      # 复制操作


class OperationStatus(Enum):
    """操作状态"""
    PENDING = auto()
    RUNNING = auto()
    COMPLETED = auto()
    FAILED = auto()
    CANCELLED = auto()


class OperationError(Exception):
    """操作错误"""
    pass


@dataclass
class OperationRecord:
    """
    操作记录
    
    Attributes:
        operation_id: 操作 ID
        operation_name: 操作名称
        timestamp: 时间戳
        parameters: 操作参数
        status: 操作状态
        error: 错误信息
        input_shape: 输入形状
        output_shape: 输出形状
        execution_time: 执行时间（秒）
    """
    operation_id: str
    operation_name: str
    timestamp: datetime
    parameters: Dict[str, Any] = field(default_factory=dict)
    status: OperationStatus = OperationStatus.COMPLETED
    error: Optional[str] = None
    input_shape: Optional[Tuple[int, ...]] = None
    output_shape: Optional[Tuple[int, ...]] = None
    execution_time: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = asdict(self)
        data["timestamp"] = self.timestamp.isoformat()
        data["status"] = self.status.name
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "OperationRecord":
        """从字典创建"""
        data = data.copy()
        data["timestamp"] = datetime.fromisoformat(data["timestamp"])
        data["status"] = OperationStatus[data["status"]]
        return cls(**data)


class OperationHistory:
    """
    操作历史
    
    管理图像处理操作的历史记录，支持撤销和重做。
    """
    
    def __init__(self, max_history: int = 100):
        """
        初始化操作历史
        
        Args:
            max_history: 最大历史记录数
        """
        self._history: List[OperationRecord] = []
        self._current_index: int = -1
        self._max_history = max_history
        self._states: List[np.ndarray] = []  # 保存状态快照
    
    def add(
        self,
        operation: "ImageOperation",
        input_array: np.ndarray,
        output_array: np.ndarray,
        execution_time: float = 0.0,
        status: OperationStatus = OperationStatus.COMPLETED,
        error: Optional[str] = None,
    ) -> None:
        """
        添加操作记录
        
        Args:
            operation: 操作对象
            input_array: 输入数组
            output_array: 输出数组
            execution_time: 执行时间
            status: 操作状态
            error: 错误信息
        """
        record = OperationRecord(
            operation_id=operation.id,
            operation_name=operation.name,
            timestamp=datetime.now(),
            parameters=operation.get_parameters(),
            status=status,
            error=error,
            input_shape=input_array.shape if input_array is not None else None,
            output_shape=output_array.shape if output_array is not None else None,
            execution_time=execution_time,
        )
        
        # 移除当前位置之后的历史（如果有重做操作）
        if self._current_index < len(self._history) - 1:
            self._history = self._history[:self._current_index + 1]
            self._states = self._states[:self._current_index + 2]
        
        # 添加记录
        self._history.append(record)
        self._current_index = len(self._history) - 1
        
        # 保存状态快照（如果支持）
        if output_array is not None and operation.save_state:
            self._states.append(output_array.copy())
        
        # 限制历史长度
        if len(self._history) > self._max_history:
            self._history.pop(0)
            self._current_index -= 1
            if self._states:
                self._states.pop(0)
    
    def can_undo(self) -> bool:
        """是否可以撤销"""
        return self._current_index >= 0
    
    def can_redo(self) -> bool:
        """是否可以重做"""
        return self._current_index < len(self._history) - 1
    
    def undo(self) -> Optional[OperationRecord]:
        """撤销"""
        if not self.can_undo():
            return None
        
        self._current_index -= 1
        return self._history[self._current_index + 1]
    
    def redo(self) -> Optional[OperationRecord]:
        """重做"""
        if not self.can_redo():
            return None
        
        self._current_index += 1
        return self._history[self._current_index]
    
    def get_state(self, index: Optional[int] = None) -> Optional[np.ndarray]:
        """
        获取状态快照
        
        Args:
            index: 历史索引（None 表示当前）
            
        Returns:
            状态数组
        """
        if not self._states:
            return None
        
        if index is None:
            idx = self._current_index + 1
        else:
            idx = index + 1
        
        if 0 <= idx < len(self._states):
            return self._states[idx].copy()
        
        return None
    
    def get_current_record(self) -> Optional[OperationRecord]:
        """获取当前操作记录"""
        if 0 <= self._current_index < len(self._history):
            return self._history[self._current_index]
        return None
    
    def get_history(self) -> List[OperationRecord]:
        """获取完整历史"""
        return self._history.copy()
    
    def clear(self) -> None:
        """清空历史"""
        self._history.clear()
        self._states.clear()
        self._current_index = -1
    
    def to_dict(self) -> Dict[str, Any]:
        """序列化为字典"""
        return {
            "history": [r.to_dict() for r in self._history],
            "current_index": self._current_index,
            "max_history": self._max_history,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "OperationHistory":
        """从字典反序列化"""
        history = cls(max_history=data.get("max_history", 100))
        history._history = [
            OperationRecord.from_dict(r) for r in data["history"]
        ]
        history._current_index = data["current_index"]
        return history


class ImageOperation(ABC):
    """
    图像操作基类
    
    所有图像处理操作的抽象基类。
    """
    
    def __init__(
        self,
        name: str,
        save_state: bool = True,
        reversible: bool = False,
        **parameters
    ):
        """
        初始化操作
        
        Args:
            name: 操作名称
            save_state: 是否保存状态快照
            reversible: 是否可逆
            **parameters: 操作参数
        """
        from uuid import uuid4
        
        self._id: str = str(uuid4())
        self._name: str = name
        self._parameters: Dict[str, Any] = parameters
        self._save_state: bool = save_state
        self._reversible: bool = reversible
    
    @property
    def id(self) -> str:
        """操作 ID"""
        return self._id
    
    @property
    def name(self) -> str:
        """操作名称"""
        return self._name
    
    @property
    def save_state(self) -> bool:
        """是否保存状态"""
        return self._save_state
    
    @property
    def reversible(self) -> bool:
        """是否可逆"""
        return self._reversible
    
    def get_parameters(self) -> Dict[str, Any]:
        """获取操作参数"""
        return self._parameters.copy()
    
    def set_parameters(self, **kwargs) -> None:
        """设置操作参数"""
        self._parameters.update(kwargs)
    
    @abstractmethod
    def apply(
        self,
        image: np.ndarray,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        应用操作
        
        Args:
            image: 输入图像
            mode: 操作模式
            
        Returns:
            处理后的图像
        """
        pass
    
    def inverse(self, image: np.ndarray) -> np.ndarray:
        """
        逆操作（如果可逆）
        
        Args:
            image: 输入图像
            
        Returns:
            逆操作结果
        """
        if not self._reversible:
            raise OperationError(f"操作 {self._name} 不可逆")
        
        raise NotImplementedError(f"操作 {self._name} 的逆操作未实现")
    
    def validate(self, image: np.ndarray) -> bool:
        """
        验证输入图像
        
        Args:
            image: 输入图像
            
        Returns:
            是否有效
        """
        if image is None:
            return False
        
        if not isinstance(image, np.ndarray):
            return False
        
        if image.ndim < 2 or image.ndim > 4:
            return False
        
        if image.size == 0:
            return False
        
        return True
    
    def to_dict(self) -> Dict[str, Any]:
        """序列化为字典"""
        return {
            "id": self._id,
            "name": self._name,
            "parameters": self._parameters,
            "save_state": self._save_state,
            "reversible": self._reversible,
        }
    
    @classmethod
    @abstractmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ImageOperation":
        """从字典反序列化"""
        pass


class OperationRegistry:
    """
    操作注册表
    
    管理所有可用的图像处理操作。
    """
    
    _instance: Optional["OperationRegistry"] = None
    
    def __new__(cls) -> "OperationRegistry":
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._operations: Dict[str, type] = {}
        return cls._instance
    
    def register(self, operation_class: type) -> None:
        """
        注册操作类
        
        Args:
            operation_class: 操作类
        """
        name = operation_class.__name__
        self._operations[name] = operation_class
    
    def get(self, name: str) -> Optional[type]:
        """
        获取操作类
        
        Args:
            name: 操作名称
            
        Returns:
            操作类
        """
        return self._operations.get(name)
    
    def create(self, name: str, **parameters) -> Optional[ImageOperation]:
        """
        创建操作实例
        
        Args:
            name: 操作名称
            **parameters: 操作参数
            
        Returns:
            操作实例
        """
        op_class = self.get(name)
        if op_class:
            return op_class(**parameters)
        return None
    
    def list_operations(self) -> List[str]:
        """列出所有操作"""
        return list(self._operations.keys())


# 全局注册表
operation_registry = OperationRegistry()


def register_operation(cls: type) -> type:
    """装饰器：注册操作类"""
    operation_registry.register(cls)
    return cls


def get_backend() -> str:
    """
    获取计算后端
    
    Returns:
        'numpy' 或 'cupy'
    """
    try:
        import cupy as cp
        # 检查是否有 GPU
        if cp.cuda.is_available():
            return "cupy"
    except ImportError:
        pass
    
    return "numpy"


def as_array(array: Union[np.ndarray, Any], backend: str = "numpy") -> np.ndarray:
    """
    转换为数组（支持 GPU）
    
    Args:
        array: 输入数组
        backend: 计算后端
        
    Returns:
        数组
    """
    if backend == "cupy":
        try:
            import cupy as cp
            if isinstance(array, cp.ndarray):
                return array
            return cp.asarray(array)
        except ImportError:
            pass
    
    if isinstance(array, np.ndarray):
        return array
    return np.asarray(array)


def as_numpy(array: Any) -> np.ndarray:
    """
    转换为 NumPy 数组（从 GPU 内存转回 CPU）
    
    Args:
        array: 输入数组
        
    Returns:
        NumPy 数组
    """
    try:
        import cupy as cp
        if isinstance(array, cp.ndarray):
            return cp.asnumpy(array)
    except ImportError:
        pass
    
    return np.asarray(array)

