"""检测指标"""
from typing import Dict, List, Tuple
import numpy as np


class DetectionMetrics:
    """目标检测指标计算"""
    
    @staticmethod
    def calculate_iou(box1: np.ndarray, box2: np.ndarray) -> float:
        """
        计算两个边界框的 IoU
        
        Args:
            box1: [x1, y1, x2, y2]
            box2: [x1, y1, x2, y2]
        """
        x1 = max(box1[0], box2[0])
        y1 = max(box1[1], box2[1])
        x2 = min(box1[2], box2[2])
        y2 = min(box1[3], box2[3])
        
        if x2 <= x1 or y2 <= y1:
            return 0.0
        
        intersection = (x2 - x1) * (y2 - y1)
        area1 = (box1[2] - box1[0]) * (box1[3] - box1[1])
        area2 = (box2[2] - box2[0]) * (box2[3] - box2[1])
        union = area1 + area2 - intersection
        
        return intersection / union if union > 0 else 0.0
    
    @staticmethod
    def ap_at_iou(
        pred_boxes: List[np.ndarray],
        pred_scores: List[float],
        true_boxes: List[np.ndarray],
        iou_threshold: float = 0.5,
    ) -> float:
        """
        计算指定 IoU 阈值下的 AP
        
        Args:
            pred_boxes: 预测框列表
            pred_scores: 预测分数列表
            true_boxes: 真实框列表
            iou_threshold: IoU 阈值
        """
        if len(pred_boxes) == 0:
            return 0.0
        
        # 按分数排序
        sorted_indices = np.argsort(pred_scores)[::-1]
        pred_boxes = [pred_boxes[i] for i in sorted_indices]
        
        # 匹配预测框和真实框
        matched_true = set()
        tp = []
        fp = []
        
        for pred_box in pred_boxes:
            best_iou = 0.0
            best_match = None
            
            for i, true_box in enumerate(true_boxes):
                if i in matched_true:
                    continue
                
                iou = DetectionMetrics.calculate_iou(pred_box, true_box)
                if iou > best_iou:
                    best_iou = iou
                    best_match = i
            
            if best_iou >= iou_threshold and best_match is not None:
                tp.append(1)
                fp.append(0)
                matched_true.add(best_match)
            else:
                tp.append(0)
                fp.append(1)
        
        # 计算 AP（使用 11 点插值）
        tp = np.cumsum(tp)
        fp = np.cumsum(fp)
        recalls = tp / len(true_boxes) if len(true_boxes) > 0 else tp
        precisions = tp / (tp + fp)
        
        # 11 点插值
        ap = 0.0
        for t in np.arange(0, 1.1, 0.1):
            mask = recalls >= t
            if np.any(mask):
                ap += np.max(precisions[mask]) / 11.0
        
        return float(ap)
    
    @staticmethod
    def map_at_iou(
        all_pred_boxes: List[List[np.ndarray]],
        all_pred_scores: List[List[float]],
        all_true_boxes: List[List[np.ndarray]],
        iou_threshold: float = 0.5,
    ) -> float:
        """
        计算 mAP@IoU
        
        Args:
            all_pred_boxes: 所有图像的预测框列表
            all_pred_scores: 所有图像的预测分数列表
            all_true_boxes: 所有图像的真实框列表
            iou_threshold: IoU 阈值
        """
        aps = []
        for pred_boxes, pred_scores, true_boxes in zip(all_pred_boxes, all_pred_scores, all_true_boxes):
            ap = DetectionMetrics.ap_at_iou(pred_boxes, pred_scores, true_boxes, iou_threshold)
            aps.append(ap)
        
        return float(np.mean(aps)) if aps else 0.0
    
    @staticmethod
    def calculate_map(
        all_pred_boxes: List[List[np.ndarray]],
        all_pred_scores: List[List[float]],
        all_true_boxes: List[List[np.ndarray]],
        iou_thresholds: List[float] = None,
    ) -> Dict[str, float]:
        """
        计算 mAP（多个 IoU 阈值）
        
        Args:
            all_pred_boxes: 所有图像的预测框列表
            all_pred_scores: 所有图像的预测分数列表
            all_true_boxes: 所有图像的真实框列表
            iou_thresholds: IoU 阈值列表（默认 [0.5:0.95:0.05]）
        """
        if iou_thresholds is None:
            iou_thresholds = np.arange(0.5, 1.0, 0.05).tolist()
        
        results = {}
        maps = []
        
        for iou_thresh in iou_thresholds:
            map_val = DetectionMetrics.map_at_iou(
                all_pred_boxes, all_pred_scores, all_true_boxes, iou_thresh
            )
            results[f"AP@{iou_thresh:.2f}"] = map_val
            maps.append(map_val)
        
        results["mAP"] = float(np.mean(maps))
        results["mAP@0.5"] = DetectionMetrics.map_at_iou(
            all_pred_boxes, all_pred_scores, all_true_boxes, 0.5
        )
        results["mAP@0.75"] = DetectionMetrics.map_at_iou(
            all_pred_boxes, all_pred_scores, all_true_boxes, 0.75
        )
        
        return results

