"""
计算引擎
Compute Engine

负责数值计算、统计分析、图像处理等核心计算功能
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum, auto
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

import numpy as np
from scipy import stats, ndimage, signal
from scipy.interpolate import interp1d, interp2d

from src.utils.logger import get_logger, LoggerMixin

logger = get_logger(__name__)


class FilterType(Enum):
    """滤波器类型"""
    GAUSSIAN = auto()
    MEDIAN = auto()
    BILATERAL = auto()
    SOBEL = auto()
    LAPLACIAN = auto()
    LOWPASS = auto()
    HIGHPASS = auto()


class InterpolationType(Enum):
    """插值类型"""
    LINEAR = "linear"
    CUBIC = "cubic"
    QUADRATIC = "quadratic"
    NEAREST = "nearest"


@dataclass
class StatisticsResult:
    """统计结果"""
    mean: float
    std: float
    median: float
    min: float
    max: float
    q1: float  # 25% 分位数
    q3: float  # 75% 分位数
    skewness: float
    kurtosis: float
    count: int
    
    def to_dict(self) -> Dict[str, float]:
        """转换为字典"""
        return {
            "mean": self.mean,
            "std": self.std,
            "median": self.median,
            "min": self.min,
            "max": self.max,
            "q1": self.q1,
            "q3": self.q3,
            "skewness": self.skewness,
            "kurtosis": self.kurtosis,
            "count": self.count,
        }


@dataclass
class FittingResult:
    """拟合结果"""
    coefficients: np.ndarray
    covariance: Optional[np.ndarray]
    residuals: np.ndarray
    r_squared: float
    rmse: float
    
    
class ComputeTask(ABC):
    """
    计算任务基类
    
    定义计算任务的通用接口
    """
    
    @property
    @abstractmethod
    def name(self) -> str:
        """任务名称"""
        pass
    
    @abstractmethod
    def execute(self, data: Any, **kwargs) -> Any:
        """执行计算"""
        pass


class StatisticsTask(ComputeTask):
    """统计分析任务"""
    
    @property
    def name(self) -> str:
        return "statistics"
    
    def execute(self, data: np.ndarray, **kwargs) -> StatisticsResult:
        """
        执行统计分析
        
        Args:
            data: 输入数据
            
        Returns:
            统计结果
        """
        data = np.asarray(data).flatten()
        data = data[~np.isnan(data)]  # 移除 NaN
        
        return StatisticsResult(
            mean=float(np.mean(data)),
            std=float(np.std(data)),
            median=float(np.median(data)),
            min=float(np.min(data)),
            max=float(np.max(data)),
            q1=float(np.percentile(data, 25)),
            q3=float(np.percentile(data, 75)),
            skewness=float(stats.skew(data)),
            kurtosis=float(stats.kurtosis(data)),
            count=len(data),
        )


class FilterTask(ComputeTask):
    """滤波任务"""
    
    @property
    def name(self) -> str:
        return "filter"
    
    def execute(
        self,
        data: np.ndarray,
        filter_type: FilterType = FilterType.GAUSSIAN,
        **kwargs
    ) -> np.ndarray:
        """
        执行滤波
        
        Args:
            data: 输入数据
            filter_type: 滤波器类型
            **kwargs: 滤波器参数
            
        Returns:
            滤波后的数据
        """
        data = np.asarray(data)
        
        if filter_type == FilterType.GAUSSIAN:
            sigma = kwargs.get("sigma", 1.0)
            return ndimage.gaussian_filter(data, sigma=sigma)
            
        elif filter_type == FilterType.MEDIAN:
            size = kwargs.get("size", 3)
            return ndimage.median_filter(data, size=size)
            
        elif filter_type == FilterType.SOBEL:
            axis = kwargs.get("axis", 0)
            return ndimage.sobel(data, axis=axis)
            
        elif filter_type == FilterType.LAPLACIAN:
            return ndimage.laplace(data)
            
        else:
            raise ValueError(f"不支持的滤波器类型: {filter_type}")


class InterpolationTask(ComputeTask):
    """插值任务"""
    
    @property
    def name(self) -> str:
        return "interpolation"
    
    def execute(
        self,
        x: np.ndarray,
        y: np.ndarray,
        x_new: np.ndarray,
        kind: InterpolationType = InterpolationType.LINEAR,
        **kwargs
    ) -> np.ndarray:
        """
        执行一维插值
        
        Args:
            x: 原始 x 坐标
            y: 原始 y 值
            x_new: 新的 x 坐标
            kind: 插值类型
            
        Returns:
            插值后的 y 值
        """
        f = interp1d(x, y, kind=kind.value, **kwargs)
        return f(x_new)


class FittingTask(ComputeTask):
    """曲线拟合任务"""
    
    @property
    def name(self) -> str:
        return "fitting"
    
    def execute(
        self,
        x: np.ndarray,
        y: np.ndarray,
        degree: int = 1,
        **kwargs
    ) -> FittingResult:
        """
        执行多项式拟合
        
        Args:
            x: x 数据
            y: y 数据
            degree: 多项式阶数
            
        Returns:
            拟合结果
        """
        x = np.asarray(x)
        y = np.asarray(y)
        
        # 多项式拟合
        coeffs, cov = np.polyfit(x, y, degree, cov=True)
        
        # 计算拟合值和残差
        y_fit = np.polyval(coeffs, x)
        residuals = y - y_fit
        
        # 计算 R²
        ss_res = np.sum(residuals ** 2)
        ss_tot = np.sum((y - np.mean(y)) ** 2)
        r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
        
        # 计算 RMSE
        rmse = np.sqrt(np.mean(residuals ** 2))
        
        return FittingResult(
            coefficients=coeffs,
            covariance=cov,
            residuals=residuals,
            r_squared=r_squared,
            rmse=rmse,
        )


class ComputeEngine(LoggerMixin):
    """
    计算引擎
    
    管理和执行各种计算任务
    """
    
    def __init__(self):
        """初始化计算引擎"""
        self._tasks: Dict[str, ComputeTask] = {}
        self._custom_functions: Dict[str, Callable] = {}
        
        # 注册内置任务
        self._register_builtin_tasks()
        
        self.logger.info("计算引擎初始化完成")
        
    def _register_builtin_tasks(self) -> None:
        """注册内置计算任务"""
        self.register_task(StatisticsTask())
        self.register_task(FilterTask())
        self.register_task(InterpolationTask())
        self.register_task(FittingTask())
        
    def register_task(self, task: ComputeTask) -> None:
        """
        注册计算任务
        
        Args:
            task: 计算任务实例
        """
        self._tasks[task.name] = task
        self.logger.debug(f"注册计算任务: {task.name}")
        
    def register_function(self, name: str, func: Callable) -> None:
        """
        注册自定义函数
        
        Args:
            name: 函数名称
            func: 函数对象
        """
        self._custom_functions[name] = func
        self.logger.debug(f"注册自定义函数: {name}")
        
    def execute(self, task_name: str, *args, **kwargs) -> Any:
        """
        执行计算任务
        
        Args:
            task_name: 任务名称
            *args: 位置参数
            **kwargs: 关键字参数
            
        Returns:
            计算结果
        """
        if task_name in self._tasks:
            task = self._tasks[task_name]
            self.logger.debug(f"执行任务: {task_name}")
            return task.execute(*args, **kwargs)
        elif task_name in self._custom_functions:
            func = self._custom_functions[task_name]
            self.logger.debug(f"执行自定义函数: {task_name}")
            return func(*args, **kwargs)
        else:
            raise ValueError(f"未知的任务或函数: {task_name}")
            
    # 便捷方法
    
    def statistics(self, data: np.ndarray) -> StatisticsResult:
        """计算统计信息"""
        return self.execute("statistics", data)
        
    def filter(
        self, 
        data: np.ndarray, 
        filter_type: FilterType = FilterType.GAUSSIAN,
        **kwargs
    ) -> np.ndarray:
        """应用滤波器"""
        return self.execute("filter", data, filter_type=filter_type, **kwargs)
        
    def interpolate(
        self,
        x: np.ndarray,
        y: np.ndarray,
        x_new: np.ndarray,
        kind: InterpolationType = InterpolationType.LINEAR,
    ) -> np.ndarray:
        """一维插值"""
        return self.execute("interpolation", x, y, x_new, kind=kind)
        
    def fit_polynomial(
        self,
        x: np.ndarray,
        y: np.ndarray,
        degree: int = 1,
    ) -> FittingResult:
        """多项式拟合"""
        return self.execute("fitting", x, y, degree=degree)
        
    def fft(self, data: np.ndarray) -> np.ndarray:
        """快速傅里叶变换"""
        return np.fft.fft(data)
        
    def ifft(self, data: np.ndarray) -> np.ndarray:
        """逆快速傅里叶变换"""
        return np.fft.ifft(data)
        
    def fft2(self, data: np.ndarray) -> np.ndarray:
        """二维快速傅里叶变换"""
        return np.fft.fft2(data)
        
    def correlation(self, x: np.ndarray, y: np.ndarray) -> Tuple[float, float]:
        """
        计算相关系数
        
        Returns:
            (相关系数, p值)
        """
        return stats.pearsonr(x, y)
        
    def normalize(
        self, 
        data: np.ndarray, 
        method: str = "minmax"
    ) -> np.ndarray:
        """
        数据归一化
        
        Args:
            data: 输入数据
            method: 归一化方法 ("minmax", "zscore", "l2")
            
        Returns:
            归一化后的数据
        """
        data = np.asarray(data, dtype=float)
        
        if method == "minmax":
            min_val = np.min(data)
            max_val = np.max(data)
            if max_val - min_val > 0:
                return (data - min_val) / (max_val - min_val)
            return data
            
        elif method == "zscore":
            mean = np.mean(data)
            std = np.std(data)
            if std > 0:
                return (data - mean) / std
            return data - mean
            
        elif method == "l2":
            norm = np.linalg.norm(data)
            if norm > 0:
                return data / norm
            return data
            
        else:
            raise ValueError(f"未知的归一化方法: {method}")
            
    def histogram(
        self, 
        data: np.ndarray, 
        bins: Union[int, np.ndarray] = 50
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        计算直方图
        
        Returns:
            (频数, 边界)
        """
        return np.histogram(data, bins=bins)

