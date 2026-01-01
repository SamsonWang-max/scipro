"""分割指标"""
from typing import Dict, List, Optional
import numpy as np
from scipy.spatial.distance import directed_hausdorff


class SegmentationMetrics:
    """分割指标计算"""
    
    @staticmethod
    def iou(pred: np.ndarray, target: np.ndarray) -> float:
        """
        IoU (Intersection over Union) / Jaccard Index
        
        Args:
            pred: 预测掩码
            target: 真实掩码
        """
        intersection = np.logical_and(pred, target).sum()
        union = np.logical_or(pred, target).sum()
        return float(intersection / union) if union > 0 else 0.0
    
    @staticmethod
    def dice(pred: np.ndarray, target: np.ndarray) -> float:
        """Dice 系数"""
        intersection = np.logical_and(pred, target).sum()
        return float(2 * intersection / (pred.sum() + target.sum())) if (pred.sum() + target.sum()) > 0 else 0.0
    
    @staticmethod
    def hausdorff_distance(
        pred: np.ndarray,
        target: np.ndarray,
        percentile: Optional[float] = None,
    ) -> float:
        """
        Hausdorff 距离
        
        Args:
            pred: 预测掩码
            target: 真实掩码
            percentile: 百分位数（None 表示最大距离，95 表示 95% 距离）
        """
        # 提取边界点
        from scipy.ndimage import binary_erosion
        
        pred_boundary = pred & ~binary_erosion(pred)
        target_boundary = target & ~binary_erosion(target)
        
        pred_points = np.argwhere(pred_boundary)
        target_points = np.argwhere(target_boundary)
        
        if len(pred_points) == 0 or len(target_points) == 0:
            return float('inf')
        
        # 计算 Hausdorff 距离
        if percentile is None:
            h1 = directed_hausdorff(pred_points, target_points)[0]
            h2 = directed_hausdorff(target_points, pred_points)[0]
            return float(max(h1, h2))
        else:
            # 百分位 Hausdorff 距离
            distances1 = [np.min(np.sqrt(np.sum((p - target_points)**2, axis=1))) for p in pred_points]
            distances2 = [np.min(np.sqrt(np.sum((t - pred_points)**2, axis=1))) for t in target_points]
            all_distances = distances1 + distances2
            return float(np.percentile(all_distances, percentile))
    
    @staticmethod
    def assd(pred: np.ndarray, target: np.ndarray) -> float:
        """
        平均对称表面距离 (ASSD)
        
        Args:
            pred: 预测掩码
            target: 真实掩码
        """
        from scipy.ndimage import binary_erosion
        
        pred_boundary = pred & ~binary_erosion(pred)
        target_boundary = target & ~binary_erosion(target)
        
        pred_points = np.argwhere(pred_boundary)
        target_points = np.argwhere(target_boundary)
        
        if len(pred_points) == 0 or len(target_points) == 0:
            return float('inf')
        
        # 计算平均距离
        distances1 = [np.min(np.sqrt(np.sum((p - target_points)**2, axis=1))) for p in pred_points]
        distances2 = [np.min(np.sqrt(np.sum((t - pred_points)**2, axis=1))) for t in target_points]
        
        return float((np.mean(distances1) + np.mean(distances2)) / 2)
    
    @staticmethod
    def all_metrics(
        pred: np.ndarray,
        target: np.ndarray,
        include_hausdorff: bool = True,
    ) -> Dict[str, float]:
        """计算所有分割指标"""
        metrics = {
            "iou": SegmentationMetrics.iou(pred, target),
            "dice": SegmentationMetrics.dice(pred, target),
            "assd": SegmentationMetrics.assd(pred, target),
        }
        
        if include_hausdorff:
            try:
                metrics["hausdorff_95"] = SegmentationMetrics.hausdorff_distance(pred, target, percentile=95)
            except Exception:
                metrics["hausdorff_95"] = float('inf')
        
        return metrics

