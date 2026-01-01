"""
计算引擎测试
Compute Engine Tests
"""

import pytest
import numpy as np

from src.core.compute_engine import (
    ComputeEngine, 
    StatisticsResult, 
    FittingResult,
    FilterType,
    InterpolationType,
)


class TestComputeEngine:
    """计算引擎测试类"""
    
    @pytest.fixture
    def engine(self):
        """创建计算引擎实例"""
        return ComputeEngine()
        
    @pytest.fixture
    def sample_data(self):
        """创建示例数据"""
        np.random.seed(42)
        return np.random.randn(100)
        
    @pytest.fixture
    def linear_data(self):
        """创建线性数据"""
        x = np.linspace(0, 10, 50)
        y = 2 * x + 3 + np.random.randn(50) * 0.5
        return x, y
        
    def test_statistics(self, engine, sample_data):
        """测试统计分析"""
        result = engine.statistics(sample_data)
        
        assert isinstance(result, StatisticsResult)
        assert result.count == 100
        assert -1 < result.mean < 1  # 标准正态分布均值接近0
        assert 0.5 < result.std < 1.5  # 标准差接近1
        
    def test_statistics_to_dict(self, engine, sample_data):
        """测试统计结果转换为字典"""
        result = engine.statistics(sample_data)
        result_dict = result.to_dict()
        
        assert "mean" in result_dict
        assert "std" in result_dict
        assert "median" in result_dict
        
    def test_gaussian_filter(self, engine):
        """测试高斯滤波"""
        data = np.array([[1, 2, 3], [4, 5, 6], [7, 8, 9]], dtype=float)
        filtered = engine.filter(data, FilterType.GAUSSIAN, sigma=1.0)
        
        assert filtered.shape == data.shape
        # 滤波后边缘值应该变化
        assert not np.allclose(filtered, data)
        
    def test_median_filter(self, engine):
        """测试中值滤波"""
        # 创建带有异常值的数据
        data = np.array([[1, 1, 1], [1, 100, 1], [1, 1, 1]], dtype=float)
        filtered = engine.filter(data, FilterType.MEDIAN, size=3)
        
        assert filtered.shape == data.shape
        # 中值滤波应该抑制异常值
        assert filtered[1, 1] < 100
        
    def test_polynomial_fit(self, engine, linear_data):
        """测试多项式拟合"""
        x, y = linear_data
        result = engine.fit_polynomial(x, y, degree=1)
        
        assert isinstance(result, FittingResult)
        assert len(result.coefficients) == 2  # 一次多项式有2个系数
        assert result.r_squared > 0.9  # 线性数据的 R² 应该较高
        
    def test_interpolation(self, engine):
        """测试插值"""
        x = np.array([0, 1, 2, 3, 4])
        y = np.array([0, 1, 4, 9, 16])  # y = x^2
        x_new = np.array([0.5, 1.5, 2.5, 3.5])
        
        y_interp = engine.interpolate(x, y, x_new, InterpolationType.LINEAR)
        
        assert len(y_interp) == len(x_new)
        
    def test_fft(self, engine):
        """测试快速傅里叶变换"""
        t = np.linspace(0, 1, 100)
        signal = np.sin(2 * np.pi * 5 * t)  # 5Hz 正弦波
        
        fft_result = engine.fft(signal)
        
        assert len(fft_result) == len(signal)
        assert np.iscomplexobj(fft_result)
        
    def test_correlation(self, engine):
        """测试相关系数"""
        x = np.array([1, 2, 3, 4, 5])
        y = np.array([2, 4, 6, 8, 10])  # 完全线性相关
        
        r, p = engine.correlation(x, y)
        
        assert abs(r - 1.0) < 1e-10  # 相关系数应该接近1
        assert p < 0.05  # p值应该显著
        
    def test_normalize_minmax(self, engine):
        """测试 Min-Max 归一化"""
        data = np.array([0, 25, 50, 75, 100])
        normalized = engine.normalize(data, method="minmax")
        
        assert normalized.min() == 0
        assert normalized.max() == 1
        
    def test_normalize_zscore(self, engine):
        """测试 Z-Score 归一化"""
        data = np.array([1, 2, 3, 4, 5], dtype=float)
        normalized = engine.normalize(data, method="zscore")
        
        assert abs(np.mean(normalized)) < 1e-10  # 均值接近0
        assert abs(np.std(normalized) - 1) < 1e-10  # 标准差接近1
        
    def test_histogram(self, engine, sample_data):
        """测试直方图计算"""
        counts, edges = engine.histogram(sample_data, bins=10)
        
        assert len(counts) == 10
        assert len(edges) == 11
        assert sum(counts) == len(sample_data)

