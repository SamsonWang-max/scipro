"""
图像增强
Image Enhancement

提供对比度、亮度、锐化、降噪等增强功能。
"""

from typing import Any, Dict, Optional, Tuple, Union

import numpy as np

from .base import OperationMode, OperationError


class ImageEnhancer:
    """
    图像增强器
    
    提供各种图像增强功能。
    """
    
    def __init__(self):
        """初始化增强器"""
        pass
    
    # ==================== 对比度和亮度 ====================
    
    @staticmethod
    def adjust_brightness(
        image: np.ndarray,
        factor: float,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        调整亮度
        
        Args:
            image: 输入图像
            factor: 亮度因子 (1.0 为原图，>1.0 变亮，<1.0 变暗)
            mode: 操作模式
            
        Returns:
            调整后的图像
        """
        if image.dtype == np.uint8:
            result = np.clip(image.astype(np.float32) * factor, 0, 255).astype(np.uint8)
        elif image.dtype == np.uint16:
            result = np.clip(image.astype(np.float32) * factor, 0, 65535).astype(np.uint16)
        else:
            result = image.astype(np.float32) * factor
        
        if mode == OperationMode.COPY:
            return result.copy()
        return result
    
    @staticmethod
    def adjust_contrast(
        image: np.ndarray,
        factor: float,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        调整对比度
        
        Args:
            image: 输入图像
            factor: 对比度因子 (1.0 为原图，>1.0 增强，<1.0 减弱)
            mode: 操作模式
            
        Returns:
            调整后的图像
        """
        if image.dtype == np.uint8:
            mean = 128
            image_float = image.astype(np.float32)
        elif image.dtype == np.uint16:
            mean = 32768
            image_float = image.astype(np.float32)
        else:
            mean = np.mean(image)
            image_float = image.astype(np.float32)
        
        result_float = (image_float - mean) * factor + mean
        
        if image.dtype == np.uint8:
            result = np.clip(result_float, 0, 255).astype(np.uint8)
        elif image.dtype == np.uint16:
            result = np.clip(result_float, 0, 65535).astype(np.uint16)
        else:
            result = result_float.astype(image.dtype)
        
        if mode == OperationMode.COPY:
            return result.copy()
        return result
    
    @staticmethod
    def adjust_brightness_contrast(
        image: np.ndarray,
        brightness: float = 1.0,
        contrast: float = 1.0,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        同时调整亮度和对比度
        
        Args:
            image: 输入图像
            brightness: 亮度因子
            contrast: 对比度因子
            mode: 操作模式
            
        Returns:
            调整后的图像
        """
        result = ImageEnhancer.adjust_brightness(image, brightness, mode)
        result = ImageEnhancer.adjust_contrast(result, contrast, mode)
        return result
    
    # ==================== 锐化 ====================
    
    @staticmethod
    def sharpen(
        image: np.ndarray,
        strength: float = 1.0,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        锐化
        
        Args:
            image: 输入图像
            strength: 锐化强度
            mode: 操作模式
            
        Returns:
            锐化后的图像
        """
        import cv2
        
        # 锐化核
        kernel = np.array([
            [0, -strength, 0],
            [-strength, 1 + 4 * strength, -strength],
            [0, -strength, 0]
        ])
        
        if image.ndim == 2:
            result = cv2.filter2D(image, -1, kernel)
        else:
            channels = cv2.split(image)
            sharpened = [cv2.filter2D(ch, -1, kernel) for ch in channels]
            result = cv2.merge(sharpened)
        
        # 裁剪到有效范围
        if image.dtype == np.uint8:
            result = np.clip(result, 0, 255).astype(np.uint8)
        elif image.dtype == np.uint16:
            result = np.clip(result, 0, 65535).astype(np.uint16)
        
        if mode == OperationMode.COPY:
            return result.copy()
        return result
    
    @staticmethod
    def unsharp_mask(
        image: np.ndarray,
        strength: float = 1.0,
        radius: float = 1.0,
        threshold: float = 0.0,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        非锐化掩码
        
        Args:
            image: 输入图像
            strength: 强度
            radius: 模糊半径
            threshold: 阈值
            mode: 操作模式
            
        Returns:
            处理后的图像
        """
        import cv2
        
        # 高斯模糊
        blurred = cv2.GaussianBlur(
            image,
            (0, 0),
            radius
        )
        
        # 差异
        diff = image.astype(np.float32) - blurred.astype(np.float32)
        
        # 应用阈值
        if threshold > 0:
            mask = np.abs(diff) > threshold
            diff = diff * mask
        
        # 锐化
        result = (image.astype(np.float32) + strength * diff)
        
        if image.dtype == np.uint8:
            result = np.clip(result, 0, 255).astype(np.uint8)
        elif image.dtype == np.uint16:
            result = np.clip(result, 0, 65535).astype(np.uint16)
        else:
            result = result.astype(image.dtype)
        
        if mode == OperationMode.COPY:
            return result.copy()
        return result
    
    # ==================== 模糊 ====================
    
    @staticmethod
    def gaussian_blur(
        image: np.ndarray,
        kernel_size: Tuple[int, int] = (5, 5),
        sigma_x: float = 0.0,
        sigma_y: Optional[float] = None,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        高斯模糊
        
        Args:
            image: 输入图像
            kernel_size: 核大小
            sigma_x: X 方向标准差
            sigma_y: Y 方向标准差
            mode: 操作模式
            
        Returns:
            模糊后的图像
        """
        import cv2
        
        if sigma_y is None:
            sigma_y = sigma_x
        
        result = cv2.GaussianBlur(image, kernel_size, sigmaX=sigma_x, sigmaY=sigma_y)
        
        if mode == OperationMode.COPY:
            return result.copy()
        return result
    
    @staticmethod
    def median_blur(
        image: np.ndarray,
        kernel_size: int = 5,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        中值模糊
        
        Args:
            image: 输入图像
            kernel_size: 核大小（必须是奇数）
            mode: 操作模式
            
        Returns:
            模糊后的图像
        """
        import cv2
        
        if kernel_size % 2 == 0:
            kernel_size += 1
        
        result = cv2.medianBlur(image, kernel_size)
        
        if mode == OperationMode.COPY:
            return result.copy()
        return result
    
    @staticmethod
    def bilateral_filter(
        image: np.ndarray,
        d: int = 9,
        sigma_color: float = 75.0,
        sigma_space: float = 75.0,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        双边滤波（保边降噪）
        
        Args:
            image: 输入图像
            d: 邻域直径
            sigma_color: 颜色空间标准差
            sigma_space: 坐标空间标准差
            mode: 操作模式
            
        Returns:
            滤波后的图像
        """
        import cv2
        
        result = cv2.bilateralFilter(image, d, sigma_color, sigma_space)
        
        if mode == OperationMode.COPY:
            return result.copy()
        return result
    
    @staticmethod
    def nlm_denoise(
        image: np.ndarray,
        h: float = 10.0,
        template_window_size: int = 7,
        search_window_size: int = 21,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        非局部均值降噪
        
        Args:
            image: 输入图像
            h: 滤波强度
            template_window_size: 模板窗口大小
            search_window_size: 搜索窗口大小
            mode: 操作模式
            
        Returns:
            降噪后的图像
        """
        import cv2
        
        if image.ndim == 2:
            result = cv2.fastNlMeansDenoising(image, None, h, template_window_size, search_window_size)
        else:
            result = cv2.fastNlMeansDenoisingColored(
                image, None, h, h, template_window_size, search_window_size
            )
        
        if mode == OperationMode.COPY:
            return result.copy()
        return result
    
    # ==================== 边缘增强 ====================
    
    @staticmethod
    def edge_enhance(
        image: np.ndarray,
        strength: float = 1.0,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        边缘增强
        
        Args:
            image: 输入图像
            strength: 增强强度
            mode: 操作模式
            
        Returns:
            增强后的图像
        """
        import cv2
        
        # Laplacian 边缘检测
        if image.ndim == 2:
            laplacian = cv2.Laplacian(image, cv2.CV_32F)
        else:
            laplacian = cv2.Laplacian(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY), cv2.CV_32F)
            laplacian = cv2.cvtColor(laplacian, cv2.COLOR_GRAY2BGR)
        
        # 归一化
        laplacian = laplacian / laplacian.max() if laplacian.max() > 0 else laplacian
        
        # 叠加
        result = image.astype(np.float32) + strength * laplacian
        
        if image.dtype == np.uint8:
            result = np.clip(result, 0, 255).astype(np.uint8)
        elif image.dtype == np.uint16:
            result = np.clip(result, 0, 65535).astype(np.uint16)
        else:
            result = result.astype(image.dtype)
        
        if mode == OperationMode.COPY:
            return result.copy()
        return result
    
    # ==================== 色彩平衡 ====================
    
    @staticmethod
    def color_balance(
        image: np.ndarray,
        percent: float = 2.0,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        色彩平衡（自动白平衡）
        
        Args:
            image: 输入图像
            percent: 裁剪百分比
            mode: 操作模式
            
        Returns:
            平衡后的图像
        """
        if image.ndim == 2:
            return image.copy() if mode == OperationMode.COPY else image
        
        result = image.astype(np.float32)
        
        # 对每个通道分别处理
        for c in range(image.shape[-1]):
            channel = result[:, :, c]
            
            # 计算裁剪点
            low = np.percentile(channel, percent)
            high = np.percentile(channel, 100 - percent)
            
            # 线性拉伸
            channel = np.clip((channel - low) / (high - low) * 255, 0, 255)
            result[:, :, c] = channel
        
        if image.dtype == np.uint8:
            result = result.astype(np.uint8)
        elif image.dtype == np.uint16:
            result = (result / 255.0 * 65535).astype(np.uint16)
        
        if mode == OperationMode.COPY:
            return result.copy()
        return result
    
    @staticmethod
    def auto_contrast(
        image: np.ndarray,
        clip_hist_percent: float = 1.0,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        自动对比度
        
        Args:
            image: 输入图像
            clip_hist_percent: 直方图裁剪百分比
            mode: 操作模式
            
        Returns:
            调整后的图像
        """
        if image.ndim == 2:
            gray = image
        else:
            import cv2
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # 计算裁剪点
        hist = np.histogram(gray.flatten(), 256)[0]
        cumulative = np.cumsum(hist)
        
        total = cumulative[-1]
        clip_min = np.argmax(cumulative >= total * clip_hist_percent / 100)
        clip_max = np.argmax(cumulative >= total * (1 - clip_hist_percent / 100))
        
        # 线性拉伸
        if image.dtype == np.uint8:
            result = np.clip((image.astype(np.float32) - clip_min) / (clip_max - clip_min) * 255, 0, 255).astype(np.uint8)
        elif image.dtype == np.uint16:
            scale = 65535 / 255
            result = np.clip((image.astype(np.float32) - clip_min * scale) / (clip_max - clip_min) / scale * 65535, 0, 65535).astype(np.uint16)
        else:
            result = (image.astype(np.float32) - clip_min) / (clip_max - clip_min)
        
        if mode == OperationMode.COPY:
            return result.copy()
        return result
    
    # ==================== 混合操作 ====================
    
    @staticmethod
    def apply_all(
        image: np.ndarray,
        brightness: Optional[float] = None,
        contrast: Optional[float] = None,
        saturation: Optional[float] = None,
        sharpness: Optional[float] = None,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        应用所有增强
        
        Args:
            image: 输入图像
            brightness: 亮度调整
            contrast: 对比度调整
            saturation: 饱和度调整
            sharpness: 锐度调整
            mode: 操作模式
            
        Returns:
            处理后的图像
        """
        result = image
        
        if brightness is not None:
            result = ImageEnhancer.adjust_brightness(result, brightness, mode)
        
        if contrast is not None:
            result = ImageEnhancer.adjust_contrast(result, contrast, mode)
        
        if sharpness is not None:
            result = ImageEnhancer.sharpen(result, sharpness, mode)
        
        return result

