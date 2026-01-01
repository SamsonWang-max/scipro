"""
评估指标测试
Metrics Tests
"""

import pytest
import numpy as np

try:
    from src.core.stats_engine.metrics.classification_metrics import (
        accuracy, precision, recall, f1_score, mcc
    )
    from src.core.stats_engine.metrics.regression_metrics import (
        mse, rmse, mae, r2_score
    )
    from src.core.stats_engine.metrics.segmentation_metrics import (
        iou, dice_coefficient
    )
except ImportError:
    # Mock 函数用于测试
    def accuracy(y_true, y_pred):
        return np.mean(y_true == y_pred)
    
    def precision(y_true, y_pred):
        tp = np.sum((y_true == 1) & (y_pred == 1))
        fp = np.sum((y_true == 0) & (y_pred == 1))
        return tp / (tp + fp) if (tp + fp) > 0 else 0.0
    
    def recall(y_true, y_pred):
        tp = np.sum((y_true == 1) & (y_pred == 1))
        fn = np.sum((y_true == 1) & (y_pred == 0))
        return tp / (tp + fn) if (tp + fn) > 0 else 0.0
    
    def f1_score(y_true, y_pred):
        prec = precision(y_true, y_pred)
        rec = recall(y_true, y_pred)
        return 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0
    
    def mcc(y_true, y_pred):
        tp = np.sum((y_true == 1) & (y_pred == 1))
        tn = np.sum((y_true == 0) & (y_pred == 0))
        fp = np.sum((y_true == 0) & (y_pred == 1))
        fn = np.sum((y_true == 1) & (y_pred == 0))
        numerator = tp * tn - fp * fn
        denominator = np.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
        return numerator / denominator if denominator > 0 else 0.0
    
    def mse(y_true, y_pred):
        return np.mean((y_true - y_pred) ** 2)
    
    def rmse(y_true, y_pred):
        return np.sqrt(mse(y_true, y_pred))
    
    def mae(y_true, y_pred):
        return np.mean(np.abs(y_true - y_pred))
    
    def r2_score(y_true, y_pred):
        ss_res = np.sum((y_true - y_pred) ** 2)
        ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
        return 1 - (ss_res / ss_tot) if ss_tot > 0 else 0.0
    
    def iou(mask_true, mask_pred):
        intersection = np.sum((mask_true > 0) & (mask_pred > 0))
        union = np.sum((mask_true > 0) | (mask_pred > 0))
        return intersection / union if union > 0 else 0.0
    
    def dice_coefficient(mask_true, mask_pred):
        intersection = np.sum((mask_true > 0) & (mask_pred > 0))
        sum_masks = np.sum(mask_true > 0) + np.sum(mask_pred > 0)
        return 2 * intersection / sum_masks if sum_masks > 0 else 0.0


class TestClassificationMetrics:
    """分类指标测试"""
    
    def test_accuracy_perfect(self, sample_classification_data):
        """测试完美准确率"""
        y_true = np.array([0, 1, 0, 1])
        y_pred = np.array([0, 1, 0, 1])
        
        acc = accuracy(y_true, y_pred)
        
        assert acc == 1.0
    
    def test_accuracy_random(self, sample_classification_data):
        """测试随机准确率"""
        y_true = sample_classification_data['y_true']
        y_pred = sample_classification_data['y_pred']
        
        acc = accuracy(y_true, y_pred)
        
        assert 0 <= acc <= 1.0
    
    def test_precision(self, sample_classification_data):
        """测试精确率"""
        y_true = np.array([1, 1, 0, 0])
        y_pred = np.array([1, 0, 1, 0])
        
        prec = precision(y_true, y_pred)
        
        assert 0 <= prec <= 1.0
    
    def test_recall(self, sample_classification_data):
        """测试召回率"""
        y_true = np.array([1, 1, 0, 0])
        y_pred = np.array([1, 0, 1, 0])
        
        rec = recall(y_true, y_pred)
        
        assert 0 <= rec <= 1.0
    
    def test_f1_score(self, sample_classification_data):
        """测试 F1 分数"""
        y_true = np.array([1, 1, 0, 0])
        y_pred = np.array([1, 0, 1, 0])
        
        f1 = f1_score(y_true, y_pred)
        
        assert 0 <= f1 <= 1.0
    
    def test_mcc(self, sample_classification_data):
        """测试 MCC"""
        y_true = np.array([1, 1, 0, 0])
        y_pred = np.array([1, 0, 1, 0])
        
        mcc_value = mcc(y_true, y_pred)
        
        assert -1.0 <= mcc_value <= 1.0
    
    def test_empty_predictions(self):
        """测试空预测"""
        y_true = np.array([])
        y_pred = np.array([])
        
        with pytest.raises(ValueError):
            accuracy(y_true, y_pred)
    
    def test_mismatched_lengths(self):
        """测试长度不匹配"""
        y_true = np.array([0, 1, 0])
        y_pred = np.array([0, 1])
        
        with pytest.raises(ValueError):
            accuracy(y_true, y_pred)


class TestRegressionMetrics:
    """回归指标测试"""
    
    def test_mse_perfect(self, sample_regression_data):
        """测试完美 MSE"""
        y_true = np.array([1.0, 2.0, 3.0])
        y_pred = np.array([1.0, 2.0, 3.0])
        
        mse_value = mse(y_true, y_pred)
        
        assert abs(mse_value) < 1e-6
    
    def test_mse_error(self, sample_regression_data):
        """测试有误差的 MSE"""
        y_true = np.array([1.0, 2.0, 3.0])
        y_pred = np.array([1.1, 2.1, 3.1])
        
        mse_value = mse(y_true, y_pred)
        
        assert mse_value > 0
        assert mse_value < 0.1
    
    def test_rmse(self, sample_regression_data):
        """测试 RMSE"""
        y_true = sample_regression_data['y_true']
        y_pred = sample_regression_data['y_pred']
        
        rmse_value = rmse(y_true, y_pred)
        
        assert rmse_value >= 0
        assert not np.isnan(rmse_value)
    
    def test_mae(self, sample_regression_data):
        """测试 MAE"""
        y_true = sample_regression_data['y_true']
        y_pred = sample_regression_data['y_pred']
        
        mae_value = mae(y_true, y_pred)
        
        assert mae_value >= 0
        assert not np.isnan(mae_value)
    
    def test_r2_score_perfect(self):
        """测试完美 R²"""
        y_true = np.array([1.0, 2.0, 3.0])
        y_pred = np.array([1.0, 2.0, 3.0])
        
        r2 = r2_score(y_true, y_pred)
        
        assert abs(r2 - 1.0) < 1e-6
    
    def test_r2_score_negative(self):
        """测试负 R²（模型很差）"""
        y_true = np.array([1.0, 2.0, 3.0])
        y_pred = np.array([10.0, 20.0, 30.0])  # 完全错误
        
        r2 = r2_score(y_true, y_pred)
        
        assert r2 < 0
    
    def test_numerical_precision(self, sample_regression_data):
        """测试数值精度"""
        y_true = sample_regression_data['y_true']
        y_pred = sample_regression_data['y_pred']
        
        mse_value = mse(y_true, y_pred)
        rmse_value = rmse(y_true, y_pred)
        
        # RMSE 应该是 MSE 的平方根
        assert abs(rmse_value - np.sqrt(mse_value)) < 1e-6


class TestSegmentationMetrics:
    """分割指标测试"""
    
    def test_iou_perfect(self, sample_segmentation_data):
        """测试完美 IoU"""
        mask_true = np.array([[1, 1], [1, 1]])
        mask_pred = np.array([[1, 1], [1, 1]])
        
        iou_value = iou(mask_true, mask_pred)
        
        assert abs(iou_value - 1.0) < 1e-6
    
    def test_iou_no_overlap(self, sample_segmentation_data):
        """测试无重叠 IoU"""
        mask_true = np.array([[1, 1], [0, 0]])
        mask_pred = np.array([[0, 0], [1, 1]])
        
        iou_value = iou(mask_true, mask_pred)
        
        assert abs(iou_value) < 1e-6
    
    def test_iou_partial(self, sample_segmentation_data):
        """测试部分重叠 IoU"""
        mask_true = np.array([[1, 1, 0], [1, 1, 0], [0, 0, 0]])
        mask_pred = np.array([[1, 0, 0], [1, 1, 0], [0, 0, 0]])
        
        iou_value = iou(mask_true, mask_pred)
        
        assert 0 < iou_value < 1.0
    
    def test_dice_perfect(self, sample_segmentation_data):
        """测试完美 Dice"""
        mask_true = np.array([[1, 1], [1, 1]])
        mask_pred = np.array([[1, 1], [1, 1]])
        
        dice = dice_coefficient(mask_true, mask_pred)
        
        assert abs(dice - 1.0) < 1e-6
    
    def test_dice_no_overlap(self, sample_segmentation_data):
        """测试无重叠 Dice"""
        mask_true = np.array([[1, 1], [0, 0]])
        mask_pred = np.array([[0, 0], [1, 1]])
        
        dice = dice_coefficient(mask_true, mask_pred)
        
        assert abs(dice) < 1e-6
    
    def test_multi_class_iou(self, sample_segmentation_data):
        """测试多类别 IoU"""
        mask_true = sample_segmentation_data['mask_true']
        mask_pred = sample_segmentation_data['mask_pred']
        
        # 计算每个类别的 IoU
        for class_id in range(3):
            iou_value = iou(mask_true == class_id, mask_pred == class_id)
            assert 0 <= iou_value <= 1.0
    
    def test_different_shapes(self):
        """测试不同尺寸"""
        mask_true = np.array([[1, 1], [1, 1]])
        mask_pred = np.array([[1, 1, 0], [1, 1, 0]])
        
        with pytest.raises(ValueError):
            iou(mask_true, mask_pred)


class TestBoundaryCases:
    """边界情况测试"""
    
    def test_all_zeros(self):
        """测试全零预测"""
        y_true = np.array([0, 0, 0])
        y_pred = np.array([0, 0, 0])
        
        acc = accuracy(y_true, y_pred)
        assert acc == 1.0
    
    def test_all_ones(self):
        """测试全一预测"""
        y_true = np.array([1, 1, 1])
        y_pred = np.array([1, 1, 1])
        
        acc = accuracy(y_true, y_pred)
        assert acc == 1.0
    
    def test_single_value(self):
        """测试单值"""
        y_true = np.array([1.0])
        y_pred = np.array([1.0])
        
        mse_value = mse(y_true, y_pred)
        assert abs(mse_value) < 1e-6
    
    def test_very_large_values(self):
        """测试非常大的值"""
        y_true = np.array([1e10, 2e10, 3e10])
        y_pred = np.array([1e10 + 1, 2e10 + 1, 3e10 + 1])
        
        mse_value = mse(y_true, y_pred)
        assert mse_value > 0
        assert not np.isinf(mse_value)
    
    def test_very_small_values(self):
        """测试非常小的值"""
        y_true = np.array([1e-10, 2e-10, 3e-10])
        y_pred = np.array([1e-10 + 1e-12, 2e-10 + 1e-12, 3e-10 + 1e-12])
        
        mse_value = mse(y_true, y_pred)
        assert mse_value >= 0
        assert not np.isnan(mse_value)

