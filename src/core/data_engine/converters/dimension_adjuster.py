"""
维度调整器
Dimension Adjuster

数据维度调整、重塑、转置等操作。
"""

from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np

from ..models.base import DataContainer, DataConversionError


class DimensionAdjuster:
    """
    维度调整器
    
    提供数据维度调整功能。
    
    Examples:
        >>> adjuster = DimensionAdjuster()
        >>> 
        >>> # 重塑
        >>> result = adjuster.reshape(data, (100, 100, 3))
        >>> 
        >>> # 添加维度
        >>> result = adjuster.expand_dims(data, axis=0)
        >>> 
        >>> # 转置
        >>> result = adjuster.transpose(data, (2, 0, 1))
    """
    
    def __init__(self):
        """初始化维度调整器"""
        pass
    
    def reshape(
        self,
        data: Union[np.ndarray, DataContainer],
        shape: Tuple[int, ...],
        order: str = "C",
    ) -> np.ndarray:
        """
        重塑数组
        
        Args:
            data: 输入数据
            shape: 目标形状
            order: 元素顺序 ('C' 或 'F')
            
        Returns:
            重塑后的数组
        """
        if isinstance(data, DataContainer):
            arr = data.to_numpy()
        else:
            arr = np.asarray(data)
        
        return arr.reshape(shape, order=order)
    
    def flatten(
        self,
        data: Union[np.ndarray, DataContainer],
        order: str = "C",
    ) -> np.ndarray:
        """
        展平数组
        
        Args:
            data: 输入数据
            order: 展平顺序 ('C', 'F', 'A', 'K')
            
        Returns:
            展平后的一维数组
        """
        if isinstance(data, DataContainer):
            arr = data.to_numpy()
        else:
            arr = np.asarray(data)
        
        return arr.flatten(order=order)
    
    def expand_dims(
        self,
        data: Union[np.ndarray, DataContainer],
        axis: Union[int, Tuple[int, ...]],
    ) -> np.ndarray:
        """
        扩展维度
        
        Args:
            data: 输入数据
            axis: 要扩展的轴位置
            
        Returns:
            扩展后的数组
        """
        if isinstance(data, DataContainer):
            arr = data.to_numpy()
        else:
            arr = np.asarray(data)
        
        return np.expand_dims(arr, axis=axis)
    
    def squeeze(
        self,
        data: Union[np.ndarray, DataContainer],
        axis: Optional[Union[int, Tuple[int, ...]]] = None,
    ) -> np.ndarray:
        """
        压缩单维度
        
        Args:
            data: 输入数据
            axis: 要压缩的轴（None 表示所有单维度）
            
        Returns:
            压缩后的数组
        """
        if isinstance(data, DataContainer):
            arr = data.to_numpy()
        else:
            arr = np.asarray(data)
        
        return np.squeeze(arr, axis=axis)
    
    def transpose(
        self,
        data: Union[np.ndarray, DataContainer],
        axes: Optional[Tuple[int, ...]] = None,
    ) -> np.ndarray:
        """
        转置数组
        
        Args:
            data: 输入数据
            axes: 轴顺序（None 表示完全翻转）
            
        Returns:
            转置后的数组
        """
        if isinstance(data, DataContainer):
            arr = data.to_numpy()
        else:
            arr = np.asarray(data)
        
        return np.transpose(arr, axes=axes)
    
    def moveaxis(
        self,
        data: Union[np.ndarray, DataContainer],
        source: Union[int, Tuple[int, ...]],
        destination: Union[int, Tuple[int, ...]],
    ) -> np.ndarray:
        """
        移动轴位置
        
        Args:
            data: 输入数据
            source: 源轴位置
            destination: 目标轴位置
            
        Returns:
            移动后的数组
        """
        if isinstance(data, DataContainer):
            arr = data.to_numpy()
        else:
            arr = np.asarray(data)
        
        return np.moveaxis(arr, source, destination)
    
    def swapaxes(
        self,
        data: Union[np.ndarray, DataContainer],
        axis1: int,
        axis2: int,
    ) -> np.ndarray:
        """
        交换两个轴
        
        Args:
            data: 输入数据
            axis1: 第一个轴
            axis2: 第二个轴
            
        Returns:
            交换后的数组
        """
        if isinstance(data, DataContainer):
            arr = data.to_numpy()
        else:
            arr = np.asarray(data)
        
        return np.swapaxes(arr, axis1, axis2)
    
    def stack(
        self,
        arrays: List[Union[np.ndarray, DataContainer]],
        axis: int = 0,
    ) -> np.ndarray:
        """
        堆叠数组
        
        Args:
            arrays: 数组列表
            axis: 堆叠轴
            
        Returns:
            堆叠后的数组
        """
        np_arrays = []
        for arr in arrays:
            if isinstance(arr, DataContainer):
                np_arrays.append(arr.to_numpy())
            else:
                np_arrays.append(np.asarray(arr))
        
        return np.stack(np_arrays, axis=axis)
    
    def concatenate(
        self,
        arrays: List[Union[np.ndarray, DataContainer]],
        axis: int = 0,
    ) -> np.ndarray:
        """
        连接数组
        
        Args:
            arrays: 数组列表
            axis: 连接轴
            
        Returns:
            连接后的数组
        """
        np_arrays = []
        for arr in arrays:
            if isinstance(arr, DataContainer):
                np_arrays.append(arr.to_numpy())
            else:
                np_arrays.append(np.asarray(arr))
        
        return np.concatenate(np_arrays, axis=axis)
    
    def split(
        self,
        data: Union[np.ndarray, DataContainer],
        indices_or_sections: Union[int, List[int]],
        axis: int = 0,
    ) -> List[np.ndarray]:
        """
        分割数组
        
        Args:
            data: 输入数据
            indices_or_sections: 分割点或段数
            axis: 分割轴
            
        Returns:
            分割后的数组列表
        """
        if isinstance(data, DataContainer):
            arr = data.to_numpy()
        else:
            arr = np.asarray(data)
        
        return np.split(arr, indices_or_sections, axis=axis)
    
    def tile(
        self,
        data: Union[np.ndarray, DataContainer],
        reps: Union[int, Tuple[int, ...]],
    ) -> np.ndarray:
        """
        重复数组
        
        Args:
            data: 输入数据
            reps: 每个轴的重复次数
            
        Returns:
            重复后的数组
        """
        if isinstance(data, DataContainer):
            arr = data.to_numpy()
        else:
            arr = np.asarray(data)
        
        return np.tile(arr, reps)
    
    def repeat(
        self,
        data: Union[np.ndarray, DataContainer],
        repeats: Union[int, List[int]],
        axis: Optional[int] = None,
    ) -> np.ndarray:
        """
        重复元素
        
        Args:
            data: 输入数据
            repeats: 重复次数
            axis: 沿哪个轴重复
            
        Returns:
            重复后的数组
        """
        if isinstance(data, DataContainer):
            arr = data.to_numpy()
        else:
            arr = np.asarray(data)
        
        return np.repeat(arr, repeats, axis=axis)
    
    def pad(
        self,
        data: Union[np.ndarray, DataContainer],
        pad_width: Union[int, Tuple[int, int], List[Tuple[int, int]]],
        mode: str = "constant",
        constant_values: float = 0,
    ) -> np.ndarray:
        """
        填充数组
        
        Args:
            data: 输入数据
            pad_width: 填充宽度
            mode: 填充模式 (constant, edge, reflect, symmetric, wrap)
            constant_values: 常数填充值
            
        Returns:
            填充后的数组
        """
        if isinstance(data, DataContainer):
            arr = data.to_numpy()
        else:
            arr = np.asarray(data)
        
        if mode == "constant":
            return np.pad(arr, pad_width, mode=mode, constant_values=constant_values)
        else:
            return np.pad(arr, pad_width, mode=mode)
    
    def crop(
        self,
        data: Union[np.ndarray, DataContainer],
        slices: Tuple[slice, ...],
    ) -> np.ndarray:
        """
        裁剪数组
        
        Args:
            data: 输入数据
            slices: 每个维度的切片
            
        Returns:
            裁剪后的数组
        """
        if isinstance(data, DataContainer):
            arr = data.to_numpy()
        else:
            arr = np.asarray(data)
        
        return arr[slices].copy()
    
    def resize(
        self,
        data: Union[np.ndarray, DataContainer],
        new_shape: Tuple[int, ...],
        interpolation: str = "linear",
    ) -> np.ndarray:
        """
        调整数组大小（使用插值）
        
        Args:
            data: 输入数据
            new_shape: 新形状
            interpolation: 插值方法
            
        Returns:
            调整后的数组
        """
        from scipy import ndimage
        
        if isinstance(data, DataContainer):
            arr = data.to_numpy()
        else:
            arr = np.asarray(data)
        
        # 计算缩放因子
        zoom_factors = tuple(n / o for n, o in zip(new_shape, arr.shape))
        
        # 插值阶数
        order_map = {"nearest": 0, "linear": 1, "cubic": 3}
        order = order_map.get(interpolation, 1)
        
        return ndimage.zoom(arr, zoom_factors, order=order)
    
    def channel_first_to_last(
        self,
        data: Union[np.ndarray, DataContainer],
    ) -> np.ndarray:
        """
        通道优先转通道最后 (CHW -> HWC)
        
        Args:
            data: 输入数据
            
        Returns:
            转换后的数组
        """
        if isinstance(data, DataContainer):
            arr = data.to_numpy()
        else:
            arr = np.asarray(data)
        
        if arr.ndim == 3:
            return np.transpose(arr, (1, 2, 0))
        elif arr.ndim == 4:
            return np.transpose(arr, (0, 2, 3, 1))
        else:
            return arr
    
    def channel_last_to_first(
        self,
        data: Union[np.ndarray, DataContainer],
    ) -> np.ndarray:
        """
        通道最后转通道优先 (HWC -> CHW)
        
        Args:
            data: 输入数据
            
        Returns:
            转换后的数组
        """
        if isinstance(data, DataContainer):
            arr = data.to_numpy()
        else:
            arr = np.asarray(data)
        
        if arr.ndim == 3:
            return np.transpose(arr, (2, 0, 1))
        elif arr.ndim == 4:
            return np.transpose(arr, (0, 3, 1, 2))
        else:
            return arr
    
    def ensure_3d(
        self,
        data: Union[np.ndarray, DataContainer],
        axis: int = 0,
    ) -> np.ndarray:
        """
        确保数组是3维
        
        Args:
            data: 输入数据
            axis: 扩展的轴位置
            
        Returns:
            3维数组
        """
        if isinstance(data, DataContainer):
            arr = data.to_numpy()
        else:
            arr = np.asarray(data)
        
        while arr.ndim < 3:
            arr = np.expand_dims(arr, axis=axis)
        
        return arr
    
    def ensure_4d(
        self,
        data: Union[np.ndarray, DataContainer],
        axis: int = 0,
    ) -> np.ndarray:
        """
        确保数组是4维（添加 batch 维度）
        
        Args:
            data: 输入数据
            axis: 扩展的轴位置
            
        Returns:
            4维数组
        """
        if isinstance(data, DataContainer):
            arr = data.to_numpy()
        else:
            arr = np.asarray(data)
        
        while arr.ndim < 4:
            arr = np.expand_dims(arr, axis=axis)
        
        return arr
    
    def batch(
        self,
        data: Union[np.ndarray, DataContainer],
        batch_size: int,
    ) -> List[np.ndarray]:
        """
        分批
        
        Args:
            data: 输入数据
            batch_size: 批大小
            
        Returns:
            批列表
        """
        if isinstance(data, DataContainer):
            arr = data.to_numpy()
        else:
            arr = np.asarray(data)
        
        n = len(arr)
        batches = []
        
        for i in range(0, n, batch_size):
            batches.append(arr[i:i + batch_size].copy())
        
        return batches
    
    def unbatch(
        self,
        batches: List[np.ndarray],
    ) -> np.ndarray:
        """
        合并批次
        
        Args:
            batches: 批列表
            
        Returns:
            合并后的数组
        """
        return np.concatenate(batches, axis=0)

