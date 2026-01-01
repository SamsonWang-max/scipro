"""
张量加载器
Tensor Loader

支持 PyTorch .pt 和 TensorFlow .pb 文件。
"""

import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import numpy as np

from .base import BaseLoader, LoadResult, LoaderError
from ..models.base import DataContainer, DataMetadata, DataType


class TensorContainer(DataContainer):
    """张量数据容器"""
    
    def __init__(
        self,
        data: Optional[Union[np.ndarray, Dict[str, np.ndarray]]] = None,
        metadata: Optional[DataMetadata] = None,
        framework: str = "unknown",
    ):
        super().__init__(data=data, metadata=metadata, data_type=DataType.TENSOR)
        self._framework = framework
        
        if isinstance(data, dict):
            self._tensors = data
        else:
            self._tensors = {"tensor": data} if data is not None else {}
    
    @property
    def shape(self):
        if self._tensors:
            first = list(self._tensors.values())[0]
            if isinstance(first, np.ndarray):
                return first.shape
        return (0,)
    
    @property
    def dtype(self):
        if self._tensors:
            first = list(self._tensors.values())[0]
            if isinstance(first, np.ndarray):
                return first.dtype
        return np.dtype(np.float32)
    
    @property
    def size_bytes(self) -> int:
        total = 0
        for tensor in self._tensors.values():
            if isinstance(tensor, np.ndarray):
                total += tensor.nbytes
        return total
    
    @property
    def framework(self) -> str:
        """获取来源框架"""
        return self._framework
    
    @property
    def tensors(self) -> Dict[str, np.ndarray]:
        """获取所有张量"""
        return self._tensors
    
    def get_tensor(self, name: str = "tensor") -> Optional[np.ndarray]:
        """获取指定张量"""
        return self._tensors.get(name)
    
    def list_tensors(self) -> List[str]:
        """列出所有张量名"""
        return list(self._tensors.keys())
    
    def validate(self) -> bool:
        return len(self._tensors) > 0
    
    def to_numpy(self) -> np.ndarray:
        if "tensor" in self._tensors:
            return self._tensors["tensor"].copy()
        elif self._tensors:
            return list(self._tensors.values())[0].copy()
        return np.array([])
    
    def copy(self) -> "TensorContainer":
        new_tensors = {k: v.copy() for k, v in self._tensors.items()}
        return TensorContainer(
            data=new_tensors,
            metadata=DataMetadata(**self._metadata.to_dict()),
            framework=self._framework,
        )
    
    def get_summary(self) -> Dict[str, Any]:
        return {
            "type": "TensorContainer",
            "name": self.name,
            "framework": self._framework,
            "num_tensors": len(self._tensors),
            "tensors": self.list_tensors()[:10],
            "memory": f"{self.size_bytes / 1024 / 1024:.2f} MB",
        }


class TensorLoader(BaseLoader):
    """
    张量加载器
    
    支持:
        - PyTorch (.pt, .pth, .ckpt)
        - TensorFlow SavedModel
        - ONNX (.onnx)
    
    Examples:
        >>> loader = TensorLoader()
        >>> 
        >>> # 加载 PyTorch 模型权重
        >>> result = loader.load("model.pt")
        >>> 
        >>> # 加载指定的张量
        >>> result = loader.load("model.pt", keys=["weight", "bias"])
    """
    
    @property
    def supported_extensions(self) -> List[str]:
        return ["pt", "pth", "ckpt", "onnx"]
    
    def load(
        self,
        file_path: Union[str, Path],
        keys: Optional[List[str]] = None,
        map_location: str = "cpu",
        convert_to_numpy: bool = True,
        **kwargs
    ) -> LoadResult:
        """
        加载张量文件
        
        Args:
            file_path: 文件路径
            keys: 要加载的键列表
            map_location: PyTorch 加载位置
            convert_to_numpy: 是否转换为 NumPy 数组
            **kwargs: 额外参数
            
        Returns:
            加载结果
        """
        start_time = time.time()
        
        try:
            path = self._check_file(file_path)
            ext = path.suffix.lower().lstrip(".")
            
            if ext in ["pt", "pth", "ckpt"]:
                tensors, framework = self._load_pytorch(path, keys, map_location, convert_to_numpy)
            elif ext == "onnx":
                tensors, framework = self._load_onnx(path, convert_to_numpy)
            else:
                raise LoaderError(f"不支持的张量格式: {ext}")
            
            # 创建元数据
            metadata = DataMetadata(
                name=path.stem,
                source_path=str(path),
                file_size=path.stat().st_size,
                format=ext,
                custom={
                    "framework": framework,
                    "num_tensors": len(tensors),
                    "tensor_names": list(tensors.keys())[:50],
                    "shapes": {k: v.shape for k, v in list(tensors.items())[:50]},
                },
            )
            
            # 创建容器
            container = TensorContainer(
                data=tensors,
                metadata=metadata,
                framework=framework,
            )
            
            load_time = time.time() - start_time
            
            return self._create_result(
                success=True,
                data=container,
                file_path=path,
                load_time=load_time,
            )
            
        except Exception as e:
            load_time = time.time() - start_time
            return self._create_result(
                success=False,
                file_path=file_path,
                error=str(e),
                load_time=load_time,
            )
    
    def validate(self, file_path: Union[str, Path]) -> bool:
        """验证张量文件"""
        try:
            path = Path(file_path)
            if not path.exists():
                return False
            
            ext = path.suffix.lower().lstrip(".")
            
            if ext in ["pt", "pth", "ckpt"]:
                # PyTorch 文件是 ZIP 或 pickle
                with open(path, "rb") as f:
                    header = f.read(4)
                    return header[:2] == b"PK" or header[0] == 0x80
            elif ext == "onnx":
                # ONNX 是 protobuf
                with open(path, "rb") as f:
                    header = f.read(2)
                    return header[0] in [0x08, 0x0a]
            
            return True
            
        except Exception:
            return False
    
    def get_metadata(self, file_path: Union[str, Path]) -> DataMetadata:
        """提取张量元数据"""
        try:
            path = Path(file_path)
            ext = path.suffix.lower().lstrip(".")
            
            return DataMetadata(
                name=path.stem,
                source_path=str(path),
                file_size=path.stat().st_size,
                format=ext,
            )
            
        except Exception:
            return DataMetadata(name=Path(file_path).stem)
    
    def _load_pytorch(
        self,
        path: Path,
        keys: Optional[List[str]],
        map_location: str,
        convert_to_numpy: bool,
    ) -> tuple:
        """加载 PyTorch 文件"""
        try:
            import torch
        except ImportError:
            raise LoaderError("加载 PyTorch 文件需要安装 torch: pip install torch")
        
        # 加载文件
        data = torch.load(str(path), map_location=map_location)
        
        # 处理不同类型的保存格式
        if isinstance(data, dict):
            # 可能是 state_dict 或检查点
            if "state_dict" in data:
                state = data["state_dict"]
            elif "model_state_dict" in data:
                state = data["model_state_dict"]
            elif "model" in data:
                state = data["model"]
            else:
                state = data
        elif hasattr(data, "state_dict"):
            # 是模型对象
            state = data.state_dict()
        else:
            state = {"tensor": data}
        
        # 过滤键
        if keys:
            state = {k: v for k, v in state.items() if k in keys}
        
        # 转换为 NumPy
        tensors = {}
        for key, value in state.items():
            if isinstance(value, torch.Tensor):
                if convert_to_numpy:
                    tensors[key] = value.detach().cpu().numpy()
                else:
                    tensors[key] = value
            elif isinstance(value, np.ndarray):
                tensors[key] = value
        
        return tensors, "pytorch"
    
    def _load_onnx(
        self,
        path: Path,
        convert_to_numpy: bool,
    ) -> tuple:
        """加载 ONNX 文件"""
        try:
            import onnx
            from onnx import numpy_helper
        except ImportError:
            raise LoaderError("加载 ONNX 文件需要安装 onnx: pip install onnx")
        
        model = onnx.load(str(path))
        
        tensors = {}
        
        # 提取初始化器（权重）
        for initializer in model.graph.initializer:
            arr = numpy_helper.to_array(initializer)
            tensors[initializer.name] = arr
        
        return tensors, "onnx"

