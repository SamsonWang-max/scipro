"""
格式转换器
Format Converter

在不同数据格式之间进行转换。
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Type, Union

import numpy as np
import pandas as pd

from ..models.base import DataContainer, DataConversionError
from ..models.image_data import ImageData, ColorSpace
from ..models.volume_data import VolumeData
from ..models.table_data import TableData
from ..models.timeseries_data import TimeSeriesData


class FormatConverter:
    """
    格式转换器
    
    在不同数据容器类型之间进行转换。
    
    Examples:
        >>> converter = FormatConverter()
        >>> 
        >>> # 图像转表格（展平）
        >>> table = converter.image_to_table(image_data)
        >>> 
        >>> # 表格转时序
        >>> ts = converter.table_to_timeseries(table_data, time_col="timestamp")
    """
    
    def __init__(self):
        """初始化格式转换器"""
        pass
    
    # ==================== 通用转换 ====================
    
    def to_numpy(self, container: DataContainer) -> np.ndarray:
        """
        转换为 NumPy 数组
        
        Args:
            container: 数据容器
            
        Returns:
            NumPy 数组
        """
        return container.to_numpy()
    
    def to_dataframe(self, container: DataContainer) -> pd.DataFrame:
        """
        转换为 Pandas DataFrame
        
        Args:
            container: 数据容器
            
        Returns:
            DataFrame
        """
        if isinstance(container, TableData):
            return container.dataframe.copy()
        elif isinstance(container, TimeSeriesData):
            return container.to_dataframe()
        else:
            # 通用转换：展平为表格
            arr = container.to_numpy()
            if arr.ndim == 1:
                return pd.DataFrame({"value": arr})
            elif arr.ndim == 2:
                return pd.DataFrame(arr)
            else:
                # 高维数据展平
                flat = arr.reshape(arr.shape[0], -1)
                return pd.DataFrame(flat)
    
    # ==================== 图像转换 ====================
    
    def image_to_table(
        self,
        image: ImageData,
        include_coords: bool = True,
    ) -> TableData:
        """
        图像转表格
        
        将图像像素展平为表格格式。
        
        Args:
            image: 图像数据
            include_coords: 是否包含坐标列
            
        Returns:
            表格数据
        """
        arr = image.to_numpy()
        
        if arr.ndim == 2:
            # 灰度图
            h, w = arr.shape
            flat = arr.flatten()
            
            if include_coords:
                y, x = np.meshgrid(range(h), range(w), indexing="ij")
                df = pd.DataFrame({
                    "x": x.flatten(),
                    "y": y.flatten(),
                    "value": flat,
                })
            else:
                df = pd.DataFrame({"value": flat})
                
        elif arr.ndim == 3:
            # 多通道图
            h, w, c = arr.shape
            
            data = {}
            if include_coords:
                y, x = np.meshgrid(range(h), range(w), indexing="ij")
                data["x"] = x.flatten()
                data["y"] = y.flatten()
            
            channel_names = image._get_channel_names(c)
            for i in range(c):
                data[channel_names[i]] = arr[:, :, i].flatten()
            
            df = pd.DataFrame(data)
        else:
            raise DataConversionError(f"不支持的图像维度: {arr.ndim}")
        
        return TableData(df)
    
    def image_to_volume(self, images: List[ImageData]) -> VolumeData:
        """
        多个图像堆叠为体数据
        
        Args:
            images: 图像列表
            
        Returns:
            体数据
        """
        if not images:
            raise DataConversionError("图像列表为空")
        
        arrays = [img.to_numpy() for img in images]
        
        # 确保所有图像形状相同
        shapes = [arr.shape for arr in arrays]
        if len(set(shapes)) > 1:
            raise DataConversionError(f"图像形状不一致: {shapes}")
        
        volume = np.stack(arrays, axis=0)
        
        return VolumeData(volume)
    
    def image_color_convert(
        self,
        image: ImageData,
        target_space: ColorSpace,
    ) -> ImageData:
        """
        转换图像颜色空间
        
        Args:
            image: 源图像
            target_space: 目标颜色空间
            
        Returns:
            转换后的图像
        """
        import cv2
        
        arr = image.to_numpy()
        source_space = image.color_space
        
        # 构建转换代码
        conversion_map = {
            (ColorSpace.RGB, ColorSpace.BGR): cv2.COLOR_RGB2BGR,
            (ColorSpace.BGR, ColorSpace.RGB): cv2.COLOR_BGR2RGB,
            (ColorSpace.RGB, ColorSpace.GRAYSCALE): cv2.COLOR_RGB2GRAY,
            (ColorSpace.BGR, ColorSpace.GRAYSCALE): cv2.COLOR_BGR2GRAY,
            (ColorSpace.RGB, ColorSpace.HSV): cv2.COLOR_RGB2HSV,
            (ColorSpace.BGR, ColorSpace.HSV): cv2.COLOR_BGR2HSV,
            (ColorSpace.HSV, ColorSpace.RGB): cv2.COLOR_HSV2RGB,
            (ColorSpace.HSV, ColorSpace.BGR): cv2.COLOR_HSV2BGR,
            (ColorSpace.RGB, ColorSpace.LAB): cv2.COLOR_RGB2LAB,
            (ColorSpace.BGR, ColorSpace.LAB): cv2.COLOR_BGR2LAB,
            (ColorSpace.LAB, ColorSpace.RGB): cv2.COLOR_LAB2RGB,
            (ColorSpace.LAB, ColorSpace.BGR): cv2.COLOR_LAB2BGR,
        }
        
        key = (source_space, target_space)
        
        if key not in conversion_map:
            raise DataConversionError(
                f"不支持的颜色空间转换: {source_space.name} -> {target_space.name}"
            )
        
        converted = cv2.cvtColor(arr, conversion_map[key])
        
        return ImageData(converted, color_space=target_space)
    
    # ==================== 体数据转换 ====================
    
    def volume_to_images(
        self,
        volume: VolumeData,
        axis: int = 0,
    ) -> List[ImageData]:
        """
        体数据切片为图像列表
        
        Args:
            volume: 体数据
            axis: 切片轴
            
        Returns:
            图像列表
        """
        arr = volume.to_numpy()
        
        images = []
        for i in range(arr.shape[axis]):
            if axis == 0:
                slice_data = arr[i]
            elif axis == 1:
                slice_data = arr[:, i, :]
            else:
                slice_data = arr[:, :, i]
            
            images.append(ImageData(slice_data))
        
        return images
    
    def volume_to_table(
        self,
        volume: VolumeData,
        include_coords: bool = True,
    ) -> TableData:
        """
        体数据转表格
        
        Args:
            volume: 体数据
            include_coords: 是否包含坐标列
            
        Returns:
            表格数据
        """
        arr = volume.to_numpy()
        
        if arr.ndim == 3:
            d, h, w = arr.shape
            flat = arr.flatten()
            
            if include_coords:
                z, y, x = np.meshgrid(
                    range(d), range(h), range(w),
                    indexing="ij"
                )
                df = pd.DataFrame({
                    "x": x.flatten(),
                    "y": y.flatten(),
                    "z": z.flatten(),
                    "value": flat,
                })
            else:
                df = pd.DataFrame({"value": flat})
        else:
            raise DataConversionError(f"不支持的体数据维度: {arr.ndim}")
        
        return TableData(df)
    
    # ==================== 表格转换 ====================
    
    def table_to_timeseries(
        self,
        table: TableData,
        time_column: str,
        value_columns: Optional[List[str]] = None,
    ) -> TimeSeriesData:
        """
        表格转时序数据
        
        Args:
            table: 表格数据
            time_column: 时间列名
            value_columns: 值列名列表
            
        Returns:
            时序数据
        """
        df = table.dataframe
        
        if time_column not in df.columns:
            raise DataConversionError(f"时间列不存在: {time_column}")
        
        # 获取时间戳
        timestamps = df[time_column].values
        
        # 尝试转换为数值时间戳
        if pd.api.types.is_datetime64_any_dtype(timestamps):
            # 转换为秒
            timestamps = (timestamps - timestamps[0]) / np.timedelta64(1, "s")
        
        # 获取值列
        if value_columns is None:
            value_columns = [c for c in df.columns if c != time_column]
        
        if len(value_columns) == 1:
            values = df[value_columns[0]].values
        else:
            values = df[value_columns].values
        
        return TimeSeriesData(
            values=values,
            timestamps=timestamps,
            channel_names=value_columns,
        )
    
    def table_to_image(
        self,
        table: TableData,
        x_column: str,
        y_column: str,
        value_column: str,
    ) -> ImageData:
        """
        表格转图像（需要坐标列）
        
        Args:
            table: 表格数据
            x_column: X 坐标列名
            y_column: Y 坐标列名
            value_column: 值列名
            
        Returns:
            图像数据
        """
        df = table.dataframe
        
        x = df[x_column].values.astype(int)
        y = df[y_column].values.astype(int)
        values = df[value_column].values
        
        # 确定图像尺寸
        width = x.max() + 1
        height = y.max() + 1
        
        # 创建图像
        image = np.zeros((height, width), dtype=values.dtype)
        image[y, x] = values
        
        return ImageData(image)
    
    # ==================== 时序转换 ====================
    
    def timeseries_to_table(self, ts: TimeSeriesData) -> TableData:
        """
        时序数据转表格
        
        Args:
            ts: 时序数据
            
        Returns:
            表格数据
        """
        return TableData(ts.to_dataframe())
    
    # ==================== 文件格式转换 ====================
    
    def save_as(
        self,
        container: DataContainer,
        output_path: Union[str, Path],
        format: Optional[str] = None,
        **kwargs
    ) -> None:
        """
        保存为指定格式
        
        Args:
            container: 数据容器
            output_path: 输出路径
            format: 输出格式（默认从扩展名推断）
            **kwargs: 额外参数
        """
        path = Path(output_path)
        
        if format is None:
            format = path.suffix.lower().lstrip(".")
        
        if isinstance(container, ImageData):
            self._save_image(container, path, format, **kwargs)
        elif isinstance(container, TableData):
            self._save_table(container, path, format, **kwargs)
        else:
            # 通用保存为 NumPy
            arr = container.to_numpy()
            if format == "npy":
                np.save(path, arr)
            elif format == "npz":
                np.savez(path, data=arr)
            else:
                raise DataConversionError(f"不支持的输出格式: {format}")
    
    def _save_image(
        self,
        image: ImageData,
        path: Path,
        format: str,
        **kwargs
    ) -> None:
        """保存图像"""
        from PIL import Image
        
        arr = image.to_numpy()
        
        # 确保数据范围正确
        if arr.dtype == np.float32 or arr.dtype == np.float64:
            arr = (arr * 255).clip(0, 255).astype(np.uint8)
        
        img = Image.fromarray(arr)
        img.save(path, format=format.upper(), **kwargs)
    
    def _save_table(
        self,
        table: TableData,
        path: Path,
        format: str,
        **kwargs
    ) -> None:
        """保存表格"""
        df = table.dataframe
        
        if format == "csv":
            df.to_csv(path, index=False, **kwargs)
        elif format in ["xlsx", "xls"]:
            df.to_excel(path, index=False, **kwargs)
        elif format == "json":
            df.to_json(path, orient="records", **kwargs)
        elif format == "parquet":
            df.to_parquet(path, **kwargs)
        else:
            raise DataConversionError(f"不支持的表格输出格式: {format}")

