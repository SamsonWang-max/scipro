"""
基础图像操作
Basic Image Operations

提供裁剪、缩放、旋转、翻转、颜色空间转换等基础操作。
"""

from enum import Enum
from typing import Any, Dict, Optional, Tuple, Union

import numpy as np

from .base import ImageOperation, OperationMode, OperationError, register_operation


class ColorSpace(Enum):
    """颜色空间"""
    RGB = "RGB"
    BGR = "BGR"
    GRAY = "GRAY"
    HSV = "HSV"
    LAB = "LAB"
    LUV = "LUV"
    XYZ = "XYZ"
    YUV = "YUV"
    YCrCb = "YCrCb"
    CMYK = "CMYK"


class Interpolation(Enum):
    """插值方法"""
    NEAREST = 0
    LINEAR = 1
    CUBIC = 3
    LANCZOS = 4


class BasicImageOps:
    """
    基础图像操作类
    
    提供图像的基础变换和处理功能。
    """
    
    def __init__(self):
        """初始化基础操作"""
        pass
    
    # ==================== 几何变换 ====================
    
    @staticmethod
    def crop(
        image: np.ndarray,
        x: int,
        y: int,
        width: int,
        height: int,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        裁剪图像
        
        Args:
            image: 输入图像
            x: 起始 x 坐标
            y: 起始 y 坐标
            width: 宽度
            height: 高度
            mode: 操作模式
            
        Returns:
            裁剪后的图像
        """
        if mode == OperationMode.COPY:
            return image[y:y+height, x:x+width].copy()
        else:
            result = image[y:y+height, x:x+width]
            return result
    
    @staticmethod
    def resize(
        image: np.ndarray,
        size: Tuple[int, int],
        interpolation: Interpolation = Interpolation.LINEAR,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        缩放图像
        
        Args:
            image: 输入图像
            size: 目标尺寸 (width, height)
            interpolation: 插值方法
            mode: 操作模式
            
        Returns:
            缩放后的图像
        """
        import cv2
        
        width, height = size
        interp_map = {
            Interpolation.NEAREST: cv2.INTER_NEAREST,
            Interpolation.LINEAR: cv2.INTER_LINEAR,
            Interpolation.CUBIC: cv2.INTER_CUBIC,
            Interpolation.LANCZOS: cv2.INTER_LANCZOS4,
        }
        
        result = cv2.resize(image, (width, height), interpolation=interp_map[interpolation])
        
        if mode == OperationMode.COPY:
            return result.copy()
        return result
    
    @staticmethod
    def rotate(
        image: np.ndarray,
        angle: float,
        center: Optional[Tuple[int, int]] = None,
        scale: float = 1.0,
        interpolation: Interpolation = Interpolation.LINEAR,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        旋转图像
        
        Args:
            image: 输入图像
            angle: 旋转角度（度）
            center: 旋转中心 (x, y)，None 表示图像中心
            scale: 缩放因子
            interpolation: 插值方法
            mode: 操作模式
            
        Returns:
            旋转后的图像
        """
        import cv2
        
        h, w = image.shape[:2]
        if center is None:
            center = (w // 2, h // 2)
        
        interp_map = {
            Interpolation.NEAREST: cv2.INTER_NEAREST,
            Interpolation.LINEAR: cv2.INTER_LINEAR,
            Interpolation.CUBIC: cv2.INTER_CUBIC,
            Interpolation.LANCZOS: cv2.INTER_LANCZOS4,
        }
        
        M = cv2.getRotationMatrix2D(center, angle, scale)
        result = cv2.warpAffine(image, M, (w, h), flags=interp_map[interpolation])
        
        if mode == OperationMode.COPY:
            return result.copy()
        return result
    
    @staticmethod
    def flip(
        image: np.ndarray,
        direction: str = "horizontal",
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        翻转图像
        
        Args:
            image: 输入图像
            direction: 方向 ("horizontal", "vertical", "both")
            mode: 操作模式
            
        Returns:
            翻转后的图像
        """
        import cv2
        
        flip_map = {
            "horizontal": 1,
            "vertical": 0,
            "both": -1,
        }
        
        flip_code = flip_map.get(direction, 1)
        result = cv2.flip(image, flip_code)
        
        if mode == OperationMode.COPY:
            return result.copy()
        return result
    
    @staticmethod
    def pad(
        image: np.ndarray,
        padding: Union[int, Tuple[int, int, int, int]],
        mode: str = "constant",
        constant_value: Union[int, float] = 0,
    ) -> np.ndarray:
        """
        填充图像
        
        Args:
            image: 输入图像
            padding: 填充量 (top, bottom, left, right) 或统一值
            mode: 填充模式
            constant_value: 常数填充值
            
        Returns:
            填充后的图像
        """
        if isinstance(padding, int):
            pad_width = ((padding, padding), (padding, padding))
        else:
            top, bottom, left, right = padding
            pad_width = ((top, bottom), (left, right))
        
        if image.ndim == 3:
            pad_width = pad_width + ((0, 0),)
        
        return np.pad(image, pad_width, mode=mode, constant_values=constant_value)
    
    # ==================== 颜色空间转换 ====================
    
    @staticmethod
    def convert_color_space(
        image: np.ndarray,
        from_space: ColorSpace,
        to_space: ColorSpace,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        颜色空间转换
        
        Args:
            image: 输入图像
            from_space: 源颜色空间
            to_space: 目标颜色空间
            mode: 操作模式
            
        Returns:
            转换后的图像
        """
        import cv2
        
        if from_space == to_space:
            return image.copy() if mode == OperationMode.COPY else image
        
        # 转换码映射
        conversion_map = {
            (ColorSpace.RGB, ColorSpace.BGR): cv2.COLOR_RGB2BGR,
            (ColorSpace.BGR, ColorSpace.RGB): cv2.COLOR_BGR2RGB,
            (ColorSpace.RGB, ColorSpace.GRAY): cv2.COLOR_RGB2GRAY,
            (ColorSpace.BGR, ColorSpace.GRAY): cv2.COLOR_BGR2GRAY,
            (ColorSpace.RGB, ColorSpace.HSV): cv2.COLOR_RGB2HSV,
            (ColorSpace.BGR, ColorSpace.HSV): cv2.COLOR_BGR2HSV,
            (ColorSpace.HSV, ColorSpace.RGB): cv2.COLOR_HSV2RGB,
            (ColorSpace.HSV, ColorSpace.BGR): cv2.COLOR_HSV2BGR,
            (ColorSpace.RGB, ColorSpace.LAB): cv2.COLOR_RGB2LAB,
            (ColorSpace.BGR, ColorSpace.LAB): cv2.COLOR_BGR2LAB,
            (ColorSpace.LAB, ColorSpace.RGB): cv2.COLOR_LAB2RGB,
            (ColorSpace.LAB, ColorSpace.BGR): cv2.COLOR_LAB2BGR,
            (ColorSpace.RGB, ColorSpace.YUV): cv2.COLOR_RGB2YUV,
            (ColorSpace.BGR, ColorSpace.YUV): cv2.COLOR_BGR2YUV,
            (ColorSpace.YUV, ColorSpace.RGB): cv2.COLOR_YUV2RGB,
            (ColorSpace.YUV, ColorSpace.BGR): cv2.COLOR_YUV2BGR,
            (ColorSpace.BGR, ColorSpace.YCrCb): cv2.COLOR_BGR2YCrCb,
            (ColorSpace.YCrCb, ColorSpace.BGR): cv2.COLOR_YCrCb2BGR,
        }
        
        key = (from_space, to_space)
        
        if key in conversion_map:
            code = conversion_map[key]
            result = cv2.cvtColor(image, code)
        else:
            # 需要中间转换
            if from_space == ColorSpace.GRAY:
                # 灰度转 RGB 再转目标
                rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
                return BasicImageOps.convert_color_space(rgb, ColorSpace.RGB, to_space, mode)
            elif to_space == ColorSpace.GRAY:
                # 源转 RGB 再转灰度
                rgb = BasicImageOps.convert_color_space(image, from_space, ColorSpace.RGB, mode)
                result = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
            elif from_space == ColorSpace.CMYK:
                # CMYK 需要特殊处理
                raise OperationError("CMYK 转换需要特殊处理")
            else:
                # 通过 RGB 中转
                rgb = BasicImageOps.convert_color_space(image, from_space, ColorSpace.RGB, mode)
                result = BasicImageOps.convert_color_space(rgb, ColorSpace.RGB, to_space, mode)
        
        if mode == OperationMode.COPY:
            return result.copy()
        return result
    
    # ==================== 通道操作 ====================
    
    @staticmethod
    def split_channels(image: np.ndarray) -> Tuple[np.ndarray, ...]:
        """
        分离通道
        
        Args:
            image: 输入图像
            
        Returns:
            通道元组
        """
        if image.ndim == 2:
            return (image,)
        return tuple(np.split(image, image.shape[-1], axis=-1))
    
    @staticmethod
    def merge_channels(channels: Tuple[np.ndarray, ...]) -> np.ndarray:
        """
        合并通道
        
        Args:
            channels: 通道元组
            
        Returns:
            合并后的图像
        """
        return np.stack(channels, axis=-1)
    
    # ==================== 位深度转换 ====================
    
    @staticmethod
    def convert_bit_depth(
        image: np.ndarray,
        target_dtype: type,
        normalize: bool = True,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        转换位深度
        
        Args:
            image: 输入图像
            target_dtype: 目标数据类型
            normalize: 是否归一化到目标范围
            mode: 操作模式
            
        Returns:
            转换后的图像
        """
        if image.dtype == target_dtype:
            return image.copy() if mode == OperationMode.COPY else image
        
        if normalize:
            # 归一化到 [0, 1] 再缩放到目标范围
            if image.dtype in (np.uint8, np.uint16):
                image_norm = image.astype(np.float32) / np.iinfo(image.dtype).max
            else:
                image_norm = image.astype(np.float32)
            
            if target_dtype in (np.uint8, np.uint16):
                max_val = np.iinfo(target_dtype).max
                result = (image_norm * max_val).astype(target_dtype)
            else:
                result = image_norm.astype(target_dtype)
        else:
            result = image.astype(target_dtype)
        
        if mode == OperationMode.COPY:
            return result.copy()
        return result
    
    # ==================== 直方图均衡化 ====================
    
    @staticmethod
    def equalize_histogram(
        image: np.ndarray,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        直方图均衡化
        
        Args:
            image: 输入图像
            mode: 操作模式
            
        Returns:
            均衡化后的图像
        """
        import cv2
        
        if image.ndim == 2:
            result = cv2.equalizeHist(image)
        else:
            # 多通道分别处理
            channels = cv2.split(image)
            eq_channels = [cv2.equalizeHist(ch) for ch in channels]
            result = cv2.merge(eq_channels)
        
        if mode == OperationMode.COPY:
            return result.copy()
        return result
    
    @staticmethod
    def clahe(
        image: np.ndarray,
        clip_limit: float = 2.0,
        tile_grid_size: Tuple[int, int] = (8, 8),
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        自适应直方图均衡化 (CLAHE)
        
        Args:
            image: 输入图像
            clip_limit: 对比度限制
            tile_grid_size: 网格大小
            mode: 操作模式
            
        Returns:
            处理后的图像
        """
        import cv2
        
        clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=tile_grid_size)
        
        if image.ndim == 2:
            result = clahe.apply(image)
        else:
            channels = cv2.split(image)
            eq_channels = [clahe.apply(ch) for ch in channels]
            result = cv2.merge(eq_channels)
        
        if mode == OperationMode.COPY:
            return result.copy()
        return result
    
    # ==================== 伽马校正 ====================
    
    @staticmethod
    def gamma_correction(
        image: np.ndarray,
        gamma: float = 1.0,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        伽马校正
        
        Args:
            image: 输入图像
            gamma: 伽马值
            mode: 操作模式
            
        Returns:
            校正后的图像
        """
        # 归一化到 [0, 1]
        if image.dtype == np.uint8:
            image_norm = image.astype(np.float32) / 255.0
        elif image.dtype == np.uint16:
            image_norm = image.astype(np.float32) / 65535.0
        else:
            image_norm = image.astype(np.float32)
            if image_norm.max() > 1.0:
                image_norm = image_norm / image_norm.max()
        
        # 应用伽马校正
        corrected = np.power(image_norm, gamma)
        
        # 转换回原始范围
        if image.dtype == np.uint8:
            result = (corrected * 255.0).clip(0, 255).astype(np.uint8)
        elif image.dtype == np.uint16:
            result = (corrected * 65535.0).clip(0, 65535).astype(np.uint16)
        else:
            result = corrected.astype(image.dtype)
        
        if mode == OperationMode.COPY:
            return result.copy()
        return result
    
    # ==================== 图像信息 ====================
    
    @staticmethod
    def get_image_info(image: np.ndarray) -> Dict[str, Any]:
        """
        获取图像信息
        
        Args:
            image: 输入图像
            
        Returns:
            信息字典
        """
        return {
            "shape": image.shape,
            "dtype": str(image.dtype),
            "size": image.size,
            "min": float(np.min(image)),
            "max": float(np.max(image)),
            "mean": float(np.mean(image)),
            "std": float(np.std(image)),
            "memory_bytes": image.nbytes,
        }

