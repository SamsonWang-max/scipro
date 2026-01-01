"""
图像数据模型
Image Data Model

支持多通道、多帧图像数据的存储和操作。
"""

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np

from .base import DataContainer, DataMetadata, DataType, DataValidationError


class ColorSpace(Enum):
    """颜色空间枚举"""
    GRAYSCALE = auto()
    RGB = auto()
    RGBA = auto()
    BGR = auto()
    BGRA = auto()
    HSV = auto()
    HSL = auto()
    LAB = auto()
    YUV = auto()
    CMYK = auto()


class ImageFormat(Enum):
    """图像格式枚举"""
    PNG = "png"
    JPEG = "jpeg"
    TIFF = "tiff"
    BMP = "bmp"
    WEBP = "webp"
    EXR = "exr"
    HDR = "hdr"


@dataclass
class ImageChannel:
    """
    图像通道信息
    
    Attributes:
        name: 通道名称
        index: 通道索引
        min_value: 最小值
        max_value: 最大值
        mean_value: 平均值
        std_value: 标准差
    """
    name: str
    index: int
    min_value: float = 0.0
    max_value: float = 1.0
    mean_value: float = 0.0
    std_value: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "index": self.index,
            "min_value": self.min_value,
            "max_value": self.max_value,
            "mean_value": self.mean_value,
            "std_value": self.std_value,
        }


@dataclass
class ImageFrame:
    """
    图像帧信息（用于多帧图像）
    
    Attributes:
        index: 帧索引
        timestamp: 时间戳（毫秒）
        duration: 持续时间（毫秒）
        metadata: 帧元数据
    """
    index: int
    timestamp: float = 0.0
    duration: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "duration": self.duration,
            "metadata": self.metadata,
        }


@dataclass
class ImageMetadata(DataMetadata):
    """
    图像特定元数据
    
    扩展基础元数据，添加图像特有属性。
    """
    width: int = 0
    height: int = 0
    channels: int = 1
    bit_depth: int = 8
    color_space: ColorSpace = ColorSpace.RGB
    image_format: Optional[ImageFormat] = None
    dpi: Tuple[float, float] = (72.0, 72.0)
    is_animated: bool = False
    frame_count: int = 1
    has_alpha: bool = False
    compression: Optional[str] = None
    exif: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        base_dict = super().to_dict()
        base_dict.update({
            "width": self.width,
            "height": self.height,
            "channels": self.channels,
            "bit_depth": self.bit_depth,
            "color_space": self.color_space.name,
            "image_format": self.image_format.value if self.image_format else None,
            "dpi": self.dpi,
            "is_animated": self.is_animated,
            "frame_count": self.frame_count,
            "has_alpha": self.has_alpha,
            "compression": self.compression,
            "exif": self.exif,
        })
        return base_dict


class ImageData(DataContainer):
    """
    图像数据容器
    
    支持多通道、多帧图像数据的存储和操作。
    
    数据格式:
        - 单帧图像: (H, W) 或 (H, W, C)
        - 多帧图像: (N, H, W) 或 (N, H, W, C)
        
    其中 N=帧数, H=高度, W=宽度, C=通道数
    
    Examples:
        >>> # 创建灰度图像
        >>> img = ImageData(np.zeros((512, 512), dtype=np.uint8))
        >>> 
        >>> # 创建 RGB 图像
        >>> img = ImageData(np.zeros((512, 512, 3), dtype=np.uint8))
        >>> 
        >>> # 创建多帧图像
        >>> img = ImageData(np.zeros((10, 512, 512, 3), dtype=np.uint8))
    """
    
    def __init__(
        self,
        data: Optional[np.ndarray] = None,
        metadata: Optional[ImageMetadata] = None,
        color_space: ColorSpace = ColorSpace.RGB,
    ):
        """
        初始化图像数据
        
        Args:
            data: 图像数组，形状为 (H, W), (H, W, C), (N, H, W) 或 (N, H, W, C)
            metadata: 图像元数据
            color_space: 颜色空间
        """
        super().__init__(
            data=data,
            metadata=metadata or ImageMetadata(),
            data_type=DataType.IMAGE,
        )
        
        self._color_space = color_space
        self._channels_info: List[ImageChannel] = []
        self._frames_info: List[ImageFrame] = []
        
        if data is not None:
            self._init_from_data(data)
    
    def _init_from_data(self, data: np.ndarray) -> None:
        """从数据初始化元信息"""
        # 确定维度
        ndim = data.ndim
        
        if ndim == 2:
            # (H, W) - 单帧灰度图
            height, width = data.shape
            num_frames, num_channels = 1, 1
        elif ndim == 3:
            if data.shape[2] <= 4:
                # (H, W, C) - 单帧多通道图
                height, width, num_channels = data.shape
                num_frames = 1
            else:
                # (N, H, W) - 多帧灰度图
                num_frames, height, width = data.shape
                num_channels = 1
        elif ndim == 4:
            # (N, H, W, C) - 多帧多通道图
            num_frames, height, width, num_channels = data.shape
        else:
            raise DataValidationError(f"不支持的图像维度: {ndim}")
        
        # 更新元数据
        if isinstance(self._metadata, ImageMetadata):
            self._metadata.width = width
            self._metadata.height = height
            self._metadata.channels = num_channels
            self._metadata.frame_count = num_frames
            self._metadata.is_animated = num_frames > 1
            self._metadata.bit_depth = data.dtype.itemsize * 8
            self._metadata.has_alpha = num_channels == 4
            self._metadata.color_space = (
                ColorSpace.GRAYSCALE if num_channels == 1 else self._color_space
            )
        
        # 初始化通道信息
        self._init_channels_info(data, num_channels)
        
        # 初始化帧信息
        self._init_frames_info(num_frames)
    
    def _init_channels_info(self, data: np.ndarray, num_channels: int) -> None:
        """初始化通道信息"""
        channel_names = self._get_channel_names(num_channels)
        
        self._channels_info = []
        
        for i in range(num_channels):
            if data.ndim == 2:
                channel_data = data
            elif data.ndim == 3:
                if data.shape[2] <= 4:
                    channel_data = data[:, :, i]
                else:
                    channel_data = data[..., np.newaxis] if i == 0 else None
            elif data.ndim == 4:
                channel_data = data[..., i]
            else:
                channel_data = None
            
            if channel_data is not None:
                self._channels_info.append(ImageChannel(
                    name=channel_names[i],
                    index=i,
                    min_value=float(np.min(channel_data)),
                    max_value=float(np.max(channel_data)),
                    mean_value=float(np.mean(channel_data)),
                    std_value=float(np.std(channel_data)),
                ))
    
    def _init_frames_info(self, num_frames: int) -> None:
        """初始化帧信息"""
        self._frames_info = [
            ImageFrame(index=i) for i in range(num_frames)
        ]
    
    def _get_channel_names(self, num_channels: int) -> List[str]:
        """获取通道名称"""
        if self._color_space == ColorSpace.GRAYSCALE:
            return ["Gray"]
        elif self._color_space == ColorSpace.RGB:
            return ["Red", "Green", "Blue", "Alpha"][:num_channels]
        elif self._color_space == ColorSpace.BGR:
            return ["Blue", "Green", "Red", "Alpha"][:num_channels]
        elif self._color_space == ColorSpace.RGBA:
            return ["Red", "Green", "Blue", "Alpha"][:num_channels]
        elif self._color_space == ColorSpace.HSV:
            return ["Hue", "Saturation", "Value"][:num_channels]
        elif self._color_space == ColorSpace.LAB:
            return ["L", "a", "b"][:num_channels]
        else:
            return [f"Channel_{i}" for i in range(num_channels)]
    
    # ==================== 属性 ====================
    
    @property
    def shape(self) -> Tuple[int, ...]:
        """获取图像形状"""
        if self._data is None:
            return (0,)
        return self._data.shape
    
    @property
    def dtype(self) -> np.dtype:
        """获取数据类型"""
        if self._data is None:
            return np.dtype(np.uint8)
        return self._data.dtype
    
    @property
    def size_bytes(self) -> int:
        """获取内存占用"""
        if self._data is None:
            return 0
        return self._data.nbytes
    
    @property
    def width(self) -> int:
        """获取图像宽度"""
        if isinstance(self._metadata, ImageMetadata):
            return self._metadata.width
        return 0
    
    @property
    def height(self) -> int:
        """获取图像高度"""
        if isinstance(self._metadata, ImageMetadata):
            return self._metadata.height
        return 0
    
    @property
    def num_channels(self) -> int:
        """获取通道数"""
        if isinstance(self._metadata, ImageMetadata):
            return self._metadata.channels
        return 1
    
    @property
    def num_frames(self) -> int:
        """获取帧数"""
        if isinstance(self._metadata, ImageMetadata):
            return self._metadata.frame_count
        return 1
    
    @property
    def is_animated(self) -> bool:
        """是否为动画图像"""
        return self.num_frames > 1
    
    @property
    def color_space(self) -> ColorSpace:
        """获取颜色空间"""
        return self._color_space
    
    @property
    def channels_info(self) -> List[ImageChannel]:
        """获取通道信息"""
        return self._channels_info
    
    @property
    def frames_info(self) -> List[ImageFrame]:
        """获取帧信息"""
        return self._frames_info
    
    # ==================== 实现抽象方法 ====================
    
    def validate(self) -> bool:
        """验证图像数据"""
        if self._data is None:
            return False
        
        if not isinstance(self._data, np.ndarray):
            return False
        
        if self._data.ndim not in (2, 3, 4):
            return False
        
        if self._data.size == 0:
            return False
        
        return True
    
    def to_numpy(self) -> np.ndarray:
        """转换为 NumPy 数组"""
        if self._data is None:
            raise DataValidationError("图像数据未加载")
        return self._data.copy()
    
    def copy(self) -> "ImageData":
        """创建深拷贝"""
        new_data = self._data.copy() if self._data is not None else None
        new_metadata = ImageMetadata(**self._metadata.to_dict()) if isinstance(self._metadata, ImageMetadata) else None
        
        new_image = ImageData(
            data=new_data,
            metadata=new_metadata,
            color_space=self._color_space,
        )
        new_image._channels_info = [
            ImageChannel(**ch.to_dict()) for ch in self._channels_info
        ]
        new_image._frames_info = [
            ImageFrame(**fr.to_dict()) for fr in self._frames_info
        ]
        
        return new_image
    
    def get_summary(self) -> Dict[str, Any]:
        """获取图像摘要"""
        return {
            "type": "ImageData",
            "name": self.name,
            "size": f"{self.width}x{self.height}",
            "channels": self.num_channels,
            "frames": self.num_frames,
            "dtype": str(self.dtype),
            "color_space": self._color_space.name,
            "memory": f"{self.size_bytes / 1024 / 1024:.2f} MB",
        }
    
    # ==================== 图像操作方法 ====================
    
    def get_frame(self, index: int) -> np.ndarray:
        """
        获取指定帧
        
        Args:
            index: 帧索引
            
        Returns:
            帧数据数组
        """
        if self._data is None:
            raise DataValidationError("图像数据未加载")
        
        if not 0 <= index < self.num_frames:
            raise IndexError(f"帧索引超出范围: {index}")
        
        if self.num_frames == 1:
            return self._data.copy()
        else:
            return self._data[index].copy()
    
    def get_channel(self, index: int) -> np.ndarray:
        """
        获取指定通道
        
        Args:
            index: 通道索引
            
        Returns:
            通道数据数组
        """
        if self._data is None:
            raise DataValidationError("图像数据未加载")
        
        if not 0 <= index < self.num_channels:
            raise IndexError(f"通道索引超出范围: {index}")
        
        if self.num_channels == 1:
            return self._data.copy()
        elif self._data.ndim == 3:
            return self._data[:, :, index].copy()
        elif self._data.ndim == 4:
            return self._data[:, :, :, index].copy()
        else:
            return self._data.copy()
    
    def resize(self, width: int, height: int, interpolation: str = "bilinear") -> "ImageData":
        """
        调整图像大小
        
        Args:
            width: 新宽度
            height: 新高度
            interpolation: 插值方法
            
        Returns:
            调整后的图像
        """
        import cv2
        
        if self._data is None:
            raise DataValidationError("图像数据未加载")
        
        interp_map = {
            "nearest": cv2.INTER_NEAREST,
            "bilinear": cv2.INTER_LINEAR,
            "bicubic": cv2.INTER_CUBIC,
            "lanczos": cv2.INTER_LANCZOS4,
        }
        
        interp = interp_map.get(interpolation, cv2.INTER_LINEAR)
        
        if self.num_frames == 1:
            resized = cv2.resize(self._data, (width, height), interpolation=interp)
        else:
            frames = []
            for i in range(self.num_frames):
                frame = cv2.resize(self._data[i], (width, height), interpolation=interp)
                frames.append(frame)
            resized = np.stack(frames)
        
        return ImageData(resized, color_space=self._color_space)
    
    def crop(self, x: int, y: int, width: int, height: int) -> "ImageData":
        """
        裁剪图像
        
        Args:
            x: 起始 x 坐标
            y: 起始 y 坐标
            width: 裁剪宽度
            height: 裁剪高度
            
        Returns:
            裁剪后的图像
        """
        if self._data is None:
            raise DataValidationError("图像数据未加载")
        
        if self.num_frames == 1:
            cropped = self._data[y:y+height, x:x+width].copy()
        else:
            cropped = self._data[:, y:y+height, x:x+width].copy()
        
        return ImageData(cropped, color_space=self._color_space)
    
    def normalize(self, min_val: float = 0.0, max_val: float = 1.0) -> "ImageData":
        """
        归一化图像
        
        Args:
            min_val: 目标最小值
            max_val: 目标最大值
            
        Returns:
            归一化后的图像
        """
        if self._data is None:
            raise DataValidationError("图像数据未加载")
        
        data = self._data.astype(np.float32)
        data_min = data.min()
        data_max = data.max()
        
        if data_max - data_min > 0:
            normalized = (data - data_min) / (data_max - data_min)
            normalized = normalized * (max_val - min_val) + min_val
        else:
            normalized = np.full_like(data, (min_val + max_val) / 2)
        
        return ImageData(normalized, color_space=self._color_space)
    
    def to_grayscale(self) -> "ImageData":
        """
        转换为灰度图像
        
        Returns:
            灰度图像
        """
        import cv2
        
        if self._data is None:
            raise DataValidationError("图像数据未加载")
        
        if self.num_channels == 1:
            return self.copy()
        
        if self._color_space in (ColorSpace.RGB, ColorSpace.RGBA):
            if self.num_frames == 1:
                gray = cv2.cvtColor(self._data, cv2.COLOR_RGB2GRAY)
            else:
                frames = []
                for i in range(self.num_frames):
                    frame = cv2.cvtColor(self._data[i], cv2.COLOR_RGB2GRAY)
                    frames.append(frame)
                gray = np.stack(frames)
        elif self._color_space in (ColorSpace.BGR, ColorSpace.BGRA):
            if self.num_frames == 1:
                gray = cv2.cvtColor(self._data, cv2.COLOR_BGR2GRAY)
            else:
                frames = []
                for i in range(self.num_frames):
                    frame = cv2.cvtColor(self._data[i], cv2.COLOR_BGR2GRAY)
                    frames.append(frame)
                gray = np.stack(frames)
        else:
            # 简单平均
            if self._data.ndim == 3:
                gray = np.mean(self._data, axis=2).astype(self.dtype)
            else:
                gray = np.mean(self._data, axis=3).astype(self.dtype)
        
        return ImageData(gray, color_space=ColorSpace.GRAYSCALE)

