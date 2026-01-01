"""
文件服务
File Service

处理文件的读取、写入和格式转换
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import json

import numpy as np
import pandas as pd
import h5py

from src.utils.logger import get_logger, LoggerMixin
from src.models.project import Project
from src.models.dataset import Dataset

logger = get_logger(__name__)


class FileService(LoggerMixin):
    """
    文件服务
    
    提供文件操作的统一接口
    """
    
    # 支持的数据文件格式
    DATA_FORMATS = {
        ".csv": "CSV 文件",
        ".xlsx": "Excel 文件",
        ".xls": "Excel 文件 (旧版)",
        ".json": "JSON 文件",
        ".h5": "HDF5 文件",
        ".hdf5": "HDF5 文件",
        ".npy": "NumPy 数组",
        ".npz": "NumPy 压缩数组",
        ".mat": "MATLAB 文件",
        ".nc": "NetCDF 文件",
    }
    
    # 支持的图像格式
    IMAGE_FORMATS = {
        ".png": "PNG 图像",
        ".jpg": "JPEG 图像",
        ".jpeg": "JPEG 图像",
        ".tiff": "TIFF 图像",
        ".tif": "TIFF 图像",
        ".bmp": "BMP 图像",
        ".gif": "GIF 图像",
        ".webp": "WebP 图像",
    }
    
    # 项目文件格式
    PROJECT_EXTENSION = ".svp"
    
    def __init__(self):
        """初始化文件服务"""
        self._recent_files: List[Path] = []
        self._max_recent = 10
        
    def load_data(self, file_path: Union[str, Path]) -> Dataset:
        """
        加载数据文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            数据集对象
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")
            
        extension = file_path.suffix.lower()
        
        self.logger.info(f"加载数据文件: {file_path}")
        
        if extension == ".csv":
            data = self._load_csv(file_path)
        elif extension in [".xlsx", ".xls"]:
            data = self._load_excel(file_path)
        elif extension == ".json":
            data = self._load_json(file_path)
        elif extension in [".h5", ".hdf5"]:
            data = self._load_hdf5(file_path)
        elif extension == ".npy":
            data = self._load_numpy(file_path)
        elif extension == ".npz":
            data = self._load_numpy_compressed(file_path)
        else:
            raise ValueError(f"不支持的文件格式: {extension}")
            
        dataset = Dataset(data, name=file_path.stem, source_path=file_path)
        
        self._add_recent_file(file_path)
        
        return dataset
        
    def save_data(
        self,
        data: Union[pd.DataFrame, np.ndarray, Dict],
        file_path: Union[str, Path],
        **kwargs
    ) -> None:
        """
        保存数据到文件
        
        Args:
            data: 数据
            file_path: 文件路径
            **kwargs: 额外参数
        """
        file_path = Path(file_path)
        extension = file_path.suffix.lower()
        
        self.logger.info(f"保存数据文件: {file_path}")
        
        if extension == ".csv":
            self._save_csv(data, file_path, **kwargs)
        elif extension in [".xlsx", ".xls"]:
            self._save_excel(data, file_path, **kwargs)
        elif extension == ".json":
            self._save_json(data, file_path, **kwargs)
        elif extension in [".h5", ".hdf5"]:
            self._save_hdf5(data, file_path, **kwargs)
        elif extension == ".npy":
            self._save_numpy(data, file_path)
        else:
            raise ValueError(f"不支持的文件格式: {extension}")
            
    def load_project(self, file_path: Union[str, Path]) -> Project:
        """
        加载项目文件
        
        Args:
            file_path: 项目文件路径
            
        Returns:
            项目对象
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"项目文件不存在: {file_path}")
            
        self.logger.info(f"加载项目: {file_path}")
        
        project = Project.load(file_path)
        self._add_recent_file(file_path)
        
        return project
        
    def save_project(self, project: Project, file_path: Optional[Path] = None) -> None:
        """
        保存项目
        
        Args:
            project: 项目对象
            file_path: 保存路径
        """
        save_path = file_path or project.file_path
        
        if not save_path:
            raise ValueError("未指定保存路径")
            
        self.logger.info(f"保存项目: {save_path}")
        
        project.save(save_path)
        
    def load_image(self, file_path: Union[str, Path]) -> np.ndarray:
        """
        加载图像文件
        
        Args:
            file_path: 图像文件路径
            
        Returns:
            图像数组
        """
        from PIL import Image
        
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"图像文件不存在: {file_path}")
            
        self.logger.info(f"加载图像: {file_path}")
        
        image = Image.open(file_path)
        return np.array(image)
        
    def save_image(
        self,
        image: np.ndarray,
        file_path: Union[str, Path],
        **kwargs
    ) -> None:
        """
        保存图像
        
        Args:
            image: 图像数组
            file_path: 保存路径
            **kwargs: 额外参数（如 quality, dpi 等）
        """
        from PIL import Image
        
        file_path = Path(file_path)
        
        self.logger.info(f"保存图像: {file_path}")
        
        img = Image.fromarray(image)
        img.save(file_path, **kwargs)
        
    # 内部加载方法
    
    def _load_csv(self, path: Path) -> pd.DataFrame:
        """加载 CSV"""
        return pd.read_csv(path)
        
    def _load_excel(self, path: Path) -> pd.DataFrame:
        """加载 Excel"""
        return pd.read_excel(path)
        
    def _load_json(self, path: Path) -> Dict:
        """加载 JSON"""
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
            
    def _load_hdf5(self, path: Path) -> Dict[str, np.ndarray]:
        """加载 HDF5"""
        data = {}
        with h5py.File(path, "r") as f:
            for key in f.keys():
                data[key] = f[key][:]
        return data
        
    def _load_numpy(self, path: Path) -> np.ndarray:
        """加载 NumPy"""
        return np.load(path)
        
    def _load_numpy_compressed(self, path: Path) -> Dict[str, np.ndarray]:
        """加载压缩的 NumPy"""
        with np.load(path) as data:
            return {key: data[key] for key in data.files}
            
    # 内部保存方法
    
    def _save_csv(self, data: pd.DataFrame, path: Path, **kwargs) -> None:
        """保存 CSV"""
        if not isinstance(data, pd.DataFrame):
            data = pd.DataFrame(data)
        data.to_csv(path, index=kwargs.get("index", False))
        
    def _save_excel(self, data: pd.DataFrame, path: Path, **kwargs) -> None:
        """保存 Excel"""
        if not isinstance(data, pd.DataFrame):
            data = pd.DataFrame(data)
        data.to_excel(path, index=kwargs.get("index", False))
        
    def _save_json(self, data: Dict, path: Path, **kwargs) -> None:
        """保存 JSON"""
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            
    def _save_hdf5(self, data: Dict[str, np.ndarray], path: Path, **kwargs) -> None:
        """保存 HDF5"""
        with h5py.File(path, "w") as f:
            for key, value in data.items():
                f.create_dataset(key, data=value)
                
    def _save_numpy(self, data: np.ndarray, path: Path) -> None:
        """保存 NumPy"""
        np.save(path, data)
        
    # 最近文件管理
    
    def _add_recent_file(self, path: Path) -> None:
        """添加到最近文件列表"""
        if path in self._recent_files:
            self._recent_files.remove(path)
        self._recent_files.insert(0, path)
        self._recent_files = self._recent_files[:self._max_recent]
        
    @property
    def recent_files(self) -> List[Path]:
        """获取最近文件列表"""
        return self._recent_files.copy()
        
    def clear_recent_files(self) -> None:
        """清除最近文件列表"""
        self._recent_files.clear()
        
    @staticmethod
    def get_data_file_filter() -> str:
        """获取数据文件过滤器字符串"""
        filters = []
        for ext, desc in FileService.DATA_FORMATS.items():
            filters.append(f"{desc} (*{ext})")
        filters.append("所有文件 (*.*)")
        return ";;".join(filters)
        
    @staticmethod
    def get_image_file_filter() -> str:
        """获取图像文件过滤器字符串"""
        filters = []
        for ext, desc in FileService.IMAGE_FORMATS.items():
            filters.append(f"{desc} (*{ext})")
        filters.append("所有文件 (*.*)")
        return ";;".join(filters)

