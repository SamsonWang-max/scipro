"""
数据加载器模块
Data Loaders Module

提供各种数据格式的加载器。
"""

from .base import BaseLoader, LoaderRegistry, LoadResult, LoaderError
from .image_loader import ImageLoader
from .nifti_loader import NiftiLoader
from .dicom_loader import DicomLoader
from .hdf5_loader import HDF5Loader
from .mat_loader import MatLoader
from .numpy_loader import NumpyLoader
from .table_loader import TableLoader
from .tensor_loader import TensorLoader

__all__ = [
    # Base
    "BaseLoader",
    "LoaderRegistry",
    "LoadResult",
    "LoaderError",
    # Loaders
    "ImageLoader",
    "NiftiLoader",
    "DicomLoader",
    "HDF5Loader",
    "MatLoader",
    "NumpyLoader",
    "TableLoader",
    "TensorLoader",
]

