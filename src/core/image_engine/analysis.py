"""
图像分析
Image Analysis

提供直方图、频域分析、质量评估、边缘检测等功能。
"""

from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np

from .base import OperationMode


class ImageAnalyzer:
    """
    图像分析器
    
    提供图像分析和质量评估功能。
    """
    
    def __init__(self):
        """初始化分析器"""
        pass
    
    # ==================== 直方图 ====================
    
    @staticmethod
    def compute_histogram(
        image: np.ndarray,
        bins: int = 256,
        range: Optional[Tuple[float, float]] = None,
        channel_wise: bool = False,
    ) -> Union[np.ndarray, Tuple[np.ndarray, ...]]:
        """
        计算直方图
        
        Args:
            image: 输入图像
            bins: bin 数量
            range: 值范围
            channel_wise: 是否按通道分别计算
            
        Returns:
            直方图数组或通道直方图元组
        """
        if image.ndim == 2:
            hist, _ = np.histogram(image.flatten(), bins=bins, range=range)
            return hist
        else:
            if channel_wise:
                hists = []
                for c in range(image.shape[-1]):
                    hist, _ = np.histogram(image[:, :, c].flatten(), bins=bins, range=range)
                    hists.append(hist)
                return tuple(hists)
            else:
                hist, _ = np.histogram(image.flatten(), bins=bins, range=range)
                return hist
    
    @staticmethod
    def get_histogram_stats(histogram: np.ndarray) -> Dict[str, float]:
        """
        获取直方图统计信息
        
        Args:
            histogram: 直方图
            
        Returns:
            统计信息
        """
        bin_centers = np.arange(len(histogram))
        
        total = histogram.sum()
        if total == 0:
            return {
                "mean": 0.0,
                "std": 0.0,
                "median": 0.0,
                "mode": 0.0,
                "entropy": 0.0,
            }
        
        # 均值
        mean = (histogram * bin_centers).sum() / total
        
        # 标准差
        std = np.sqrt(((histogram * (bin_centers - mean) ** 2).sum()) / total)
        
        # 中位数
        cumulative = np.cumsum(histogram)
        median_idx = np.argmax(cumulative >= total / 2)
        median = float(median_idx)
        
        # 众数
        mode_idx = np.argmax(histogram)
        mode = float(mode_idx)
        
        # 熵
        probabilities = histogram[histogram > 0] / total
        entropy = -np.sum(probabilities * np.log2(probabilities))
        
        return {
            "mean": float(mean),
            "std": float(std),
            "median": median,
            "mode": mode,
            "entropy": float(entropy),
        }
    
    # ==================== 频域分析 ====================
    
    @staticmethod
    def compute_fft(
        image: np.ndarray,
        shift: bool = True,
    ) -> np.ndarray:
        """
        计算 FFT
        
        Args:
            image: 输入图像
            shift: 是否进行频率中心化
            
        Returns:
            FFT 结果（复数）
        """
        if image.ndim == 2:
            fft_result = np.fft.fft2(image)
        else:
            # 多通道分别处理
            fft_channels = []
            for c in range(image.shape[-1]):
                fft_channels.append(np.fft.fft2(image[:, :, c]))
            fft_result = np.stack(fft_channels, axis=-1)
        
        if shift:
            fft_result = np.fft.fftshift(fft_result)
        
        return fft_result
    
    @staticmethod
    def compute_power_spectrum(
        image: np.ndarray,
        shift: bool = True,
    ) -> np.ndarray:
        """
        计算功率谱
        
        Args:
            image: 输入图像
            shift: 是否进行频率中心化
            
        Returns:
            功率谱
        """
        fft_result = ImageAnalyzer.compute_fft(image, shift=shift)
        power = np.abs(fft_result) ** 2
        return power
    
    @staticmethod
    def compute_phase_spectrum(
        image: np.ndarray,
        shift: bool = True,
    ) -> np.ndarray:
        """
        计算相位谱
        
        Args:
            image: 输入图像
            shift: 是否进行频率中心化
            
        Returns:
            相位谱
        """
        fft_result = ImageAnalyzer.compute_fft(image, shift=shift)
        phase = np.angle(fft_result)
        return phase
    
    # ==================== 质量评估 ====================
    
    @staticmethod
    def compute_psnr(
        image1: np.ndarray,
        image2: np.ndarray,
        max_value: Optional[float] = None,
    ) -> float:
        """
        计算 PSNR (Peak Signal-to-Noise Ratio)
        
        Args:
            image1: 参考图像
            image2: 待评估图像
            max_value: 最大值（None 自动检测）
            
        Returns:
            PSNR 值（dB）
        """
        if max_value is None:
            max_value = float(np.max(image1))
        
        mse = np.mean((image1.astype(np.float32) - image2.astype(np.float32)) ** 2)
        
        if mse == 0:
            return float('inf')
        
        psnr = 20 * np.log10(max_value / np.sqrt(mse))
        return float(psnr)
    
    @staticmethod
    def compute_ssim(
        image1: np.ndarray,
        image2: np.ndarray,
        window_size: int = 11,
        k1: float = 0.01,
        k2: float = 0.03,
        L: float = 255.0,
    ) -> float:
        """
        计算 SSIM (Structural Similarity Index)
        
        Args:
            image1: 参考图像
            image2: 待评估图像
            window_size: 窗口大小
            k1: 常数
            k2: 常数
            L: 动态范围
            
        Returns:
            SSIM 值 [0, 1]
        """
        from scipy import signal
        from scipy.ndimage import uniform_filter
        
        if image1.shape != image2.shape:
            raise ValueError("图像尺寸不匹配")
        
        # 转换为灰度
        if image1.ndim == 3:
            image1 = np.mean(image1, axis=-1)
        if image2.ndim == 3:
            image2 = np.mean(image2, axis=-1)
        
        C1 = (k1 * L) ** 2
        C2 = (k2 * L) ** 2
        
        mu1 = uniform_filter(image1.astype(np.float32), size=window_size)
        mu2 = uniform_filter(image2.astype(np.float32), size=window_size)
        
        mu1_sq = mu1 ** 2
        mu2_sq = mu2 ** 2
        mu1_mu2 = mu1 * mu2
        
        sigma1_sq = uniform_filter(image1.astype(np.float32) ** 2, size=window_size) - mu1_sq
        sigma2_sq = uniform_filter(image2.astype(np.float32) ** 2, size=window_size) - mu2_sq
        sigma12 = uniform_filter((image1.astype(np.float32) * image2.astype(np.float32)), size=window_size) - mu1_mu2
        
        ssim_map = ((2 * mu1_mu2 + C1) * (2 * sigma12 + C2)) / ((mu1_sq + mu2_sq + C1) * (sigma1_sq + sigma2_sq + C2))
        
        return float(np.mean(ssim_map))
    
    @staticmethod
    def compute_mse(image1: np.ndarray, image2: np.ndarray) -> float:
        """计算 MSE"""
        return float(np.mean((image1.astype(np.float32) - image2.astype(np.float32)) ** 2))
    
    @staticmethod
    def compute_mae(image1: np.ndarray, image2: np.ndarray) -> float:
        """计算 MAE"""
        return float(np.mean(np.abs(image1.astype(np.float32) - image2.astype(np.float32))))
    
    # ==================== 边缘检测 ====================
    
    @staticmethod
    def canny_edge(
        image: np.ndarray,
        threshold1: float = 50.0,
        threshold2: float = 150.0,
        aperture_size: int = 3,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        Canny 边缘检测
        
        Args:
            image: 输入图像
            threshold1: 低阈值
            threshold2: 高阈值
            aperture_size: Sobel 核大小
            mode: 操作模式
            
        Returns:
            边缘图
        """
        import cv2
        
        if image.ndim == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        edges = cv2.Canny(gray, threshold1, threshold2, apertureSize=aperture_size)
        
        if mode == OperationMode.COPY:
            return edges.copy()
        return edges
    
    @staticmethod
    def sobel_edge(
        image: np.ndarray,
        dx: int = 1,
        dy: int = 1,
        ksize: int = 3,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        Sobel 边缘检测
        
        Args:
            image: 输入图像
            dx: X 方向导数阶数
            dy: Y 方向导数阶数
            ksize: 核大小
            mode: 操作模式
            
        Returns:
            边缘图
        """
        import cv2
        
        if image.ndim == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        edges = cv2.Sobel(gray, cv2.CV_64F, dx, dy, ksize=ksize)
        edges = np.abs(edges)
        edges = (edges / edges.max() * 255).astype(np.uint8) if edges.max() > 0 else edges.astype(np.uint8)
        
        if mode == OperationMode.COPY:
            return edges.copy()
        return edges
    
    # ==================== 轮廓提取 ====================
    
    @staticmethod
    def find_contours(
        binary_image: np.ndarray,
        mode: str = "external",
        method: str = "simple",
    ) -> List[np.ndarray]:
        """
        查找轮廓
        
        Args:
            binary_image: 二值图像
            mode: 轮廓检索模式 (external, list, tree, ccomp)
            method: 轮廓近似方法 (none, simple, tc89_l1, tc89_kcos)
            
        Returns:
            轮廓列表
        """
        import cv2
        
        mode_map = {
            "external": cv2.RETR_EXTERNAL,
            "list": cv2.RETR_LIST,
            "tree": cv2.RETR_TREE,
            "ccomp": cv2.RETR_CCOMP,
        }
        
        method_map = {
            "none": cv2.CHAIN_APPROX_NONE,
            "simple": cv2.CHAIN_APPROX_SIMPLE,
            "tc89_l1": cv2.CHAIN_APPROX_TC89_L1,
            "tc89_kcos": cv2.CHAIN_APPROX_TC89_KCOS,
        }
        
        contours, _ = cv2.findContours(
            binary_image,
            mode_map[mode],
            method_map[method]
        )
        
        return contours
    
    # ==================== 连通域分析 ====================
    
    @staticmethod
    def connected_components(
        binary_image: np.ndarray,
    ) -> Tuple[int, np.ndarray, np.ndarray, np.ndarray]:
        """
        连通域分析
        
        Args:
            binary_image: 二值图像
            
        Returns:
            (标签数, 标签图, 统计信息, 质心)
        """
        import cv2
        
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(
            binary_image,
            connectivity=8
        )
        
        return num_labels, labels, stats, centroids
    
    @staticmethod
    def analyze_components(
        binary_image: np.ndarray,
    ) -> Dict[str, Any]:
        """
        分析连通域
        
        Args:
            binary_image: 二值图像
            
        Returns:
            分析结果
        """
        num_labels, labels, stats, centroids = ImageAnalyzer.connected_components(binary_image)
        
        components = []
        
        for i in range(1, num_labels):  # 跳过背景 (0)
            x, y, w, h, area = stats[i]
            cx, cy = centroids[i]
            
            # 提取组件区域
            component_mask = (labels == i).astype(np.uint8)
            
            components.append({
                "id": i,
                "area": int(area),
                "bbox": (int(x), int(y), int(w), int(h)),
                "centroid": (float(cx), float(cy)),
                "mask": component_mask,
            })
        
        return {
            "num_components": num_labels - 1,
            "components": components,
        }

