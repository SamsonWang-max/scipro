"""
HDF5 加载器
HDF5 Loader

支持 HDF5/H5 科学数据格式。
"""

import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import numpy as np

from .base import BaseLoader, LoadResult, LoaderError
from ..models.base import DataContainer, DataMetadata, DataType


class HDF5Container(DataContainer):
    """
    HDF5 数据容器
    
    可以包含多个数据集的层级结构。
    """
    
    def __init__(
        self,
        data: Optional[Dict[str, np.ndarray]] = None,
        metadata: Optional[DataMetadata] = None,
        structure: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(data=data, metadata=metadata, data_type=DataType.GENERIC)
        self._structure = structure or {}
        self._datasets = data or {}
    
    @property
    def shape(self):
        return (len(self._datasets),)
    
    @property
    def dtype(self):
        return np.dtype(object)
    
    @property
    def size_bytes(self) -> int:
        total = 0
        for arr in self._datasets.values():
            if isinstance(arr, np.ndarray):
                total += arr.nbytes
        return total
    
    @property
    def datasets(self) -> Dict[str, np.ndarray]:
        """获取所有数据集"""
        return self._datasets
    
    @property
    def structure(self) -> Dict[str, Any]:
        """获取文件结构"""
        return self._structure
    
    def get_dataset(self, name: str) -> Optional[np.ndarray]:
        """获取指定数据集"""
        return self._datasets.get(name)
    
    def list_datasets(self) -> List[str]:
        """列出所有数据集名称"""
        return list(self._datasets.keys())
    
    def validate(self) -> bool:
        return len(self._datasets) > 0
    
    def to_numpy(self) -> np.ndarray:
        # 返回第一个数据集
        if self._datasets:
            return list(self._datasets.values())[0].copy()
        return np.array([])
    
    def copy(self) -> "HDF5Container":
        new_datasets = {k: v.copy() for k, v in self._datasets.items()}
        return HDF5Container(
            data=new_datasets,
            metadata=DataMetadata(**self._metadata.to_dict()),
            structure=self._structure.copy(),
        )
    
    def get_summary(self) -> Dict[str, Any]:
        return {
            "type": "HDF5Container",
            "name": self.name,
            "num_datasets": len(self._datasets),
            "datasets": self.list_datasets()[:10],
            "memory": f"{self.size_bytes / 1024 / 1024:.2f} MB",
        }


class HDF5Loader(BaseLoader):
    """
    HDF5 加载器
    
    支持:
        - .h5
        - .hdf5
        - .hdf
    
    Examples:
        >>> loader = HDF5Loader()
        >>> result = loader.load("data.h5")
        >>> 
        >>> # 只加载特定数据集
        >>> result = loader.load("data.h5", datasets=["images", "labels"])
    """
    
    @property
    def supported_extensions(self) -> List[str]:
        return ["h5", "hdf5", "hdf"]
    
    def load(
        self,
        file_path: Union[str, Path],
        datasets: Optional[List[str]] = None,
        load_all: bool = True,
        **kwargs
    ) -> LoadResult:
        """
        加载 HDF5 文件
        
        Args:
            file_path: 文件路径
            datasets: 要加载的数据集名称列表
            load_all: 是否加载所有数据集
            **kwargs: 额外参数
            
        Returns:
            加载结果
        """
        start_time = time.time()
        
        try:
            path = self._check_file(file_path)
            
            try:
                import h5py
            except ImportError:
                raise LoaderError("加载 HDF5 文件需要安装 h5py: pip install h5py")
            
            loaded_datasets = {}
            structure = {}
            
            with h5py.File(path, "r") as f:
                # 获取文件结构
                structure = self._get_structure(f)
                
                # 确定要加载的数据集
                if datasets:
                    keys_to_load = datasets
                elif load_all:
                    keys_to_load = self._get_all_datasets(f)
                else:
                    keys_to_load = []
                
                # 加载数据集
                for key in keys_to_load:
                    try:
                        item = f[key]
                        if isinstance(item, h5py.Dataset):
                            loaded_datasets[key] = item[:]
                    except Exception:
                        pass
            
            # 创建元数据
            metadata = DataMetadata(
                name=path.stem,
                source_path=str(path),
                file_size=path.stat().st_size,
                format="hdf5",
                custom={
                    "num_datasets": len(loaded_datasets),
                    "structure": structure,
                },
            )
            
            # 创建容器
            container = HDF5Container(
                data=loaded_datasets,
                metadata=metadata,
                structure=structure,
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
        """验证 HDF5 文件"""
        try:
            import h5py
            
            path = Path(file_path)
            if not path.exists():
                return False
            
            with h5py.File(path, "r"):
                return True
                
        except Exception:
            return False
    
    def get_metadata(self, file_path: Union[str, Path]) -> DataMetadata:
        """提取 HDF5 元数据"""
        try:
            import h5py
            
            path = Path(file_path)
            
            with h5py.File(path, "r") as f:
                structure = self._get_structure(f)
                dataset_count = len(self._get_all_datasets(f))
            
            return DataMetadata(
                name=path.stem,
                source_path=str(path),
                file_size=path.stat().st_size,
                format="hdf5",
                custom={
                    "num_datasets": dataset_count,
                    "structure": structure,
                },
            )
            
        except Exception:
            return DataMetadata(name=Path(file_path).stem)
    
    def _get_structure(self, f, prefix: str = "") -> Dict[str, Any]:
        """递归获取 HDF5 文件结构"""
        import h5py
        
        structure = {}
        
        for key in f.keys():
            full_path = f"{prefix}/{key}" if prefix else key
            item = f[key]
            
            if isinstance(item, h5py.Group):
                structure[key] = {
                    "type": "group",
                    "children": self._get_structure(item, full_path),
                }
            elif isinstance(item, h5py.Dataset):
                structure[key] = {
                    "type": "dataset",
                    "shape": item.shape,
                    "dtype": str(item.dtype),
                }
        
        return structure
    
    def _get_all_datasets(self, f, prefix: str = "") -> List[str]:
        """获取所有数据集路径"""
        import h5py
        
        datasets = []
        
        for key in f.keys():
            full_path = f"{prefix}/{key}" if prefix else key
            item = f[key]
            
            if isinstance(item, h5py.Group):
                datasets.extend(self._get_all_datasets(item, full_path))
            elif isinstance(item, h5py.Dataset):
                datasets.append(full_path)
        
        return datasets

