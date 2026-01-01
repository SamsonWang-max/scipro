"""回归指标"""
from typing import Dict
import numpy as np
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score


class RegressionMetrics:
    """回归指标计算"""
    
    @staticmethod
    def mse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """均方误差"""
        return float(mean_squared_error(y_true, y_pred))
    
    @staticmethod
    def rmse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """均方根误差"""
        return float(np.sqrt(mean_squared_error(y_true, y_pred)))
    
    @staticmethod
    def mae(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """平均绝对误差"""
        return float(mean_absolute_error(y_true, y_pred))
    
    @staticmethod
    def r2(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """决定系数 R²"""
        return float(r2_score(y_true, y_pred))
    
    @staticmethod
    def mape(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """平均绝对百分比误差"""
        mask = y_true != 0
        if np.sum(mask) == 0:
            return 0.0
        return float(np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100)
    
    @staticmethod
    def all_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
        """计算所有回归指标"""
        return {
            "mse": RegressionMetrics.mse(y_true, y_pred),
            "rmse": RegressionMetrics.rmse(y_true, y_pred),
            "mae": RegressionMetrics.mae(y_true, y_pred),
            "r2": RegressionMetrics.r2(y_true, y_pred),
            "mape": RegressionMetrics.mape(y_true, y_pred),
        }

