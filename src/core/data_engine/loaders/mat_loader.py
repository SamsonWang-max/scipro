"""
MATLAB 加载器
MAT Loader

支持 MATLAB .mat 文件格式。
"""

import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import numpy as np

from .base import BaseLoader, LoadResult, LoaderError
from ..models.base import DataContainer, DataMetadata, DataType


class MatContainer(DataContainer):
    """MATLAB 数据容器"""
    
    def __init__(
        self,
        data: Optional[Dict[str, Any]] = None,
        metadata: Optional[DataMetadata] = None,
    ):
        super().__init__(data=data, metadata=metadata, data_type=DataType.GENERIC)
        self._variables = data or {}
    
    @property
    def shape(self):
        return (len(self._variables),)
    
    @property
    def dtype(self):
        return np.dtype(object)
    
    @property
    def size_bytes(self) -> int:
        total = 0
        for value in self._variables.values():
            if isinstance(value, np.ndarray):
                total += value.nbytes
        return total
    
    @property
    def variables(self) -> Dict[str, Any]:
        """获取所有变量"""
        return self._variables
    
    def get_variable(self, name: str) -> Optional[Any]:
        """获取指定变量"""
        return self._variables.get(name)
    
    def list_variables(self) -> List[str]:
        """列出所有变量名"""
        return [k for k in self._variables.keys() if not k.startswith("_")]
    
    def validate(self) -> bool:
        return len(self._variables) > 0
    
    def to_numpy(self) -> np.ndarray:
        for value in self._variables.values():
            if isinstance(value, np.ndarray):
                return value.copy()
        return np.array([])
    
    def copy(self) -> "MatContainer":
        import copy
        return MatContainer(
            data=copy.deepcopy(self._variables),
            metadata=DataMetadata(**self._metadata.to_dict()),
        )
    
    def get_summary(self) -> Dict[str, Any]:
        return {
            "type": "MatContainer",
            "name": self.name,
            "num_variables": len(self.list_variables()),
            "variables": self.list_variables()[:10],
            "memory": f"{self.size_bytes / 1024 / 1024:.2f} MB",
        }


class MatLoader(BaseLoader):
    """
    MATLAB 加载器
    
    支持:
        - .mat (v4, v6, v7, v7.3)
    
    Examples:
        >>> loader = MatLoader()
        >>> result = loader.load("data.mat")
        >>> if result.success:
        ...     container = result.data
        ...     print(container.list_variables())
    """
    
    @property
    def supported_extensions(self) -> List[str]:
        return ["mat"]
    
    def load(
        self,
        file_path: Union[str, Path],
        variables: Optional[List[str]] = None,
        squeeze: bool = True,
        **kwargs
    ) -> LoadResult:
        """
        加载 MATLAB 文件
        
        Args:
            file_path: 文件路径
            variables: 要加载的变量列表
            squeeze: 是否压缩单维度
            **kwargs: 额外参数
            
        Returns:
            加载结果
        """
        start_time = time.time()
        
        try:
            path = self._check_file(file_path)
            
            # 尝试使用 scipy.io
            try:
                from scipy.io import loadmat
                mat_data = loadmat(str(path), squeeze_me=squeeze, variable_names=variables)
            except NotImplementedError:
                # v7.3 格式需要 h5py
                mat_data = self._load_v73(path, variables)
            
            # 过滤内部变量
            filtered_data = {
                k: v for k, v in mat_data.items()
                if not k.startswith("__")
            }
            
            # 创建元数据
            metadata = DataMetadata(
                name=path.stem,
                source_path=str(path),
                file_size=path.stat().st_size,
                format="matlab",
                custom={
                    "num_variables": len(filtered_data),
                    "variable_names": list(filtered_data.keys()),
                },
            )
            
            # 创建容器
            container = MatContainer(
                data=filtered_data,
                metadata=metadata,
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
        """验证 MATLAB 文件"""
        try:
            path = Path(file_path)
            if not path.exists():
                return False
            
            # 检查文件头
            with open(path, "rb") as f:
                header = f.read(116)
                # MATLAB 文件以 "MATLAB" 开头
                return b"MATLAB" in header
                
        except Exception:
            return False
    
    def get_metadata(self, file_path: Union[str, Path]) -> DataMetadata:
        """提取 MATLAB 元数据"""
        try:
            from scipy.io import whosmat
            
            path = Path(file_path)
            variables = whosmat(str(path))
            
            var_info = {
                name: {"shape": shape, "dtype": dtype}
                for name, shape, dtype in variables
            }
            
            return DataMetadata(
                name=path.stem,
                source_path=str(path),
                file_size=path.stat().st_size,
                format="matlab",
                custom={
                    "num_variables": len(variables),
                    "variables": var_info,
                },
            )
            
        except Exception:
            return DataMetadata(name=Path(file_path).stem)
    
    def _load_v73(
        self,
        path: Path,
        variables: Optional[List[str]],
    ) -> Dict[str, Any]:
        """加载 v7.3 格式（HDF5 based）"""
        try:
            import h5py
        except ImportError:
            raise LoaderError("加载 MATLAB v7.3 文件需要 h5py: pip install h5py")
        
        data = {}
        
        with h5py.File(path, "r") as f:
            keys = variables if variables else list(f.keys())
            
            for key in keys:
                if key.startswith("#"):
                    continue
                    
                try:
                    item = f[key]
                    if isinstance(item, h5py.Dataset):
                        data[key] = item[:]
                except Exception:
                    pass
        
        return data

