"""
图像处理引擎模块
Image Processing Engine Module

提供完整的图像处理、分析、合成功能。
"""

from .base import ImageOperation, OperationHistory, OperationRegistry, OperationError
from .basic_ops import BasicImageOps
from .enhancement import ImageEnhancer
from .analysis import ImageAnalyzer
from .diff_ops import ImageDiffOps
from .composite import ImageCompositor
from .batch_processor import BatchImageProcessor

__all__ = [
    # Base
    "ImageOperation",
    "OperationHistory",
    "OperationRegistry",
    "OperationError",
    # Operations
    "BasicImageOps",
    "ImageEnhancer",
    "ImageAnalyzer",
    "ImageDiffOps",
    "ImageCompositor",
    "BatchImageProcessor",
]

