"""
归一化器
Normalizer

数据归一化和标准化。
"""

from enum import Enum, auto
from typing import Any, Dict, Optional, Tuple, Union

import numpy as np

from ..models.base import DataContainer, DataConversionError


class NormalizationMethod(Enum):
    """归一化方法"""
    MINMAX = auto()         # Min-Max 归一化
    ZSCORE = auto()         # Z-Score 标准化
    ROBUST = auto()         # 鲁棒标准化（使用中位数和 IQR）
    L1 = auto()             # L1 归一化
    L2 = auto()             # L2 归一化
    MAX = auto()            # 最大值归一化
    LOG = auto()            # 对数归一化
    DECIMAL = auto()        # 小数定标归一化
    PERCENTILE = auto()     # 百分位归一化


class Normalizer:
    """
    归一化器
    
    提供多种归一化和标准化方法。
    
    Examples:
        >>> normalizer = Normalizer()
        >>> 
        >>> # Min-Max 归一化
        >>> result = normalizer.normalize(data, NormalizationMethod.MINMAX)
        >>> 
        >>> # Z-Score 标准化
        >>> result, stats = normalizer.normalize(data, NormalizationMethod.ZSCORE, return_stats=True)
        >>> 
        >>> # 反归一化
        >>> original = normalizer.denormalize(result, NormalizationMethod.ZSCORE, stats)
    """
    
    def __init__(self):
        """初始化归一化器"""
        pass
    
    def normalize(
        self,
        data: Union[np.ndarray, DataContainer],
        method: NormalizationMethod = NormalizationMethod.MINMAX,
        axis: Optional[int] = None,
        return_stats: bool = False,
        **kwargs
    ) -> Union[np.ndarray, Tuple[np.ndarray, Dict[str, Any]]]:
        """
        归一化数据
        
        Args:
            data: 输入数据
            method: 归一化方法
            axis: 沿哪个轴归一化（None 表示全局）
            return_stats: 是否返回统计信息（用于反归一化）
            **kwargs: 额外参数
            
        Returns:
            归一化后的数组，可选地返回统计信息
        """
        # 获取数组
        if isinstance(data, DataContainer):
            arr = data.to_numpy().astype(np.float64)
        else:
            arr = np.asarray(data).astype(np.float64)
        
        # 根据方法进行归一化
        if method == NormalizationMethod.MINMAX:
            result, stats = self._minmax_normalize(arr, axis, **kwargs)
        elif method == NormalizationMethod.ZSCORE:
            result, stats = self._zscore_normalize(arr, axis, **kwargs)
        elif method == NormalizationMethod.ROBUST:
            result, stats = self._robust_normalize(arr, axis, **kwargs)
        elif method == NormalizationMethod.L1:
            result, stats = self._l1_normalize(arr, axis)
        elif method == NormalizationMethod.L2:
            result, stats = self._l2_normalize(arr, axis)
        elif method == NormalizationMethod.MAX:
            result, stats = self._max_normalize(arr, axis)
        elif method == NormalizationMethod.LOG:
            result, stats = self._log_normalize(arr, **kwargs)
        elif method == NormalizationMethod.DECIMAL:
            result, stats = self._decimal_normalize(arr)
        elif method == NormalizationMethod.PERCENTILE:
            result, stats = self._percentile_normalize(arr, axis, **kwargs)
        else:
            raise DataConversionError(f"未知的归一化方法: {method}")
        
        stats["method"] = method
        
        if return_stats:
            return result, stats
        else:
            return result
    
    def denormalize(
        self,
        data: Union[np.ndarray, DataContainer],
        method: NormalizationMethod,
        stats: Dict[str, Any],
    ) -> np.ndarray:
        """
        反归一化数据
        
        Args:
            data: 归一化后的数据
            method: 归一化方法
            stats: 归一化统计信息
            
        Returns:
            原始数据
        """
        # 获取数组
        if isinstance(data, DataContainer):
            arr = data.to_numpy().astype(np.float64)
        else:
            arr = np.asarray(data).astype(np.float64)
        
        # 根据方法进行反归一化
        if method == NormalizationMethod.MINMAX:
            min_val = stats["min"]
            max_val = stats["max"]
            target_min = stats.get("target_min", 0)
            target_max = stats.get("target_max", 1)
            
            normalized_range = target_max - target_min
            original_range = max_val - min_val
            
            result = (arr - target_min) / normalized_range * original_range + min_val
            
        elif method == NormalizationMethod.ZSCORE:
            mean = stats["mean"]
            std = stats["std"]
            result = arr * std + mean
            
        elif method == NormalizationMethod.ROBUST:
            median = stats["median"]
            iqr = stats["iqr"]
            result = arr * iqr + median
            
        elif method == NormalizationMethod.MAX:
            max_abs = stats["max_abs"]
            result = arr * max_abs
            
        elif method == NormalizationMethod.LOG:
            base = stats.get("base", np.e)
            offset = stats.get("offset", 1)
            result = np.power(base, arr) - offset
            
        elif method == NormalizationMethod.DECIMAL:
            scale = stats["scale"]
            result = arr * scale
            
        else:
            raise DataConversionError(f"不支持反归一化: {method}")
        
        return result
    
    # ==================== 归一化方法实现 ====================
    
    def _minmax_normalize(
        self,
        arr: np.ndarray,
        axis: Optional[int],
        target_min: float = 0.0,
        target_max: float = 1.0,
    ) -> Tuple[np.ndarray, Dict]:
        """Min-Max 归一化"""
        if axis is None:
            min_val = arr.min()
            max_val = arr.max()
        else:
            min_val = arr.min(axis=axis, keepdims=True)
            max_val = arr.max(axis=axis, keepdims=True)
        
        range_val = max_val - min_val
        # 避免除以零
        range_val = np.where(range_val == 0, 1, range_val)
        
        normalized = (arr - min_val) / range_val
        normalized = normalized * (target_max - target_min) + target_min
        
        stats = {
            "min": min_val,
            "max": max_val,
            "target_min": target_min,
            "target_max": target_max,
        }
        
        return normalized, stats
    
    def _zscore_normalize(
        self,
        arr: np.ndarray,
        axis: Optional[int],
        ddof: int = 0,
    ) -> Tuple[np.ndarray, Dict]:
        """Z-Score 标准化"""
        if axis is None:
            mean = arr.mean()
            std = arr.std(ddof=ddof)
        else:
            mean = arr.mean(axis=axis, keepdims=True)
            std = arr.std(axis=axis, ddof=ddof, keepdims=True)
        
        # 避免除以零
        std = np.where(std == 0, 1, std)
        
        normalized = (arr - mean) / std
        
        stats = {
            "mean": mean,
            "std": std,
        }
        
        return normalized, stats
    
    def _robust_normalize(
        self,
        arr: np.ndarray,
        axis: Optional[int],
    ) -> Tuple[np.ndarray, Dict]:
        """鲁棒标准化"""
        if axis is None:
            median = np.median(arr)
            q1 = np.percentile(arr, 25)
            q3 = np.percentile(arr, 75)
        else:
            median = np.median(arr, axis=axis, keepdims=True)
            q1 = np.percentile(arr, 25, axis=axis, keepdims=True)
            q3 = np.percentile(arr, 75, axis=axis, keepdims=True)
        
        iqr = q3 - q1
        # 避免除以零
        iqr = np.where(iqr == 0, 1, iqr)
        
        normalized = (arr - median) / iqr
        
        stats = {
            "median": median,
            "q1": q1,
            "q3": q3,
            "iqr": iqr,
        }
        
        return normalized, stats
    
    def _l1_normalize(
        self,
        arr: np.ndarray,
        axis: Optional[int],
    ) -> Tuple[np.ndarray, Dict]:
        """L1 归一化"""
        if axis is None:
            norm = np.abs(arr).sum()
        else:
            norm = np.abs(arr).sum(axis=axis, keepdims=True)
        
        # 避免除以零
        norm = np.where(norm == 0, 1, norm)
        
        normalized = arr / norm
        
        stats = {"norm": norm}
        
        return normalized, stats
    
    def _l2_normalize(
        self,
        arr: np.ndarray,
        axis: Optional[int],
    ) -> Tuple[np.ndarray, Dict]:
        """L2 归一化"""
        if axis is None:
            norm = np.sqrt((arr ** 2).sum())
        else:
            norm = np.sqrt((arr ** 2).sum(axis=axis, keepdims=True))
        
        # 避免除以零
        norm = np.where(norm == 0, 1, norm)
        
        normalized = arr / norm
        
        stats = {"norm": norm}
        
        return normalized, stats
    
    def _max_normalize(
        self,
        arr: np.ndarray,
        axis: Optional[int],
    ) -> Tuple[np.ndarray, Dict]:
        """最大值归一化"""
        if axis is None:
            max_abs = np.abs(arr).max()
        else:
            max_abs = np.abs(arr).max(axis=axis, keepdims=True)
        
        # 避免除以零
        max_abs = np.where(max_abs == 0, 1, max_abs)
        
        normalized = arr / max_abs
        
        stats = {"max_abs": max_abs}
        
        return normalized, stats
    
    def _log_normalize(
        self,
        arr: np.ndarray,
        base: float = np.e,
        offset: float = 1.0,
    ) -> Tuple[np.ndarray, Dict]:
        """对数归一化"""
        # 确保数据为正
        shifted = arr + offset
        shifted = np.maximum(shifted, 1e-10)
        
        if base == np.e:
            normalized = np.log(shifted)
        elif base == 10:
            normalized = np.log10(shifted)
        elif base == 2:
            normalized = np.log2(shifted)
        else:
            normalized = np.log(shifted) / np.log(base)
        
        stats = {
            "base": base,
            "offset": offset,
        }
        
        return normalized, stats
    
    def _decimal_normalize(
        self,
        arr: np.ndarray,
    ) -> Tuple[np.ndarray, Dict]:
        """小数定标归一化"""
        max_abs = np.abs(arr).max()
        
        if max_abs == 0:
            return arr.copy(), {"scale": 1}
        
        # 计算需要移动的位数
        digits = np.ceil(np.log10(max_abs + 1e-10))
        scale = 10 ** digits
        
        normalized = arr / scale
        
        stats = {"scale": scale}
        
        return normalized, stats
    
    def _percentile_normalize(
        self,
        arr: np.ndarray,
        axis: Optional[int],
        lower_percentile: float = 1.0,
        upper_percentile: float = 99.0,
    ) -> Tuple[np.ndarray, Dict]:
        """百分位归一化"""
        if axis is None:
            lower = np.percentile(arr, lower_percentile)
            upper = np.percentile(arr, upper_percentile)
        else:
            lower = np.percentile(arr, lower_percentile, axis=axis, keepdims=True)
            upper = np.percentile(arr, upper_percentile, axis=axis, keepdims=True)
        
        range_val = upper - lower
        range_val = np.where(range_val == 0, 1, range_val)
        
        # 裁剪并归一化
        clipped = np.clip(arr, lower, upper)
        normalized = (clipped - lower) / range_val
        
        stats = {
            "lower": lower,
            "upper": upper,
            "lower_percentile": lower_percentile,
            "upper_percentile": upper_percentile,
        }
        
        return normalized, stats
    
    # ==================== 批量操作 ====================
    
    def fit(
        self,
        data: Union[np.ndarray, DataContainer],
        method: NormalizationMethod = NormalizationMethod.ZSCORE,
        axis: Optional[int] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        拟合归一化参数
        
        Args:
            data: 训练数据
            method: 归一化方法
            axis: 沿哪个轴
            **kwargs: 额外参数
            
        Returns:
            统计信息
        """
        _, stats = self.normalize(data, method, axis, return_stats=True, **kwargs)
        return stats
    
    def transform(
        self,
        data: Union[np.ndarray, DataContainer],
        stats: Dict[str, Any],
    ) -> np.ndarray:
        """
        使用已有参数进行归一化
        
        Args:
            data: 输入数据
            stats: 归一化统计信息
            
        Returns:
            归一化后的数组
        """
        method = stats["method"]
        
        if isinstance(data, DataContainer):
            arr = data.to_numpy().astype(np.float64)
        else:
            arr = np.asarray(data).astype(np.float64)
        
        if method == NormalizationMethod.MINMAX:
            min_val = stats["min"]
            max_val = stats["max"]
            target_min = stats.get("target_min", 0)
            target_max = stats.get("target_max", 1)
            
            range_val = max_val - min_val
            range_val = np.where(range_val == 0, 1, range_val)
            
            normalized = (arr - min_val) / range_val
            normalized = normalized * (target_max - target_min) + target_min
            
        elif method == NormalizationMethod.ZSCORE:
            mean = stats["mean"]
            std = stats["std"]
            std = np.where(std == 0, 1, std)
            normalized = (arr - mean) / std
            
        elif method == NormalizationMethod.ROBUST:
            median = stats["median"]
            iqr = stats["iqr"]
            iqr = np.where(iqr == 0, 1, iqr)
            normalized = (arr - median) / iqr
            
        else:
            raise DataConversionError(f"不支持 transform: {method}")
        
        return normalized
    
    def fit_transform(
        self,
        data: Union[np.ndarray, DataContainer],
        method: NormalizationMethod = NormalizationMethod.ZSCORE,
        axis: Optional[int] = None,
        **kwargs
    ) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        拟合并转换
        
        Args:
            data: 输入数据
            method: 归一化方法
            axis: 沿哪个轴
            **kwargs: 额外参数
            
        Returns:
            (归一化数据, 统计信息)
        """
        return self.normalize(data, method, axis, return_stats=True, **kwargs)

