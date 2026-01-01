"""分类指标"""
from typing import Dict, Optional
import numpy as np
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, matthews_corrcoef
)


class ClassificationMetrics:
    """分类指标计算"""
    
    @staticmethod
    def accuracy(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """准确率"""
        return float(accuracy_score(y_true, y_pred))
    
    @staticmethod
    def precision(
        y_true: np.ndarray,
        y_pred: np.ndarray,
        average: str = "macro",
    ) -> float:
        """精确率"""
        return float(precision_score(y_true, y_pred, average=average, zero_division=0))
    
    @staticmethod
    def recall(
        y_true: np.ndarray,
        y_pred: np.ndarray,
        average: str = "macro",
    ) -> float:
        """召回率"""
        return float(recall_score(y_true, y_pred, average=average, zero_division=0))
    
    @staticmethod
    def f1(
        y_true: np.ndarray,
        y_pred: np.ndarray,
        average: str = "macro",
    ) -> float:
        """F1 分数"""
        return float(f1_score(y_true, y_pred, average=average, zero_division=0))
    
    @staticmethod
    def mcc(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """Matthews 相关系数（MCC）"""
        return float(matthews_corrcoef(y_true, y_pred))
    
    @staticmethod
    def confusion_matrix(y_true: np.ndarray, y_pred: np.ndarray) -> np.ndarray:
        """混淆矩阵"""
        return confusion_matrix(y_true, y_pred)
    
    @staticmethod
    def all_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
        """计算所有分类指标"""
        return {
            "accuracy": ClassificationMetrics.accuracy(y_true, y_pred),
            "precision": ClassificationMetrics.precision(y_true, y_pred),
            "recall": ClassificationMetrics.recall(y_true, y_pred),
            "f1": ClassificationMetrics.f1(y_true, y_pred),
            "mcc": ClassificationMetrics.mcc(y_true, y_pred),
        }

