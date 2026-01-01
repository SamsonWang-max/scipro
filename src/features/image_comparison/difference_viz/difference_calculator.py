"""
差异可视化
Difference Visualization

计算和可视化图像差异
"""

from typing import Tuple, Optional, Dict, Any
from enum import Enum
import numpy as np
from PyQt6.QtGui import QPixmap, QImage
from PIL import Image

try:
    from skimage.metrics import structural_similarity as ssim
    SKIMAGE_AVAILABLE = True
except ImportError:
    SKIMAGE_AVAILABLE = False

from src.utils.logger import get_logger

logger = get_logger(__name__)


class DifferenceType(Enum):
    """差异类型"""
    ABSOLUTE = "absolute"  # 绝对差
    RELATIVE = "relative"  # 相对差
    SSIM = "ssim"  # 结构相似性
    HEATMAP = "heatmap"  # 误差热力图


class DifferenceCalculator:
    """差异计算器"""
    
    def __init__(self):
        """初始化差异计算器"""
        pass
    
    def calculate_difference(
        self,
        image1: QPixmap,
        image2: QPixmap,
        diff_type: DifferenceType = DifferenceType.ABSOLUTE
    ) -> Tuple[QPixmap, Dict[str, Any]]:
        """
        计算差异
        
        Args:
            image1: 第一张图像
            image2: 第二张图像
            diff_type: 差异类型
            
        Returns:
            (差异图像, 统计信息)
        """
        # 转换为 numpy 数组
        arr1 = self._pixmap_to_array(image1)
        arr2 = self._pixmap_to_array(image2)
        
        # 调整尺寸使其相同
        h1, w1 = arr1.shape[:2]
        h2, w2 = arr2.shape[:2]
        
        if h1 != h2 or w1 != w2:
            # 调整到较小尺寸
            target_h = min(h1, h2)
            target_w = min(w1, w2)
            arr1 = self._resize_array(arr1, target_w, target_h)
            arr2 = self._resize_array(arr2, target_w, target_h)
        
        # 计算差异
        if diff_type == DifferenceType.ABSOLUTE:
            diff_array, stats = self._absolute_difference(arr1, arr2)
        elif diff_type == DifferenceType.RELATIVE:
            diff_array, stats = self._relative_difference(arr1, arr2)
        elif diff_type == DifferenceType.SSIM:
            diff_array, stats = self._ssim_difference(arr1, arr2)
        elif diff_type == DifferenceType.HEATMAP:
            diff_array, stats = self._heatmap_difference(arr1, arr2)
        else:
            diff_array, stats = self._absolute_difference(arr1, arr2)
        
        # 转换为 QPixmap
        diff_pixmap = self._array_to_pixmap(diff_array)
        
        return diff_pixmap, stats
    
    def _absolute_difference(self, arr1: np.ndarray, arr2: np.ndarray) -> Tuple[np.ndarray, Dict[str, Any]]:
        """绝对差"""
        diff = np.abs(arr1.astype(float) - arr2.astype(float))
        
        # 归一化到 0-255
        diff_normalized = (diff / diff.max() * 255).astype(np.uint8) if diff.max() > 0 else diff.astype(np.uint8)
        
        stats = {
            "mean": float(diff.mean()),
            "std": float(diff.std()),
            "max": float(diff.max()),
            "min": float(diff.min()),
        }
        
        return diff_normalized, stats
    
    def _relative_difference(self, arr1: np.ndarray, arr2: np.ndarray) -> Tuple[np.ndarray, Dict[str, Any]]:
        """相对差"""
        arr1_f = arr1.astype(float)
        arr2_f = arr2.astype(float)
        
        # 避免除零
        denominator = np.maximum(arr1_f, 1.0)
        diff = np.abs((arr1_f - arr2_f) / denominator)
        
        # 归一化
        diff_normalized = (diff / diff.max() * 255).astype(np.uint8) if diff.max() > 0 else diff.astype(np.uint8)
        
        stats = {
            "mean": float(diff.mean()),
            "std": float(diff.std()),
            "max": float(diff.max()),
        }
        
        return diff_normalized, stats
    
    def _ssim_difference(self, arr1: np.ndarray, arr2: np.ndarray) -> Tuple[np.ndarray, Dict[str, Any]]:
        """结构相似性差异"""
        if not SKIMAGE_AVAILABLE:
            logger.warning("scikit-image 未安装，使用绝对差代替")
            return self._absolute_difference(arr1, arr2)
        
        # 转换为灰度
        if len(arr1.shape) == 3:
            gray1 = np.mean(arr1, axis=2).astype(np.uint8)
            gray2 = np.mean(arr2, axis=2).astype(np.uint8)
        else:
            gray1 = arr1
            gray2 = arr2
        
        # 计算 SSIM
        ssim_value, ssim_map = ssim(gray1, gray2, full=True)
        
        # 转换为差异图（1 - SSIM）
        diff_map = (1.0 - ssim_map) * 255
        diff_array = diff_map.astype(np.uint8)
        
        stats = {
            "ssim": float(ssim_value),
            "mean_diff": float(diff_map.mean()),
        }
        
        return diff_array, stats
    
    def _heatmap_difference(self, arr1: np.ndarray, arr2: np.ndarray) -> Tuple[np.ndarray, Dict[str, Any]]:
        """误差热力图"""
        diff = np.abs(arr1.astype(float) - arr2.astype(float))
        
        # 使用热力图 colormap
        diff_normalized = diff / diff.max() if diff.max() > 0 else diff
        
        # 转换为 RGB 热力图（使用简单映射）
        heatmap = np.zeros((*diff_normalized.shape[:2], 3), dtype=np.uint8)
        
        # 蓝色到红色映射
        heatmap[:, :, 0] = (diff_normalized * 255).astype(np.uint8)  # 红色通道
        heatmap[:, :, 2] = ((1 - diff_normalized) * 255).astype(np.uint8)  # 蓝色通道
        
        stats = {
            "mean": float(diff.mean()),
            "max": float(diff.max()),
        }
        
        return heatmap, stats
    
    def _pixmap_to_array(self, pixmap: QPixmap) -> np.ndarray:
        """QPixmap 转 numpy array"""
        image = pixmap.toImage().convertToFormat(QImage.Format.Format_RGB32)
        width = image.width()
        height = image.height()
        
        ptr = image.constBits()
        if ptr:
            arr = np.frombuffer(ptr, dtype=np.uint8).reshape(height, width, 4)
            # 转换为 RGB（忽略 Alpha）
            arr_rgb = arr[:, :, :3]
            # BGR 转 RGB（QImage 是 BGRA）
            arr_rgb = arr_rgb[:, :, ::-1]
            return arr_rgb
        else:
            # 备用方法
            from PIL import Image
            pil_image = pixmap.toImage()
            pil_image = Image.fromqimage(pil_image)
            return np.array(pil_image.convert('RGB'))
    
    def _array_to_pixmap(self, array: np.ndarray) -> QPixmap:
        """numpy array 转 QPixmap"""
        if len(array.shape) == 2:
            # 灰度图
            height, width = array.shape
            image = QImage(array.data, width, height, width, QImage.Format.Format_Grayscale8)
        else:
            # RGB 图
            height, width, channels = array.shape
            if channels == 3:
                image = QImage(array.data, width, height, width * 3, QImage.Format.Format_RGB888)
            else:
                image = QImage(array.data, width, height, width * 4, QImage.Format.Format_RGBA8888)
        
        return QPixmap.fromImage(image)
    
    def _resize_array(self, array: np.ndarray, target_w: int, target_h: int) -> np.ndarray:
        """调整数组尺寸"""
        if PIL_AVAILABLE:
            pil_image = Image.fromarray(array)
            resized = pil_image.resize((target_w, target_h), Image.Resampling.LANCZOS)
            return np.array(resized)
        else:
            # 使用简单的缩放（双线性插值）
            from scipy.ndimage import zoom
            h, w = array.shape[:2]
            zoom_factors = (target_h / h, target_w / w)
            if len(array.shape) == 3:
                zoom_factors = (*zoom_factors, 1)
            return zoom(array, zoom_factors, order=1)

