"""
智能辅助功能模块
Smart Assistant Module

提供智能化的辅助功能
"""

from .auto_layout import AutoLayoutAdvisor
from .color_optimizer import ColorOptimizer
from .quality_checker import QualityChecker, CheckResult, CheckSeverity
from .chart_recommender import ChartRecommender
from .template_matcher import TemplateMatcher
from .smart_annotation import SmartAnnotator
from .check_report import CheckReportGenerator

__all__ = [
    "AutoLayoutAdvisor",
    "ColorOptimizer",
    "QualityChecker",
    "CheckResult",
    "CheckSeverity",
    "ChartRecommender",
    "TemplateMatcher",
    "SmartAnnotator",
    "CheckReportGenerator",
]

