"""
图表推荐器
Chart Recommender

根据数据特征推荐合适的图表类型
"""

from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ChartType(Enum):
    """图表类型"""
    LINE = "line"
    BAR = "bar"
    SCATTER = "scatter"
    PIE = "pie"
    HEATMAP = "heatmap"
    BOX = "box"
    VIOLIN = "violin"
    HISTOGRAM = "histogram"
    AREA = "area"
    RADAR = "radar"


@dataclass
class ChartRecommendation:
    """图表推荐"""
    chart_type: ChartType
    score: float  # 推荐分数（0-1）
    reason: str
    config_suggestions: Dict[str, Any] = None  # 配置建议


class ChartRecommender:
    """图表推荐器"""
    
    def __init__(self):
        """初始化图表推荐器"""
        pass
    
    def recommend(
        self,
        data: Any,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[ChartRecommendation]:
        """
        推荐图表类型
        
        Args:
            data: 数据（可以是 pandas DataFrame, numpy array, list 等）
            metadata: 元数据（列名、数据类型等）
            
        Returns:
            推荐列表（按分数排序）
        """
        recommendations = []
        
        # 分析数据特征
        features = self._analyze_data_features(data, metadata)
        
        # 根据特征推荐
        if features.get("is_time_series"):
            recommendations.append(ChartRecommendation(
                chart_type=ChartType.LINE,
                score=0.9,
                reason="数据包含时间序列，适合折线图展示趋势",
                config_suggestions={"x_axis": "time", "y_axis": "value"}
            ))
        
        if features.get("is_categorical"):
            if features.get("value_count") <= 10:
                recommendations.append(ChartRecommendation(
                    chart_type=ChartType.PIE,
                    score=0.8,
                    reason="分类数据且类别数较少，适合饼图展示比例",
                    config_suggestions={"category_column": "category", "value_column": "value"}
                ))
            
            recommendations.append(ChartRecommendation(
                chart_type=ChartType.BAR,
                score=0.85,
                reason="分类数据适合柱状图对比",
                config_suggestions={"x_axis": "category", "y_axis": "value"}
            ))
        
        if features.get("has_two_dimensions"):
            recommendations.append(ChartRecommendation(
                chart_type=ChartType.SCATTER,
                score=0.75,
                reason="二维数据适合散点图展示关系",
                config_suggestions={"x_axis": "x", "y_axis": "y"}
            ))
        
        if features.get("is_distribution"):
            recommendations.append(ChartRecommendation(
                chart_type=ChartType.HISTOGRAM,
                score=0.8,
                reason="分布数据适合直方图展示",
                config_suggestions={"column": "value", "bins": 20}
            ))
            
            recommendations.append(ChartRecommendation(
                chart_type=ChartType.BOX,
                score=0.7,
                reason="分布数据可用箱线图展示统计特征",
                config_suggestions={"column": "value"}
            ))
        
        if features.get("has_multiple_series"):
            recommendations.append(ChartRecommendation(
                chart_type=ChartType.LINE,
                score=0.75,
                reason="多系列数据适合折线图对比",
                config_suggestions={"x_axis": "x", "series": "series_column"}
            ))
            
            recommendations.append(ChartRecommendation(
                chart_type=ChartType.BAR,
                score=0.7,
                reason="多系列数据可用分组柱状图对比",
                config_suggestions={"x_axis": "category", "series": "series_column"}
            ))
        
        if features.get("is_correlation_matrix"):
            recommendations.append(ChartRecommendation(
                chart_type=ChartType.HEATMAP,
                score=0.9,
                reason="相关性矩阵适合热力图展示",
                config_suggestions={"colormap": "coolwarm"}
            ))
        
        # 按分数排序
        recommendations.sort(key=lambda r: r.score, reverse=True)
        
        return recommendations
    
    def _analyze_data_features(
        self,
        data: Any,
        metadata: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        分析数据特征
        
        Returns:
            特征字典
        """
        features = {
            "is_time_series": False,
            "is_categorical": False,
            "is_distribution": False,
            "has_two_dimensions": False,
            "has_multiple_series": False,
            "is_correlation_matrix": False,
            "value_count": 0,
            "row_count": 0,
            "column_count": 0,
        }
        
        try:
            # 尝试转换为 numpy array 或 pandas DataFrame
            if hasattr(data, 'values'):
                # pandas DataFrame
                df = data
                features["row_count"] = len(df)
                features["column_count"] = len(df.columns)
                
                # 检查是否是时间序列
                if hasattr(df.index, 'dtype'):
                    if 'datetime' in str(df.index.dtype):
                        features["is_time_series"] = True
                
                # 检查分类数据
                for col in df.columns:
                    if df[col].dtype == 'object' or df[col].dtype.name == 'category':
                        features["is_categorical"] = True
                        features["value_count"] = df[col].nunique()
                        break
                
                # 检查多系列
                if features["column_count"] > 2:
                    features["has_multiple_series"] = True
                
                # 检查二维数据
                if features["column_count"] == 2:
                    features["has_two_dimensions"] = True
                
                # 检查相关性矩阵
                if features["row_count"] == features["column_count"]:
                    # 可能是方阵，检查是否是相关性矩阵
                    try:
                        if np.allclose(df.values, df.values.T):
                            features["is_correlation_matrix"] = True
                    except:
                        pass
            
            elif isinstance(data, (list, tuple)):
                # 列表数据
                arr = np.array(data)
                features["row_count"] = len(arr)
                
                if len(arr.shape) == 1:
                    # 一维数组
                    features["is_distribution"] = True
                elif len(arr.shape) == 2:
                    features["column_count"] = arr.shape[1]
                    features["row_count"] = arr.shape[0]
                    
                    if arr.shape[1] == 2:
                        features["has_two_dimensions"] = True
                    elif arr.shape[1] > 2:
                        features["has_multiple_series"] = True
            
            elif isinstance(data, np.ndarray):
                # numpy array
                features["row_count"] = data.shape[0] if len(data.shape) > 0 else 1
                if len(data.shape) > 1:
                    features["column_count"] = data.shape[1]
                
                if len(data.shape) == 1:
                    features["is_distribution"] = True
                elif len(data.shape) == 2 and data.shape[1] == 2:
                    features["has_two_dimensions"] = True
        
        except Exception as e:
            logger.error(f"数据分析失败: {e}")
        
        return features

