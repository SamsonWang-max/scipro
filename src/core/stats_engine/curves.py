"""
曲线计算
Curve Calculation

提供 ROC、PR、DET 等曲线计算。
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

import numpy as np
from sklearn.metrics import roc_curve, precision_recall_curve, auc, det_curve


@dataclass
class CurveResult:
    """曲线结果"""
    x: np.ndarray
    y: np.ndarray
    auc: Optional[float] = None
    metadata: Dict = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "x": self.x.tolist(),
            "y": self.y.tolist(),
            "auc": self.auc,
            "metadata": self.metadata,
        }


class CurveCalculator:
    """曲线计算类"""
    
    def __init__(self):
        """初始化"""
        pass
    
    # ==================== ROC 曲线 ====================
    
    def roc_curve(
        self,
        y_true: np.ndarray,
        y_scores: np.ndarray,
        pos_label: int = 1,
    ) -> CurveResult:
        """
        计算 ROC 曲线
        
        Args:
            y_true: 真实标签
            y_scores: 预测分数
            pos_label: 正类标签
            
        Returns:
            曲线结果
        """
        fpr, tpr, thresholds = roc_curve(y_true, y_scores, pos_label=pos_label)
        roc_auc = auc(fpr, tpr)
        
        return CurveResult(
            x=fpr,
            y=tpr,
            auc=float(roc_auc),
            metadata={"thresholds": thresholds.tolist()},
        )
    
    def auc(self, y_true: np.ndarray, y_scores: np.ndarray) -> float:
        """计算 AUC"""
        from sklearn.metrics import roc_auc_score
        return float(roc_auc_score(y_true, y_scores))
    
    # ==================== PR 曲线 ====================
    
    def pr_curve(
        self,
        y_true: np.ndarray,
        y_scores: np.ndarray,
        pos_label: int = 1,
    ) -> CurveResult:
        """
        计算 PR 曲线
        
        Args:
            y_true: 真实标签
            y_scores: 预测分数
            pos_label: 正类标签
            
        Returns:
            曲线结果
        """
        precision, recall, thresholds = precision_recall_curve(
            y_true, y_scores, pos_label=pos_label
        )
        
        # 计算 AP
        pr_auc = auc(recall, precision)
        
        return CurveResult(
            x=recall,
            y=precision,
            auc=float(pr_auc),
            metadata={"thresholds": thresholds.tolist()},
        )
    
    def average_precision(self, y_true: np.ndarray, y_scores: np.ndarray) -> float:
        """计算平均精确率（AP）"""
        from sklearn.metrics import average_precision_score
        return float(average_precision_score(y_true, y_scores))
    
    # ==================== DET 曲线 ====================
    
    def det_curve(
        self,
        y_true: np.ndarray,
        y_scores: np.ndarray,
        pos_label: int = 1,
    ) -> CurveResult:
        """
        计算 DET (Detection Error Tradeoff) 曲线
        
        Args:
            y_true: 真实标签
            y_scores: 预测分数
            pos_label: 正类标签
            
        Returns:
            曲线结果
        """
        fpr, fnr, thresholds = det_curve(y_true, y_scores, pos_label=pos_label)
        
        # DET 曲线使用对数刻度
        import matplotlib.pyplot as plt
        
        return CurveResult(
            x=fpr,
            y=fnr,
            metadata={"thresholds": thresholds.tolist()},
        )
    
    # ==================== Calibration 曲线 ====================
    
    def calibration_curve(
        self,
        y_true: np.ndarray,
        y_prob: np.ndarray,
        n_bins: int = 10,
    ) -> CurveResult:
        """
        计算 Calibration 曲线
        
        Args:
            y_true: 真实标签
            y_prob: 预测概率
            n_bins: bin 数量
        """
        from sklearn.calibration import calibration_curve
        
        fraction_of_positives, mean_predicted_value = calibration_curve(
            y_true, y_prob, n_bins=n_bins
        )
        
        return CurveResult(
            x=mean_predicted_value,
            y=fraction_of_positives,
            metadata={"n_bins": n_bins},
        )
    
    # ==================== 累积误差分布 ====================
    
    def cumulative_error_distribution(
        self,
        errors: np.ndarray,
    ) -> CurveResult:
        """
        计算累积误差分布曲线
        
        Args:
            errors: 误差数组
            
        Returns:
            曲线结果
        """
        sorted_errors = np.sort(np.abs(errors))
        n = len(sorted_errors)
        
        # 累积百分比
        cumulative = np.arange(1, n + 1) / n * 100
        
        return CurveResult(
            x=sorted_errors,
            y=cumulative,
        )
    
    # ==================== 学习曲线 ====================
    
    def learning_curve(
        self,
        train_scores: np.ndarray,
        val_scores: np.ndarray,
        train_sizes: np.ndarray,
    ) -> Dict[str, CurveResult]:
        """
        计算学习曲线
        
        Args:
            train_scores: 训练分数（形状: (n_splits, n_points)）
            val_scores: 验证分数（形状: (n_splits, n_points)）
            train_sizes: 训练集大小
            
        Returns:
            包含训练和验证曲线的字典
        """
        train_mean = np.mean(train_scores, axis=0)
        train_std = np.std(train_scores, axis=0)
        val_mean = np.mean(val_scores, axis=0)
        val_std = np.std(val_scores, axis=0)
        
        train_curve = CurveResult(
            x=train_sizes,
            y=train_mean,
            metadata={
                "std": train_std.tolist(),
                "upper": (train_mean + train_std).tolist(),
                "lower": (train_mean - train_std).tolist(),
            },
        )
        
        val_curve = CurveResult(
            x=train_sizes,
            y=val_mean,
            metadata={
                "std": val_std.tolist(),
                "upper": (val_mean + val_std).tolist(),
                "lower": (val_mean - val_std).tolist(),
            },
        )
        
        return {
            "train": train_curve,
            "validation": val_curve,
        }

