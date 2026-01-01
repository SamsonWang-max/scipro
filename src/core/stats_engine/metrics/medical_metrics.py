"""医学指标"""
from typing import Dict
import numpy as np
from sklearn.metrics import roc_auc_score


class MedicalMetrics:
    """医学指标计算"""
    
    @staticmethod
    def sensitivity(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """敏感度（召回率/真阳性率）"""
        tp = np.sum((y_true == 1) & (y_pred == 1))
        fn = np.sum((y_true == 1) & (y_pred == 0))
        return float(tp / (tp + fn)) if (tp + fn) > 0 else 0.0
    
    @staticmethod
    def specificity(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """特异度（真阴性率）"""
        tn = np.sum((y_true == 0) & (y_pred == 0))
        fp = np.sum((y_true == 0) & (y_pred == 1))
        return float(tn / (tn + fp)) if (tn + fp) > 0 else 0.0
    
    @staticmethod
    def ppv(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """阳性预测值（精确率）"""
        tp = np.sum((y_true == 1) & (y_pred == 1))
        fp = np.sum((y_true == 0) & (y_pred == 1))
        return float(tp / (tp + fp)) if (tp + fp) > 0 else 0.0
    
    @staticmethod
    def npv(y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """阴性预测值"""
        tn = np.sum((y_true == 0) & (y_pred == 0))
        fn = np.sum((y_true == 1) & (y_pred == 0))
        return float(tn / (tn + fn)) if (tn + fn) > 0 else 0.0
    
    @staticmethod
    def auc(
        y_true: np.ndarray,
        y_scores: np.ndarray,
    ) -> float:
        """AUC (ROC)"""
        try:
            return float(roc_auc_score(y_true, y_scores))
        except ValueError:
            return 0.0
    
    @staticmethod
    def all_metrics(
        y_true: np.ndarray,
        y_pred: np.ndarray,
        y_scores: np.ndarray = None,
    ) -> Dict[str, float]:
        """计算所有医学指标"""
        metrics = {
            "sensitivity": MedicalMetrics.sensitivity(y_true, y_pred),
            "specificity": MedicalMetrics.specificity(y_true, y_pred),
            "ppv": MedicalMetrics.ppv(y_true, y_pred),
            "npv": MedicalMetrics.npv(y_true, y_pred),
        }
        
        if y_scores is not None:
            metrics["auc"] = MedicalMetrics.auc(y_true, y_scores)
        
        return metrics

