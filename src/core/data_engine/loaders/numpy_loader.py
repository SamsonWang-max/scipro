"""
NumPy 加载器
NumPy Loader

支持 NumPy 数组文件格式。
"""

import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import numpy as np

from .base import BaseLoader, LoadResult, LoaderError
from ..models.base import DataContainer, DataMetadata, DataType


class NumpyContainer(DataContainer):
    """NumPy 数据容器"""
    
    def __init__(
        self,
        data: Optional[Union[np.ndarray, Dict[str, np.ndarray]]] = None,
        metadata: Optional[DataMetadata] = None,
        is_npz: bool = False,
    ):
        super().__init__(data=data, metadata=metadata, data_type=DataType.GENERIC)
        self._is_npz = is_npz
        
        if is_npz and isinstance(data, dict):
            self._arrays = data
        else:
            self._arrays = {"data": data} if data is not None else {}
    
    @property
    def shape(self):
        if self._data is not None and isinstance(self._data, np.ndarray):
            return self._data.shape
        elif self._arrays:
            first = list(self._arrays.values())[0]
            return first.shape
        return (0,)
    
    @property
    def dtype(self):
        if self._data is not None and isinstance(self._data, np.ndarray):
            return self._data.dtype
        elif self._arrays:
            first = list(self._arrays.values())[0]
            return first.dtype
        return np.dtype(np.float64)
    
    @property
    def size_bytes(self) -> int:
        total = 0
        for arr in self._arrays.values():
            total += arr.nbytes
        return total
    
    @property
    def arrays(self) -> Dict[str, np.ndarray]:
        """获取所有数组（用于 .npz）"""
        return self._arrays
    
    @property
    def is_npz(self) -> bool:
        """是否为 .npz 格式"""
        return self._is_npz
    
    def get_array(self, name: str = "data") -> Optional[np.ndarray]:
        """获取指定数组"""
        return self._arrays.get(name)
    
    def list_arrays(self) -> List[str]:
        """列出所有数组名"""
        return list(self._arrays.keys())
    
    def validate(self) -> bool:
        return len(self._arrays) > 0
    
    def to_numpy(self) -> np.ndarray:
        if "data" in self._arrays:
            return self._arrays["data"].copy()
        elif self._arrays:
            return list(self._arrays.values())[0].copy()
        return np.array([])
    
    def copy(self) -> "NumpyContainer":
        new_arrays = {k: v.copy() for k, v in self._arrays.items()}
        return NumpyContainer(
            data=new_arrays if self._is_npz else new_arrays.get("data"),
            metadata=DataMetadata(**self._metadata.to_dict()),
            is_npz=self._is_npz,
        )
    
    def get_summary(self) -> Dict[str, Any]:
        return {
            "type": "NumpyContainer",
            "name": self.name,
            "shape": self.shape,
            "dtype": str(self.dtype),
            "is_npz": self._is_npz,
            "num_arrays": len(self._arrays),
            "memory": f"{self.size_bytes / 1024 / 1024:.2f} MB",
        }


class NumpyLoader(BaseLoader):
    """
    NumPy 加载器
    
    支持:
        - .npy (单个数组)
        - .npz (多个数组)
    
    Examples:
        >>> loader = NumpyLoader()
        >>> 
        >>> # 加载 .npy
        >>> result = loader.load("array.npy")
        >>> 
        >>> # 加载 .npz
        >>> result = loader.load("arrays.npz")
        >>> print(result.data.list_arrays())
    """
    
    @property
    def supported_extensions(self) -> List[str]:
        return ["npy", "npz"]
    
    def load(
        self,
        file_path: Union[str, Path],
        allow_pickle: bool = False,
        mmap_mode: Optional[str] = None,
        **kwargs
    ) -> LoadResult:
        """
        加载 NumPy 文件
        
        Args:
            file_path: 文件路径
            allow_pickle: 是否允许加载 pickle 对象
            mmap_mode: 内存映射模式 (None, 'r', 'r+', 'w+', 'c')
            **kwargs: 额外参数
            
        Returns:
            加载结果
        """
        start_time = time.time()
        
        try:
            path = self._check_file(file_path)
            ext = path.suffix.lower()
            
            if ext == ".npy":
                data = np.load(
                    str(path),
                    allow_pickle=allow_pickle,
                    mmap_mode=mmap_mode,
                )
                is_npz = False
                arrays = {"data": data}
            else:  # .npz
                npz = np.load(
                    str(path),
                    allow_pickle=allow_pickle,
                    mmap_mode=mmap_mode,
                )
                arrays = {key: npz[key] for key in npz.files}
                data = arrays
                is_npz = True
            
            # 创建元数据
            metadata = DataMetadata(
                name=path.stem,
                source_path=str(path),
                file_size=path.stat().st_size,
                format="numpy",
                custom={
                    "is_npz": is_npz,
                    "num_arrays": len(arrays),
                    "array_names": list(arrays.keys()),
                    "shapes": {k: v.shape for k, v in arrays.items()},
                    "dtypes": {k: str(v.dtype) for k, v in arrays.items()},
                },
            )
            
            # 创建容器
            container = NumpyContainer(
                data=data,
                metadata=metadata,
                is_npz=is_npz,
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
        """验证 NumPy 文件"""
        try:
            path = Path(file_path)
            if not path.exists():
                return False
            
            # 检查文件头
            with open(path, "rb") as f:
                magic = f.read(6)
                # NumPy 文件以 \x93NUMPY 开头
                return magic == b"\x93NUMPY"
                
        except Exception:
            return False
    
    def get_metadata(self, file_path: Union[str, Path]) -> DataMetadata:
        """提取 NumPy 元数据"""
        try:
            path = Path(file_path)
            
            if path.suffix.lower() == ".npy":
                # 读取头部信息而不加载数据
                with open(path, "rb") as f:
                    # 跳过魔数
                    f.read(6)
                    # 读取版本
                    version = f.read(2)
                    # 读取头部长度
                    if version[0] == 1:
                        header_len = int.from_bytes(f.read(2), "little")
                    else:
                        header_len = int.from_bytes(f.read(4), "little")
                    # 读取头部
                    header = f.read(header_len).decode("latin1")
                    # 解析头部
                    header_dict = eval(header)
                
                return DataMetadata(
                    name=path.stem,
                    source_path=str(path),
                    file_size=path.stat().st_size,
                    format="numpy",
                    custom={
                        "shape": header_dict.get("shape"),
                        "dtype": str(header_dict.get("descr")),
                        "fortran_order": header_dict.get("fortran_order"),
                    },
                )
            else:
                # .npz 需要加载来获取结构
                with np.load(path) as npz:
                    array_info = {
                        key: {"shape": npz[key].shape, "dtype": str(npz[key].dtype)}
                        for key in npz.files
                    }
                
                return DataMetadata(
                    name=path.stem,
                    source_path=str(path),
                    file_size=path.stat().st_size,
                    format="numpy",
                    custom={
                        "is_npz": True,
                        "arrays": array_info,
                    },
                )
            
        except Exception:
            return DataMetadata(name=Path(file_path).stem)

