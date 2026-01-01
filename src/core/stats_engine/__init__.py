"""
统计计算引擎模块
Statistics Engine Module

提供完整的统计分析功能，包括描述统计、假设检验、性能评估等。
"""

from .descriptive import DescriptiveStats
from .hypothesis import HypothesisTest
from .curves import CurveCalculator
from .experiment_analysis import ExperimentAnalyzer
from .data_processing import DataProcessor

__all__ = [
    "DescriptiveStats",
    "HypothesisTest",
    "CurveCalculator",
    "ExperimentAnalyzer",
    "DataProcessor",
]

