"""
时序数据模型
Time Series Data Model

支持时间序列数据的存储和操作。
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum, auto
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd

from .base import DataContainer, DataMetadata, DataType, DataValidationError


class TimeUnit(Enum):
    """时间单位"""
    NANOSECOND = "ns"
    MICROSECOND = "us"
    MILLISECOND = "ms"
    SECOND = "s"
    MINUTE = "min"
    HOUR = "h"
    DAY = "D"
    WEEK = "W"
    MONTH = "M"
    YEAR = "Y"


class SamplingType(Enum):
    """采样类型"""
    REGULAR = auto()    # 规则采样
    IRREGULAR = auto()  # 不规则采样


@dataclass
class TimePoint:
    """
    时间点
    
    Attributes:
        timestamp: 时间戳
        index: 索引
        value: 值
        metadata: 元数据
    """
    timestamp: datetime
    index: int
    value: Optional[Any] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp.isoformat(),
            "index": self.index,
            "value": self.value,
            "metadata": self.metadata,
        }


@dataclass
class TimeSeriesMetadata(DataMetadata):
    """
    时序数据特定元数据
    """
    # 时间信息
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    duration: Optional[timedelta] = None
    
    # 采样信息
    sampling_type: SamplingType = SamplingType.REGULAR
    sampling_rate: Optional[float] = None  # Hz
    sampling_interval: Optional[float] = None  # 秒
    time_unit: TimeUnit = TimeUnit.SECOND
    
    # 数据信息
    num_samples: int = 0
    num_channels: int = 1
    channel_names: List[str] = field(default_factory=list)
    
    # 统计信息
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    mean_value: Optional[float] = None
    
    def to_dict(self) -> Dict[str, Any]:
        base_dict = super().to_dict()
        base_dict.update({
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration": self.duration.total_seconds() if self.duration else None,
            "sampling_type": self.sampling_type.name,
            "sampling_rate": self.sampling_rate,
            "sampling_interval": self.sampling_interval,
            "time_unit": self.time_unit.value,
            "num_samples": self.num_samples,
            "num_channels": self.num_channels,
            "channel_names": self.channel_names,
            "min_value": self.min_value,
            "max_value": self.max_value,
            "mean_value": self.mean_value,
        })
        return base_dict


class TimeSeriesData(DataContainer):
    """
    时序数据容器
    
    支持单变量和多变量时间序列的存储和操作。
    
    数据格式:
        - 单变量: (N,) - N 个时间点
        - 多变量: (N, C) - N 个时间点，C 个通道/变量
    
    Examples:
        >>> # 创建时序数据
        >>> t = np.linspace(0, 10, 1000)
        >>> values = np.sin(2 * np.pi * t)
        >>> ts = TimeSeriesData(
        ...     values=values,
        ...     timestamps=t,
        ...     sampling_rate=100.0
        ... )
        >>> 
        >>> # 重采样
        >>> resampled = ts.resample(target_rate=50.0)
    """
    
    def __init__(
        self,
        values: Optional[np.ndarray] = None,
        timestamps: Optional[Union[np.ndarray, List[datetime]]] = None,
        metadata: Optional[TimeSeriesMetadata] = None,
        sampling_rate: Optional[float] = None,
        channel_names: Optional[List[str]] = None,
    ):
        """
        初始化时序数据
        
        Args:
            values: 数值数组，形状为 (N,) 或 (N, C)
            timestamps: 时间戳数组或日期时间列表
            metadata: 元数据
            sampling_rate: 采样率 (Hz)
            channel_names: 通道名称列表
        """
        super().__init__(
            data=values,
            metadata=metadata or TimeSeriesMetadata(),
            data_type=DataType.TIMESERIES,
        )
        
        self._timestamps: Optional[np.ndarray] = None
        self._datetime_index: Optional[pd.DatetimeIndex] = None
        
        if values is not None:
            self._init_from_data(values, timestamps, sampling_rate, channel_names)
    
    def _init_from_data(
        self,
        values: np.ndarray,
        timestamps: Optional[Union[np.ndarray, List[datetime]]],
        sampling_rate: Optional[float],
        channel_names: Optional[List[str]],
    ) -> None:
        """从数据初始化"""
        # 确定维度
        if values.ndim == 1:
            num_samples = len(values)
            num_channels = 1
        elif values.ndim == 2:
            num_samples, num_channels = values.shape
        else:
            raise DataValidationError(f"时序数据维度必须为 1 或 2，当前: {values.ndim}")
        
        # 处理时间戳
        if timestamps is not None:
            if isinstance(timestamps, (list, tuple)):
                if isinstance(timestamps[0], datetime):
                    self._datetime_index = pd.DatetimeIndex(timestamps)
                    self._timestamps = np.arange(num_samples)
                else:
                    self._timestamps = np.array(timestamps)
            else:
                self._timestamps = np.array(timestamps)
        else:
            # 根据采样率生成时间戳
            if sampling_rate:
                self._timestamps = np.arange(num_samples) / sampling_rate
            else:
                self._timestamps = np.arange(num_samples, dtype=float)
        
        # 推断采样类型和采样率
        if sampling_rate:
            sampling_type = SamplingType.REGULAR
            sampling_interval = 1.0 / sampling_rate
        elif len(self._timestamps) > 1:
            diffs = np.diff(self._timestamps)
            if np.std(diffs) / np.mean(diffs) < 0.01:
                sampling_type = SamplingType.REGULAR
                sampling_interval = np.mean(diffs)
                sampling_rate = 1.0 / sampling_interval if sampling_interval > 0 else None
            else:
                sampling_type = SamplingType.IRREGULAR
                sampling_interval = None
        else:
            sampling_type = SamplingType.IRREGULAR
            sampling_interval = None
        
        # 通道名称
        if channel_names is None:
            channel_names = [f"Channel_{i}" for i in range(num_channels)]
        
        # 更新元数据
        if isinstance(self._metadata, TimeSeriesMetadata):
            self._metadata.num_samples = num_samples
            self._metadata.num_channels = num_channels
            self._metadata.channel_names = channel_names
            self._metadata.sampling_type = sampling_type
            self._metadata.sampling_rate = sampling_rate
            self._metadata.sampling_interval = sampling_interval
            self._metadata.min_value = float(np.min(values))
            self._metadata.max_value = float(np.max(values))
            self._metadata.mean_value = float(np.mean(values))
            
            if self._datetime_index is not None:
                self._metadata.start_time = self._datetime_index[0].to_pydatetime()
                self._metadata.end_time = self._datetime_index[-1].to_pydatetime()
                self._metadata.duration = self._metadata.end_time - self._metadata.start_time
    
    # ==================== 属性 ====================
    
    @property
    def shape(self) -> Tuple[int, ...]:
        """获取数据形状"""
        if self._data is None:
            return (0,)
        return self._data.shape
    
    @property
    def dtype(self) -> np.dtype:
        """获取数据类型"""
        if self._data is None:
            return np.dtype(np.float64)
        return self._data.dtype
    
    @property
    def size_bytes(self) -> int:
        """获取内存占用"""
        if self._data is None:
            return 0
        size = self._data.nbytes
        if self._timestamps is not None:
            size += self._timestamps.nbytes
        return size
    
    @property
    def num_samples(self) -> int:
        """获取样本数"""
        if isinstance(self._metadata, TimeSeriesMetadata):
            return self._metadata.num_samples
        return 0
    
    @property
    def num_channels(self) -> int:
        """获取通道数"""
        if isinstance(self._metadata, TimeSeriesMetadata):
            return self._metadata.num_channels
        return 1
    
    @property
    def sampling_rate(self) -> Optional[float]:
        """获取采样率"""
        if isinstance(self._metadata, TimeSeriesMetadata):
            return self._metadata.sampling_rate
        return None
    
    @property
    def timestamps(self) -> Optional[np.ndarray]:
        """获取时间戳数组"""
        return self._timestamps
    
    @property
    def datetime_index(self) -> Optional[pd.DatetimeIndex]:
        """获取日期时间索引"""
        return self._datetime_index
    
    @property
    def channel_names(self) -> List[str]:
        """获取通道名称"""
        if isinstance(self._metadata, TimeSeriesMetadata):
            return self._metadata.channel_names
        return []
    
    @property
    def duration(self) -> float:
        """获取持续时间（秒）"""
        if self._timestamps is None or len(self._timestamps) < 2:
            return 0.0
        return float(self._timestamps[-1] - self._timestamps[0])
    
    # ==================== 实现抽象方法 ====================
    
    def validate(self) -> bool:
        """验证时序数据"""
        if self._data is None:
            return False
        
        if not isinstance(self._data, np.ndarray):
            return False
        
        if self._data.ndim not in (1, 2):
            return False
        
        if self._timestamps is not None:
            if len(self._timestamps) != len(self._data):
                return False
        
        return True
    
    def to_numpy(self) -> np.ndarray:
        """转换为 NumPy 数组"""
        if self._data is None:
            raise DataValidationError("时序数据未加载")
        return self._data.copy()
    
    def copy(self) -> "TimeSeriesData":
        """创建深拷贝"""
        new_data = self._data.copy() if self._data is not None else None
        new_timestamps = self._timestamps.copy() if self._timestamps is not None else None
        new_metadata = TimeSeriesMetadata(**self._metadata.to_dict()) if isinstance(self._metadata, TimeSeriesMetadata) else None
        
        new_ts = TimeSeriesData(
            values=new_data,
            timestamps=new_timestamps,
            metadata=new_metadata,
        )
        new_ts._datetime_index = self._datetime_index.copy() if self._datetime_index is not None else None
        
        return new_ts
    
    def get_summary(self) -> Dict[str, Any]:
        """获取时序数据摘要"""
        return {
            "type": "TimeSeriesData",
            "name": self.name,
            "samples": self.num_samples,
            "channels": self.num_channels,
            "duration": f"{self.duration:.2f} s",
            "sampling_rate": f"{self.sampling_rate:.2f} Hz" if self.sampling_rate else "irregular",
            "dtype": str(self.dtype),
            "memory": f"{self.size_bytes / 1024:.2f} KB",
        }
    
    # ==================== 时序数据操作方法 ====================
    
    def get_channel(self, index: Union[int, str]) -> np.ndarray:
        """
        获取指定通道
        
        Args:
            index: 通道索引或名称
            
        Returns:
            通道数据
        """
        if self._data is None:
            raise DataValidationError("时序数据未加载")
        
        if isinstance(index, str):
            if index in self.channel_names:
                index = self.channel_names.index(index)
            else:
                raise KeyError(f"通道不存在: {index}")
        
        if self._data.ndim == 1:
            if index != 0:
                raise IndexError(f"通道索引超出范围: {index}")
            return self._data.copy()
        else:
            return self._data[:, index].copy()
    
    def get_segment(
        self,
        start: Union[int, float, datetime],
        end: Union[int, float, datetime],
    ) -> "TimeSeriesData":
        """
        获取时间段
        
        Args:
            start: 起始时间（索引、时间戳或日期时间）
            end: 结束时间
            
        Returns:
            时间段数据
        """
        if self._data is None:
            raise DataValidationError("时序数据未加载")
        
        # 转换为索引
        if isinstance(start, datetime) and self._datetime_index is not None:
            start_idx = self._datetime_index.searchsorted(start)
        elif isinstance(start, (int, np.integer)):
            start_idx = start
        else:
            start_idx = np.searchsorted(self._timestamps, start)
        
        if isinstance(end, datetime) and self._datetime_index is not None:
            end_idx = self._datetime_index.searchsorted(end)
        elif isinstance(end, (int, np.integer)):
            end_idx = end
        else:
            end_idx = np.searchsorted(self._timestamps, end)
        
        segment_data = self._data[start_idx:end_idx].copy()
        segment_timestamps = self._timestamps[start_idx:end_idx].copy() if self._timestamps is not None else None
        
        return TimeSeriesData(
            values=segment_data,
            timestamps=segment_timestamps,
            sampling_rate=self.sampling_rate,
            channel_names=self.channel_names,
        )
    
    def resample(
        self,
        target_rate: float,
        method: str = "linear",
    ) -> "TimeSeriesData":
        """
        重采样
        
        Args:
            target_rate: 目标采样率 (Hz)
            method: 插值方法 (linear, nearest, cubic)
            
        Returns:
            重采样后的时序数据
        """
        from scipy import interpolate
        
        if self._data is None:
            raise DataValidationError("时序数据未加载")
        
        if self._timestamps is None:
            raise DataValidationError("缺少时间戳信息")
        
        # 计算新的时间戳
        new_timestamps = np.arange(
            self._timestamps[0],
            self._timestamps[-1],
            1.0 / target_rate,
        )
        
        # 插值
        if self._data.ndim == 1:
            f = interpolate.interp1d(self._timestamps, self._data, kind=method)
            new_data = f(new_timestamps)
        else:
            new_data = np.zeros((len(new_timestamps), self.num_channels))
            for i in range(self.num_channels):
                f = interpolate.interp1d(self._timestamps, self._data[:, i], kind=method)
                new_data[:, i] = f(new_timestamps)
        
        return TimeSeriesData(
            values=new_data,
            timestamps=new_timestamps,
            sampling_rate=target_rate,
            channel_names=self.channel_names,
        )
    
    def filter(
        self,
        low_freq: Optional[float] = None,
        high_freq: Optional[float] = None,
        order: int = 4,
    ) -> "TimeSeriesData":
        """
        滤波
        
        Args:
            low_freq: 低频截止频率 (Hz) - 高通
            high_freq: 高频截止频率 (Hz) - 低通
            order: 滤波器阶数
            
        Returns:
            滤波后的时序数据
        """
        from scipy import signal
        
        if self._data is None:
            raise DataValidationError("时序数据未加载")
        
        if self.sampling_rate is None:
            raise DataValidationError("采样率未知，无法滤波")
        
        nyquist = self.sampling_rate / 2
        
        if low_freq and high_freq:
            # 带通滤波
            btype = "bandpass"
            Wn = [low_freq / nyquist, high_freq / nyquist]
        elif low_freq:
            # 高通滤波
            btype = "highpass"
            Wn = low_freq / nyquist
        elif high_freq:
            # 低通滤波
            btype = "lowpass"
            Wn = high_freq / nyquist
        else:
            return self.copy()
        
        b, a = signal.butter(order, Wn, btype=btype)
        
        if self._data.ndim == 1:
            filtered = signal.filtfilt(b, a, self._data)
        else:
            filtered = np.zeros_like(self._data)
            for i in range(self.num_channels):
                filtered[:, i] = signal.filtfilt(b, a, self._data[:, i])
        
        new_ts = self.copy()
        new_ts._data = filtered
        return new_ts
    
    def normalize(self, method: str = "zscore") -> "TimeSeriesData":
        """
        归一化
        
        Args:
            method: 归一化方法 (zscore, minmax, robust)
            
        Returns:
            归一化后的时序数据
        """
        if self._data is None:
            raise DataValidationError("时序数据未加载")
        
        if method == "zscore":
            mean = np.mean(self._data, axis=0)
            std = np.std(self._data, axis=0)
            std[std == 0] = 1
            normalized = (self._data - mean) / std
            
        elif method == "minmax":
            min_val = np.min(self._data, axis=0)
            max_val = np.max(self._data, axis=0)
            range_val = max_val - min_val
            range_val[range_val == 0] = 1
            normalized = (self._data - min_val) / range_val
            
        elif method == "robust":
            median = np.median(self._data, axis=0)
            q1 = np.percentile(self._data, 25, axis=0)
            q3 = np.percentile(self._data, 75, axis=0)
            iqr = q3 - q1
            iqr[iqr == 0] = 1
            normalized = (self._data - median) / iqr
            
        else:
            raise ValueError(f"未知的归一化方法: {method}")
        
        new_ts = self.copy()
        new_ts._data = normalized
        return new_ts
    
    def compute_fft(self) -> Tuple[np.ndarray, np.ndarray]:
        """
        计算 FFT
        
        Returns:
            (频率, 幅度)
        """
        if self._data is None:
            raise DataValidationError("时序数据未加载")
        
        if self.sampling_rate is None:
            raise DataValidationError("采样率未知")
        
        n = self.num_samples
        freqs = np.fft.rfftfreq(n, 1.0 / self.sampling_rate)
        
        if self._data.ndim == 1:
            fft_values = np.abs(np.fft.rfft(self._data))
        else:
            fft_values = np.zeros((len(freqs), self.num_channels))
            for i in range(self.num_channels):
                fft_values[:, i] = np.abs(np.fft.rfft(self._data[:, i]))
        
        return freqs, fft_values
    
    def to_dataframe(self) -> pd.DataFrame:
        """转换为 DataFrame"""
        if self._data is None:
            raise DataValidationError("时序数据未加载")
        
        if self._data.ndim == 1:
            data = {"value": self._data}
        else:
            data = {name: self._data[:, i] for i, name in enumerate(self.channel_names)}
        
        if self._datetime_index is not None:
            index = self._datetime_index
        elif self._timestamps is not None:
            index = self._timestamps
        else:
            index = None
        
        return pd.DataFrame(data, index=index)

