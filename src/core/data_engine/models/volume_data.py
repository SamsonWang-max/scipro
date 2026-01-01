"""
3D 体数据模型
Volume Data Model

支持医学影像等3D体数据的存储和操作。
"""

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np

from .base import DataContainer, DataMetadata, DataType, DataValidationError


class VolumeOrientation(Enum):
    """体数据方向"""
    AXIAL = auto()      # 轴向（横断面）
    CORONAL = auto()    # 冠状面
    SAGITTAL = auto()   # 矢状面


class VolumeModality(Enum):
    """成像模态"""
    CT = "CT"
    MRI = "MRI"
    PET = "PET"
    SPECT = "SPECT"
    ULTRASOUND = "US"
    XRAY = "XR"
    MICROSCOPY = "MICRO"
    OTHER = "OTHER"


@dataclass
class VolumeSlice:
    """
    体数据切片信息
    
    Attributes:
        index: 切片索引
        position: 位置坐标
        thickness: 切片厚度
        spacing: 像素间距
        orientation: 方向
        metadata: 切片元数据
    """
    index: int
    position: float = 0.0
    thickness: float = 1.0
    spacing: Tuple[float, float] = (1.0, 1.0)
    orientation: VolumeOrientation = VolumeOrientation.AXIAL
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "position": self.position,
            "thickness": self.thickness,
            "spacing": self.spacing,
            "orientation": self.orientation.name,
            "metadata": self.metadata,
        }


@dataclass
class VolumeMetadata(DataMetadata):
    """
    体数据特定元数据
    
    包含医学影像相关的空间信息和成像参数。
    """
    # 维度信息
    dimensions: Tuple[int, int, int] = (0, 0, 0)  # (depth, height, width)
    
    # 空间信息
    spacing: Tuple[float, float, float] = (1.0, 1.0, 1.0)  # (z, y, x) mm
    origin: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    direction: Tuple[Tuple[float, ...], ...] = (
        (1.0, 0.0, 0.0),
        (0.0, 1.0, 0.0),
        (0.0, 0.0, 1.0),
    )
    
    # 成像参数
    modality: VolumeModality = VolumeModality.OTHER
    series_description: str = ""
    patient_id: str = ""
    study_date: str = ""
    acquisition_time: str = ""
    
    # 窗宽窗位
    window_center: float = 0.0
    window_width: float = 1000.0
    
    # 单位
    unit: str = "mm"
    intensity_unit: str = "HU"  # Hounsfield Units for CT
    
    def to_dict(self) -> Dict[str, Any]:
        base_dict = super().to_dict()
        base_dict.update({
            "dimensions": self.dimensions,
            "spacing": self.spacing,
            "origin": self.origin,
            "direction": self.direction,
            "modality": self.modality.value,
            "series_description": self.series_description,
            "patient_id": self.patient_id,
            "study_date": self.study_date,
            "acquisition_time": self.acquisition_time,
            "window_center": self.window_center,
            "window_width": self.window_width,
            "unit": self.unit,
            "intensity_unit": self.intensity_unit,
        })
        return base_dict
    
    def get_physical_size(self) -> Tuple[float, float, float]:
        """获取物理尺寸（mm）"""
        return (
            self.dimensions[0] * self.spacing[0],
            self.dimensions[1] * self.spacing[1],
            self.dimensions[2] * self.spacing[2],
        )


class VolumeData(DataContainer):
    """
    3D 体数据容器
    
    支持医学影像、科学计算等3D体数据的存储和操作。
    
    数据格式:
        - 单通道: (D, H, W) - depth, height, width
        - 多通道: (D, H, W, C)
        - 时序体数据: (T, D, H, W) 或 (T, D, H, W, C)
    
    Examples:
        >>> # 创建 CT 体数据
        >>> volume = VolumeData(
        ...     np.zeros((100, 512, 512), dtype=np.int16),
        ...     spacing=(1.0, 0.5, 0.5)
        ... )
        >>> 
        >>> # 获取轴向切片
        >>> axial_slice = volume.get_slice(50, VolumeOrientation.AXIAL)
    """
    
    def __init__(
        self,
        data: Optional[np.ndarray] = None,
        metadata: Optional[VolumeMetadata] = None,
        spacing: Tuple[float, float, float] = (1.0, 1.0, 1.0),
        origin: Tuple[float, float, float] = (0.0, 0.0, 0.0),
        modality: VolumeModality = VolumeModality.OTHER,
    ):
        """
        初始化体数据
        
        Args:
            data: 3D 数组，形状为 (D, H, W) 或 (D, H, W, C)
            metadata: 体数据元数据
            spacing: 体素间距 (z, y, x) mm
            origin: 原点坐标
            modality: 成像模态
        """
        super().__init__(
            data=data,
            metadata=metadata or VolumeMetadata(),
            data_type=DataType.VOLUME,
        )
        
        self._slices_info: Dict[VolumeOrientation, List[VolumeSlice]] = {
            VolumeOrientation.AXIAL: [],
            VolumeOrientation.CORONAL: [],
            VolumeOrientation.SAGITTAL: [],
        }
        
        if data is not None:
            self._init_from_data(data, spacing, origin, modality)
    
    def _init_from_data(
        self,
        data: np.ndarray,
        spacing: Tuple[float, float, float],
        origin: Tuple[float, float, float],
        modality: VolumeModality,
    ) -> None:
        """从数据初始化元信息"""
        if data.ndim < 3:
            raise DataValidationError(f"体数据至少需要3个维度，当前: {data.ndim}")
        
        # 确定维度
        if data.ndim == 3:
            depth, height, width = data.shape
            channels = 1
        elif data.ndim == 4:
            depth, height, width, channels = data.shape
        else:
            raise DataValidationError(f"不支持的体数据维度: {data.ndim}")
        
        # 更新元数据
        if isinstance(self._metadata, VolumeMetadata):
            self._metadata.dimensions = (depth, height, width)
            self._metadata.spacing = spacing
            self._metadata.origin = origin
            self._metadata.modality = modality
        
        # 初始化切片信息
        self._init_slices_info(depth, height, width, spacing)
    
    def _init_slices_info(
        self,
        depth: int,
        height: int,
        width: int,
        spacing: Tuple[float, float, float],
    ) -> None:
        """初始化各方向切片信息"""
        # 轴向切片 (XY 平面)
        self._slices_info[VolumeOrientation.AXIAL] = [
            VolumeSlice(
                index=i,
                position=i * spacing[0],
                thickness=spacing[0],
                spacing=(spacing[1], spacing[2]),
                orientation=VolumeOrientation.AXIAL,
            )
            for i in range(depth)
        ]
        
        # 冠状面切片 (XZ 平面)
        self._slices_info[VolumeOrientation.CORONAL] = [
            VolumeSlice(
                index=i,
                position=i * spacing[1],
                thickness=spacing[1],
                spacing=(spacing[0], spacing[2]),
                orientation=VolumeOrientation.CORONAL,
            )
            for i in range(height)
        ]
        
        # 矢状面切片 (YZ 平面)
        self._slices_info[VolumeOrientation.SAGITTAL] = [
            VolumeSlice(
                index=i,
                position=i * spacing[2],
                thickness=spacing[2],
                spacing=(spacing[0], spacing[1]),
                orientation=VolumeOrientation.SAGITTAL,
            )
            for i in range(width)
        ]
    
    # ==================== 属性 ====================
    
    @property
    def shape(self) -> Tuple[int, ...]:
        """获取数据形状"""
        if self._data is None:
            return (0, 0, 0)
        return self._data.shape
    
    @property
    def dtype(self) -> np.dtype:
        """获取数据类型"""
        if self._data is None:
            return np.dtype(np.float32)
        return self._data.dtype
    
    @property
    def size_bytes(self) -> int:
        """获取内存占用"""
        if self._data is None:
            return 0
        return self._data.nbytes
    
    @property
    def depth(self) -> int:
        """获取深度（切片数）"""
        if isinstance(self._metadata, VolumeMetadata):
            return self._metadata.dimensions[0]
        return 0
    
    @property
    def height(self) -> int:
        """获取高度"""
        if isinstance(self._metadata, VolumeMetadata):
            return self._metadata.dimensions[1]
        return 0
    
    @property
    def width(self) -> int:
        """获取宽度"""
        if isinstance(self._metadata, VolumeMetadata):
            return self._metadata.dimensions[2]
        return 0
    
    @property
    def spacing(self) -> Tuple[float, float, float]:
        """获取体素间距"""
        if isinstance(self._metadata, VolumeMetadata):
            return self._metadata.spacing
        return (1.0, 1.0, 1.0)
    
    @property
    def origin(self) -> Tuple[float, float, float]:
        """获取原点坐标"""
        if isinstance(self._metadata, VolumeMetadata):
            return self._metadata.origin
        return (0.0, 0.0, 0.0)
    
    @property
    def physical_size(self) -> Tuple[float, float, float]:
        """获取物理尺寸（mm）"""
        if isinstance(self._metadata, VolumeMetadata):
            return self._metadata.get_physical_size()
        return (0.0, 0.0, 0.0)
    
    @property
    def modality(self) -> VolumeModality:
        """获取成像模态"""
        if isinstance(self._metadata, VolumeMetadata):
            return self._metadata.modality
        return VolumeModality.OTHER
    
    # ==================== 实现抽象方法 ====================
    
    def validate(self) -> bool:
        """验证体数据"""
        if self._data is None:
            return False
        
        if not isinstance(self._data, np.ndarray):
            return False
        
        if self._data.ndim not in (3, 4, 5):
            return False
        
        if self._data.size == 0:
            return False
        
        return True
    
    def to_numpy(self) -> np.ndarray:
        """转换为 NumPy 数组"""
        if self._data is None:
            raise DataValidationError("体数据未加载")
        return self._data.copy()
    
    def copy(self) -> "VolumeData":
        """创建深拷贝"""
        new_data = self._data.copy() if self._data is not None else None
        new_metadata = VolumeMetadata(**self._metadata.to_dict()) if isinstance(self._metadata, VolumeMetadata) else None
        
        return VolumeData(
            data=new_data,
            metadata=new_metadata,
            spacing=self.spacing,
            origin=self.origin,
            modality=self.modality,
        )
    
    def get_summary(self) -> Dict[str, Any]:
        """获取体数据摘要"""
        return {
            "type": "VolumeData",
            "name": self.name,
            "dimensions": f"{self.depth}x{self.height}x{self.width}",
            "spacing": f"{self.spacing[0]:.2f}x{self.spacing[1]:.2f}x{self.spacing[2]:.2f} mm",
            "physical_size": f"{self.physical_size[0]:.1f}x{self.physical_size[1]:.1f}x{self.physical_size[2]:.1f} mm",
            "modality": self.modality.value,
            "dtype": str(self.dtype),
            "memory": f"{self.size_bytes / 1024 / 1024:.2f} MB",
        }
    
    # ==================== 体数据操作方法 ====================
    
    def get_slice(
        self,
        index: int,
        orientation: VolumeOrientation = VolumeOrientation.AXIAL,
    ) -> np.ndarray:
        """
        获取指定方向的切片
        
        Args:
            index: 切片索引
            orientation: 切片方向
            
        Returns:
            2D 切片数组
        """
        if self._data is None:
            raise DataValidationError("体数据未加载")
        
        if orientation == VolumeOrientation.AXIAL:
            if not 0 <= index < self.depth:
                raise IndexError(f"轴向切片索引超出范围: {index}")
            return self._data[index].copy()
            
        elif orientation == VolumeOrientation.CORONAL:
            if not 0 <= index < self.height:
                raise IndexError(f"冠状面切片索引超出范围: {index}")
            return self._data[:, index, :].copy()
            
        elif orientation == VolumeOrientation.SAGITTAL:
            if not 0 <= index < self.width:
                raise IndexError(f"矢状面切片索引超出范围: {index}")
            return self._data[:, :, index].copy()
            
        else:
            raise ValueError(f"未知的切片方向: {orientation}")
    
    def get_slice_count(self, orientation: VolumeOrientation) -> int:
        """获取指定方向的切片数量"""
        if orientation == VolumeOrientation.AXIAL:
            return self.depth
        elif orientation == VolumeOrientation.CORONAL:
            return self.height
        elif orientation == VolumeOrientation.SAGITTAL:
            return self.width
        else:
            return 0
    
    def get_intensity_range(self) -> Tuple[float, float]:
        """获取强度范围"""
        if self._data is None:
            return (0.0, 0.0)
        return (float(np.min(self._data)), float(np.max(self._data)))
    
    def apply_window(
        self,
        center: float,
        width: float,
        output_range: Tuple[float, float] = (0.0, 1.0),
    ) -> "VolumeData":
        """
        应用窗宽窗位
        
        Args:
            center: 窗位
            width: 窗宽
            output_range: 输出范围
            
        Returns:
            调整后的体数据
        """
        if self._data is None:
            raise DataValidationError("体数据未加载")
        
        min_val = center - width / 2
        max_val = center + width / 2
        
        windowed = np.clip(self._data, min_val, max_val)
        windowed = (windowed - min_val) / (max_val - min_val)
        windowed = windowed * (output_range[1] - output_range[0]) + output_range[0]
        
        new_volume = self.copy()
        new_volume._data = windowed.astype(np.float32)
        
        return new_volume
    
    def resample(
        self,
        new_spacing: Tuple[float, float, float],
        interpolation: str = "linear",
    ) -> "VolumeData":
        """
        重采样到新的体素间距
        
        Args:
            new_spacing: 新的体素间距
            interpolation: 插值方法 (nearest, linear, cubic)
            
        Returns:
            重采样后的体数据
        """
        from scipy import ndimage
        
        if self._data is None:
            raise DataValidationError("体数据未加载")
        
        # 计算缩放因子
        zoom_factors = (
            self.spacing[0] / new_spacing[0],
            self.spacing[1] / new_spacing[1],
            self.spacing[2] / new_spacing[2],
        )
        
        # 插值阶数
        order_map = {"nearest": 0, "linear": 1, "cubic": 3}
        order = order_map.get(interpolation, 1)
        
        # 执行重采样
        resampled = ndimage.zoom(self._data, zoom_factors, order=order)
        
        return VolumeData(
            data=resampled,
            spacing=new_spacing,
            origin=self.origin,
            modality=self.modality,
        )
    
    def crop(
        self,
        start: Tuple[int, int, int],
        size: Tuple[int, int, int],
    ) -> "VolumeData":
        """
        裁剪体数据
        
        Args:
            start: 起始位置 (z, y, x)
            size: 裁剪大小 (d, h, w)
            
        Returns:
            裁剪后的体数据
        """
        if self._data is None:
            raise DataValidationError("体数据未加载")
        
        z, y, x = start
        d, h, w = size
        
        cropped = self._data[z:z+d, y:y+h, x:x+w].copy()
        
        # 更新原点
        new_origin = (
            self.origin[0] + z * self.spacing[0],
            self.origin[1] + y * self.spacing[1],
            self.origin[2] + x * self.spacing[2],
        )
        
        return VolumeData(
            data=cropped,
            spacing=self.spacing,
            origin=new_origin,
            modality=self.modality,
        )
    
    def get_histogram(self, bins: int = 256) -> Tuple[np.ndarray, np.ndarray]:
        """
        计算直方图
        
        Args:
            bins: 直方图 bin 数量
            
        Returns:
            (counts, bin_edges)
        """
        if self._data is None:
            raise DataValidationError("体数据未加载")
        
        return np.histogram(self._data.flatten(), bins=bins)
    
    def get_statistics(self) -> Dict[str, float]:
        """获取统计信息"""
        if self._data is None:
            return {}
        
        return {
            "min": float(np.min(self._data)),
            "max": float(np.max(self._data)),
            "mean": float(np.mean(self._data)),
            "std": float(np.std(self._data)),
            "median": float(np.median(self._data)),
        }

