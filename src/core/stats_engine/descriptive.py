"""
描述统计
Descriptive Statistics

提供均值、中位数、标准差等描述性统计量计算。
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple, Union

import numpy as np
from scipy import stats


@dataclass
class StatisticalResult:
    """统计结果"""
    value: float
    confidence_interval: Optional[Tuple[float, float]] = None
    p_value: Optional[float] = None
    std_error: Optional[float] = None
    sample_size: Optional[int] = None
    metadata: Dict = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "value": self.value,
            "confidence_interval": self.confidence_interval,
            "p_value": self.p_value,
            "std_error": self.std_error,
            "sample_size": self.sample_size,
            "metadata": self.metadata,
        }


class DescriptiveStats:
    """
    描述统计类
    
    提供各种描述性统计量计算。
    """
    
    def __init__(self, precision: int = 4):
        """
        初始化
        
        Args:
            precision: 数值精度（小数位数）
        """
        self._precision = precision
    
    # ==================== 中心趋势 ====================
    
    def mean(
        self,
        data: np.ndarray,
        axis: Optional[int] = None,
        confidence: float = 0.95,
    ) -> Union[float, np.ndarray, StatisticalResult]:
        """
        计算均值
        
        Args:
            data: 数据数组
            axis: 计算轴（None 表示全局）
            confidence: 置信水平
            
        Returns:
            均值或统计结果
        """
        mean_val = np.mean(data, axis=axis)
        
        if axis is None:
            # 计算置信区间
            std_err = self.std_error(data, axis=axis)
            ci = self._confidence_interval(mean_val, std_err, len(data), confidence)
            
            return StatisticalResult(
                value=float(mean_val),
                confidence_interval=ci,
                std_error=float(std_err),
                sample_size=len(data),
            )
        
        return mean_val
    
    def median(
        self,
        data: np.ndarray,
        axis: Optional[int] = None,
    ) -> Union[float, np.ndarray]:
        """计算中位数"""
        return np.median(data, axis=axis)
    
    def mode(
        self,
        data: np.ndarray,
        axis: Optional[int] = None,
    ) -> Union[float, np.ndarray]:
        """计算众数"""
        result = stats.mode(data, axis=axis, keepdims=False)
        return result.mode
    
    # ==================== 离散程度 ====================
    
    def std(
        self,
        data: np.ndarray,
        axis: Optional[int] = None,
        ddof: int = 0,
    ) -> Union[float, np.ndarray]:
        """计算标准差"""
        return np.std(data, axis=axis, ddof=ddof)
    
    def var(
        self,
        data: np.ndarray,
        axis: Optional[int] = None,
        ddof: int = 0,
    ) -> Union[float, np.ndarray]:
        """计算方差"""
        return np.var(data, axis=axis, ddof=ddof)
    
    def std_error(
        self,
        data: np.ndarray,
        axis: Optional[int] = None,
    ) -> Union[float, np.ndarray]:
        """计算标准误"""
        std_val = self.std(data, axis=axis, ddof=1)
        
        if axis is None:
            n = len(data)
        else:
            n = data.shape[axis]
        
        return std_val / np.sqrt(n)
    
    def range(self, data: np.ndarray, axis: Optional[int] = None) -> Union[float, np.ndarray]:
        """计算范围（最大值 - 最小值）"""
        return np.max(data, axis=axis) - np.min(data, axis=axis)
    
    def iqr(
        self,
        data: np.ndarray,
        axis: Optional[int] = None,
    ) -> Union[float, np.ndarray]:
        """计算四分位距（IQR）"""
        q75 = np.percentile(data, 75, axis=axis)
        q25 = np.percentile(data, 25, axis=axis)
        return q75 - q25
    
    # ==================== 分位数 ====================
    
    def quantile(
        self,
        data: np.ndarray,
        q: Union[float, List[float]] = 0.5,
        axis: Optional[int] = None,
    ) -> Union[float, np.ndarray]:
        """
        计算分位数
        
        Args:
            data: 数据数组
            q: 分位数（0-1）或分位数列表
            axis: 计算轴
            
        Returns:
            分位数
        """
        return np.percentile(data, np.array(q) * 100, axis=axis)
    
    def quartiles(
        self,
        data: np.ndarray,
        axis: Optional[int] = None,
    ) -> Dict[str, Union[float, np.ndarray]]:
        """计算四分位数"""
        return {
            "q25": self.quantile(data, 0.25, axis),
            "q50": self.quantile(data, 0.50, axis),
            "q75": self.quantile(data, 0.75, axis),
        }
    
    # ==================== 最值 ====================
    
    def min(self, data: np.ndarray, axis: Optional[int] = None) -> Union[float, np.ndarray]:
        """最小值"""
        return np.min(data, axis=axis)
    
    def max(self, data: np.ndarray, axis: Optional[int] = None) -> Union[float, np.ndarray]:
        """最大值"""
        return np.max(data, axis=axis)
    
    # ==================== 形状统计 ====================
    
    def skewness(
        self,
        data: np.ndarray,
        axis: Optional[int] = None,
    ) -> Union[float, np.ndarray]:
        """计算偏度"""
        return stats.skew(data, axis=axis)
    
    def kurtosis(
        self,
        data: np.ndarray,
        axis: Optional[int] = None,
        fisher: bool = True,
    ) -> Union[float, np.ndarray]:
        """
        计算峰度
        
        Args:
            data: 数据数组
            axis: 计算轴
            fisher: True 表示 Fisher 定义（正态分布=0），False 表示 Pearson 定义（正态分布=3）
        """
        return stats.kurtosis(data, axis=axis, fisher=fisher)
    
    # ==================== 置信区间 ====================
    
    def confidence_interval(
        self,
        data: np.ndarray,
        confidence: float = 0.95,
        method: str = "t",
    ) -> Tuple[float, float]:
        """
        计算置信区间
        
        Args:
            data: 数据数组
            confidence: 置信水平
            method: 方法 ("t" 或 "z")
            
        Returns:
            (下界, 上界)
        """
        mean_val = np.mean(data)
        std_err = self.std_error(data)
        n = len(data)
        
        if method == "t":
            alpha = 1 - confidence
            t_critical = stats.t.ppf(1 - alpha/2, df=n-1)
            margin = t_critical * std_err
        else:  # z
            alpha = 1 - confidence
            z_critical = stats.norm.ppf(1 - alpha/2)
            margin = z_critical * std_err
        
        return (mean_val - margin, mean_val + margin)
    
    def _confidence_interval(
        self,
        mean: float,
        std_error: float,
        n: int,
        confidence: float,
        method: str = "t",
    ) -> Tuple[float, float]:
        """计算置信区间（辅助方法）"""
        alpha = 1 - confidence
        
        if method == "t":
            t_critical = stats.t.ppf(1 - alpha/2, df=n-1)
            margin = t_critical * std_error
        else:
            z_critical = stats.norm.ppf(1 - alpha/2)
            margin = z_critical * std_error
        
        return (mean - margin, mean + margin)
    
    # ==================== 完整统计摘要 ====================
    
    def summary(
        self,
        data: np.ndarray,
        confidence: float = 0.95,
    ) -> Dict[str, Union[float, Tuple[float, float]]]:
        """
        计算完整统计摘要
        
        Args:
            data: 数据数组
            confidence: 置信水平
            
        Returns:
            统计摘要字典
        """
        data_flat = data.flatten()
        
        mean_result = self.mean(data_flat, confidence=confidence)
        mean_val = mean_result.value if isinstance(mean_result, StatisticalResult) else mean_result
        
        return {
            "count": len(data_flat),
            "mean": mean_val,
            "std": float(self.std(data_flat, ddof=1)),
            "std_error": float(self.std_error(data_flat)),
            "min": float(self.min(data_flat)),
            "q25": float(self.quantile(data_flat, 0.25)),
            "median": float(self.median(data_flat)),
            "q75": float(self.quantile(data_flat, 0.75)),
            "max": float(self.max(data_flat)),
            "range": float(self.range(data_flat)),
            "iqr": float(self.iqr(data_flat)),
            "skewness": float(self.skewness(data_flat)),
            "kurtosis": float(self.kurtosis(data_flat)),
            "confidence_interval": mean_result.confidence_interval if isinstance(mean_result, StatisticalResult) else None,
        }

