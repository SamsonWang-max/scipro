"""
数据处理
Data Processing

提供异常值检测、缺失值处理、归一化等功能。
"""

from typing import Callable, Dict, List, Optional, Tuple, Union

import numpy as np
from scipy import stats
from scipy.interpolate import interp1d
from scipy.ndimage import uniform_filter1d


class DataProcessor:
    """数据处理器"""
    
    def __init__(self):
        """初始化"""
        pass
    
    # ==================== 异常值检测 ====================
    
    def detect_outliers_iqr(
        self,
        data: np.ndarray,
        factor: float = 1.5,
    ) -> np.ndarray:
        """
        IQR 方法检测异常值
        
        Args:
            data: 数据数组
            factor: IQR 倍数
            
        Returns:
            异常值掩码（True 表示异常值）
        """
        q25 = np.percentile(data, 25)
        q75 = np.percentile(data, 75)
        iqr = q75 - q25
        
        lower_bound = q25 - factor * iqr
        upper_bound = q75 + factor * iqr
        
        return (data < lower_bound) | (data > upper_bound)
    
    def detect_outliers_zscore(
        self,
        data: np.ndarray,
        threshold: float = 3.0,
    ) -> np.ndarray:
        """
        Z-Score 方法检测异常值
        
        Args:
            data: 数据数组
            threshold: Z-Score 阈值
            
        Returns:
            异常值掩码
        """
        z_scores = np.abs(stats.zscore(data))
        return z_scores > threshold
    
    def detect_outliers_isolation(
        self,
        data: np.ndarray,
        contamination: float = 0.1,
    ) -> np.ndarray:
        """
        孤立森林检测异常值
        
        Args:
            data: 数据数组
            contamination: 异常值比例
            
        Returns:
            异常值掩码
        """
        try:
            from sklearn.ensemble import IsolationForest
            
            # 确保数据是 2D
            if data.ndim == 1:
                data_2d = data.reshape(-1, 1)
            else:
                data_2d = data
            
            iso_forest = IsolationForest(contamination=contamination, random_state=42)
            predictions = iso_forest.fit_predict(data_2d)
            
            return predictions == -1
        except ImportError:
            # 回退到 Z-Score
            return self.detect_outliers_zscore(data)
    
    def remove_outliers(
        self,
        data: np.ndarray,
        method: str = "iqr",
        **kwargs
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        移除异常值
        
        Args:
            data: 数据数组
            method: 方法 ("iqr", "zscore", "isolation")
            **kwargs: 方法参数
            
        Returns:
            (清理后的数据, 掩码)
        """
        if method == "iqr":
            mask = self.detect_outliers_iqr(data, **kwargs)
        elif method == "zscore":
            mask = self.detect_outliers_zscore(data, **kwargs)
        elif method == "isolation":
            mask = self.detect_outliers_isolation(data, **kwargs)
        else:
            raise ValueError(f"未知的方法: {method}")
        
        cleaned = data[~mask]
        return cleaned, mask
    
    # ==================== 缺失值处理 ====================
    
    def handle_missing_values(
        self,
        data: np.ndarray,
        method: str = "mean",
        value: Optional[float] = None,
    ) -> np.ndarray:
        """
        处理缺失值
        
        Args:
            data: 数据数组（NaN 表示缺失）
            method: 方法 ("mean", "median", "mode", "constant", "interpolate", "drop")
            value: 常数填充值（method="constant" 时使用）
            
        Returns:
            处理后的数据
        """
        if method == "drop":
            return data[~np.isnan(data)]
        
        if method == "mean":
            fill_value = np.nanmean(data)
        elif method == "median":
            fill_value = np.nanmedian(data)
        elif method == "mode":
            fill_value = stats.mode(data[~np.isnan(data)], keepdims=False).mode
        elif method == "constant":
            fill_value = value if value is not None else 0.0
        elif method == "interpolate":
            # 线性插值
            valid_mask = ~np.isnan(data)
            if np.sum(valid_mask) < 2:
                return data
            valid_indices = np.where(valid_mask)[0]
            valid_values = data[valid_indices]
            interp_func = interp1d(valid_indices, valid_values, kind="linear", fill_value="extrapolate")
            filled = interp_func(np.arange(len(data)))
            return filled
        else:
            raise ValueError(f"未知的方法: {method}")
        
        filled = data.copy()
        filled[np.isnan(filled)] = fill_value
        return filled
    
    # ==================== 归一化/标准化 ====================
    
    def normalize(
        self,
        data: np.ndarray,
        method: str = "minmax",
        axis: Optional[int] = None,
    ) -> np.ndarray:
        """
        归一化
        
        Args:
            data: 数据数组
            method: 方法 ("minmax", "zscore", "robust")
            axis: 计算轴
        """
        if method == "minmax":
            min_val = np.min(data, axis=axis, keepdims=True) if axis is not None else np.min(data)
            max_val = np.max(data, axis=axis, keepdims=True) if axis is not None else np.max(data)
            range_val = max_val - min_val
            range_val[range_val == 0] = 1  # 避免除以零
            return (data - min_val) / range_val
        
        elif method == "zscore":
            mean_val = np.mean(data, axis=axis, keepdims=True) if axis is not None else np.mean(data)
            std_val = np.std(data, axis=axis, keepdims=True, ddof=1) if axis is not None else np.std(data, ddof=1)
            std_val[std_val == 0] = 1
            return (data - mean_val) / std_val
        
        elif method == "robust":
            median_val = np.median(data, axis=axis, keepdims=True) if axis is not None else np.median(data)
            q75 = np.percentile(data, 75, axis=axis, keepdims=True) if axis is not None else np.percentile(data, 75)
            q25 = np.percentile(data, 25, axis=axis, keepdims=True) if axis is not None else np.percentile(data, 25)
            iqr = q75 - q25
            iqr[iqr == 0] = 1
            return (data - median_val) / iqr
        
        else:
            raise ValueError(f"未知的方法: {method}")
    
    # ==================== 数据平滑 ====================
    
    def smooth(
        self,
        data: np.ndarray,
        method: str = "moving_average",
        window_size: int = 5,
        **kwargs
    ) -> np.ndarray:
        """
        数据平滑
        
        Args:
            data: 数据数组
            method: 方法 ("moving_average", "savgol", "gaussian")
            window_size: 窗口大小
            **kwargs: 额外参数
        """
        if method == "moving_average":
            return uniform_filter1d(data, size=window_size, mode="nearest")
        
        elif method == "savgol":
            try:
                from scipy.signal import savgol_filter
                polyorder = kwargs.get("polyorder", 3)
                return savgol_filter(data, window_size, polyorder)
            except ImportError:
                return uniform_filter1d(data, size=window_size)
        
        elif method == "gaussian":
            from scipy.ndimage import gaussian_filter1d
            sigma = kwargs.get("sigma", window_size / 3)
            return gaussian_filter1d(data, sigma=sigma)
        
        else:
            raise ValueError(f"未知的方法: {method}")
    
    # ==================== 重采样与插值 ====================
    
    def resample(
        self,
        data: np.ndarray,
        new_length: int,
        method: str = "linear",
    ) -> np.ndarray:
        """
        重采样
        
        Args:
            data: 原始数据
            new_length: 新长度
            method: 插值方法 ("linear", "cubic", "nearest")
        """
        old_indices = np.linspace(0, len(data) - 1, len(data))
        new_indices = np.linspace(0, len(data) - 1, new_length)
        
        if method == "linear":
            kind = "linear"
        elif method == "cubic":
            kind = "cubic"
        elif method == "nearest":
            kind = "nearest"
        else:
            kind = "linear"
        
        interp_func = interp1d(old_indices, data, kind=kind, fill_value="extrapolate")
        return interp_func(new_indices)
    
    # ==================== 数据聚合 ====================
    
    def aggregate(
        self,
        data: np.ndarray,
        method: str = "mean",
        bins: Optional[int] = None,
        axis: Optional[int] = None,
    ) -> np.ndarray:
        """
        数据聚合
        
        Args:
            data: 数据数组
            method: 聚合方法 ("mean", "median", "sum", "max", "min", "std")
            bins: bin 数量（None 表示不分组）
            axis: 聚合轴
        """
        if bins is not None:
            # 分组聚合
            if axis is None:
                data_flat = data.flatten()
                edges = np.linspace(data_flat.min(), data_flat.max(), bins + 1)
                indices = np.digitize(data_flat, edges)
                groups = [data_flat[indices == i] for i in range(1, len(edges))]
            else:
                raise NotImplementedError("带 axis 的分组聚合未实现")
        else:
            # 直接聚合
            if method == "mean":
                return np.mean(data, axis=axis)
            elif method == "median":
                return np.median(data, axis=axis)
            elif method == "sum":
                return np.sum(data, axis=axis)
            elif method == "max":
                return np.max(data, axis=axis)
            elif method == "min":
                return np.min(data, axis=axis)
            elif method == "std":
                return np.std(data, axis=axis, ddof=1)
            else:
                raise ValueError(f"未知的方法: {method}")
        
        # 分组聚合
        if method == "mean":
            return np.array([np.mean(g) if len(g) > 0 else 0 for g in groups])
        elif method == "median":
            return np.array([np.median(g) if len(g) > 0 else 0 for g in groups])
        elif method == "sum":
            return np.array([np.sum(g) if len(g) > 0 else 0 for g in groups])
        else:
            raise ValueError(f"未知的方法: {method}")

