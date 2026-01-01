"""
类型转换器
Type Converter

数据类型转换（如 float32 -> uint8）。
"""

from typing import Any, Dict, Optional, Type, Union

import numpy as np

from ..models.base import DataContainer, DataConversionError


class TypeConverter:
    """
    类型转换器
    
    在不同数据类型之间进行转换。
    
    Examples:
        >>> converter = TypeConverter()
        >>> 
        >>> # 转换为 8 位无符号整数
        >>> result = converter.convert(data, np.uint8)
        >>> 
        >>> # 自动缩放到目标范围
        >>> result = converter.convert(data, np.uint8, scale=True)
    """
    
    # 类型范围
    TYPE_RANGES = {
        np.uint8: (0, 255),
        np.uint16: (0, 65535),
        np.uint32: (0, 4294967295),
        np.int8: (-128, 127),
        np.int16: (-32768, 32767),
        np.int32: (-2147483648, 2147483647),
        np.float16: (-65504, 65504),
        np.float32: (-3.4e38, 3.4e38),
        np.float64: (-1.8e308, 1.8e308),
    }
    
    def __init__(self):
        """初始化类型转换器"""
        pass
    
    def convert(
        self,
        data: Union[np.ndarray, DataContainer],
        target_dtype: np.dtype,
        scale: bool = False,
        clip: bool = True,
        source_range: Optional[tuple] = None,
        target_range: Optional[tuple] = None,
    ) -> np.ndarray:
        """
        转换数据类型
        
        Args:
            data: 输入数据
            target_dtype: 目标数据类型
            scale: 是否缩放数据
            clip: 是否裁剪到目标范围
            source_range: 源数据范围 (min, max)
            target_range: 目标数据范围 (min, max)
            
        Returns:
            转换后的数组
        """
        # 获取数组
        if isinstance(data, DataContainer):
            arr = data.to_numpy()
        else:
            arr = np.asarray(data)
        
        # 如果类型相同，直接返回
        if arr.dtype == target_dtype:
            return arr.copy()
        
        # 确定范围
        if source_range is None:
            source_range = (float(arr.min()), float(arr.max()))
        
        if target_range is None:
            target_dtype_np = np.dtype(target_dtype)
            if target_dtype_np.kind in ["u", "i"]:
                info = np.iinfo(target_dtype_np)
                target_range = (info.min, info.max)
            else:
                target_range = (0.0, 1.0)
        
        # 缩放
        if scale:
            arr = self._scale(arr, source_range, target_range)
        
        # 裁剪
        if clip:
            arr = np.clip(arr, target_range[0], target_range[1])
        
        # 转换类型
        return arr.astype(target_dtype)
    
    def to_uint8(
        self,
        data: Union[np.ndarray, DataContainer],
        scale: bool = True,
    ) -> np.ndarray:
        """
        转换为 uint8 (0-255)
        
        Args:
            data: 输入数据
            scale: 是否自动缩放
            
        Returns:
            uint8 数组
        """
        return self.convert(
            data,
            np.uint8,
            scale=scale,
            target_range=(0, 255),
        )
    
    def to_uint16(
        self,
        data: Union[np.ndarray, DataContainer],
        scale: bool = True,
    ) -> np.ndarray:
        """
        转换为 uint16 (0-65535)
        
        Args:
            data: 输入数据
            scale: 是否自动缩放
            
        Returns:
            uint16 数组
        """
        return self.convert(
            data,
            np.uint16,
            scale=scale,
            target_range=(0, 65535),
        )
    
    def to_float32(
        self,
        data: Union[np.ndarray, DataContainer],
        normalize: bool = False,
    ) -> np.ndarray:
        """
        转换为 float32
        
        Args:
            data: 输入数据
            normalize: 是否归一化到 0-1
            
        Returns:
            float32 数组
        """
        if normalize:
            return self.convert(
                data,
                np.float32,
                scale=True,
                target_range=(0.0, 1.0),
            )
        else:
            if isinstance(data, DataContainer):
                return data.to_numpy().astype(np.float32)
            else:
                return np.asarray(data).astype(np.float32)
    
    def to_float64(
        self,
        data: Union[np.ndarray, DataContainer],
        normalize: bool = False,
    ) -> np.ndarray:
        """
        转换为 float64
        
        Args:
            data: 输入数据
            normalize: 是否归一化到 0-1
            
        Returns:
            float64 数组
        """
        if normalize:
            return self.convert(
                data,
                np.float64,
                scale=True,
                target_range=(0.0, 1.0),
            )
        else:
            if isinstance(data, DataContainer):
                return data.to_numpy().astype(np.float64)
            else:
                return np.asarray(data).astype(np.float64)
    
    def _scale(
        self,
        arr: np.ndarray,
        source_range: tuple,
        target_range: tuple,
    ) -> np.ndarray:
        """缩放数据"""
        src_min, src_max = source_range
        tgt_min, tgt_max = target_range
        
        # 避免除以零
        src_range = src_max - src_min
        if src_range == 0:
            return np.full_like(arr, (tgt_min + tgt_max) / 2, dtype=np.float64)
        
        # 线性缩放
        scaled = (arr.astype(np.float64) - src_min) / src_range
        scaled = scaled * (tgt_max - tgt_min) + tgt_min
        
        return scaled
    
    def quantize(
        self,
        data: Union[np.ndarray, DataContainer],
        levels: int = 256,
        method: str = "uniform",
    ) -> np.ndarray:
        """
        量化数据
        
        Args:
            data: 输入数据
            levels: 量化级数
            method: 量化方法 (uniform, log)
            
        Returns:
            量化后的数组
        """
        if isinstance(data, DataContainer):
            arr = data.to_numpy()
        else:
            arr = np.asarray(data)
        
        arr = arr.astype(np.float64)
        
        if method == "uniform":
            # 均匀量化
            min_val = arr.min()
            max_val = arr.max()
            
            if max_val == min_val:
                return np.zeros_like(arr, dtype=np.int32)
            
            normalized = (arr - min_val) / (max_val - min_val)
            quantized = np.floor(normalized * (levels - 1)).astype(np.int32)
            
        elif method == "log":
            # 对数量化
            arr = np.abs(arr) + 1e-10
            log_arr = np.log(arr)
            min_log = log_arr.min()
            max_log = log_arr.max()
            
            if max_log == min_log:
                return np.zeros_like(arr, dtype=np.int32)
            
            normalized = (log_arr - min_log) / (max_log - min_log)
            quantized = np.floor(normalized * (levels - 1)).astype(np.int32)
            
        else:
            raise DataConversionError(f"未知的量化方法: {method}")
        
        return quantized
    
    def dequantize(
        self,
        data: Union[np.ndarray, DataContainer],
        levels: int,
        original_range: tuple,
        target_dtype: np.dtype = np.float32,
    ) -> np.ndarray:
        """
        反量化数据
        
        Args:
            data: 量化后的数据
            levels: 量化级数
            original_range: 原始数据范围
            target_dtype: 目标数据类型
            
        Returns:
            反量化后的数组
        """
        if isinstance(data, DataContainer):
            arr = data.to_numpy()
        else:
            arr = np.asarray(data)
        
        min_val, max_val = original_range
        
        normalized = arr.astype(np.float64) / (levels - 1)
        dequantized = normalized * (max_val - min_val) + min_val
        
        return dequantized.astype(target_dtype)
    
    @staticmethod
    def get_type_info(dtype: np.dtype) -> Dict[str, Any]:
        """
        获取数据类型信息
        
        Args:
            dtype: 数据类型
            
        Returns:
            类型信息字典
        """
        dtype = np.dtype(dtype)
        
        info = {
            "name": dtype.name,
            "kind": dtype.kind,
            "itemsize": dtype.itemsize,
            "byteorder": dtype.byteorder,
        }
        
        if dtype.kind in ["u", "i"]:
            type_info = np.iinfo(dtype)
            info["min"] = type_info.min
            info["max"] = type_info.max
            info["bits"] = type_info.bits
        elif dtype.kind == "f":
            type_info = np.finfo(dtype)
            info["min"] = type_info.min
            info["max"] = type_info.max
            info["precision"] = type_info.precision
            info["resolution"] = type_info.resolution
        
        return info

