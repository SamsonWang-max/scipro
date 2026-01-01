"""
叠加与合成
Image Composition

提供图像叠加、混合、拼接等功能。
"""

from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np

from .base import OperationMode


class ImageCompositor:
    """
    图像合成器
    
    提供图像叠加和合成功能。
    """
    
    def __init__(self):
        """初始化合成器"""
        pass
    
    # ==================== 透明度混合 ====================
    
    @staticmethod
    def alpha_blend(
        foreground: np.ndarray,
        background: np.ndarray,
        alpha: Union[float, np.ndarray] = 0.5,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        透明度混合
        
        Args:
            foreground: 前景图像
            background: 背景图像
            alpha: 透明度 (0-1) 或透明度图
            mode: 操作模式
            
        Returns:
            混合后的图像
        """
        if foreground.shape[:2] != background.shape[:2]:
            import cv2
            foreground = cv2.resize(foreground, (background.shape[1], background.shape[0]))
        
        # 归一化到 [0, 1]
        if foreground.dtype == np.uint8:
            fg = foreground.astype(np.float32) / 255.0
        else:
            fg = foreground.astype(np.float32)
        
        if background.dtype == np.uint8:
            bg = background.astype(np.float32) / 255.0
        else:
            bg = background.astype(np.float32)
        
        # 处理 alpha
        if isinstance(alpha, np.ndarray):
            if alpha.ndim == 2:
                alpha = np.expand_dims(alpha, axis=-1)
            alpha = alpha.astype(np.float32)
            if alpha.max() > 1.0:
                alpha = alpha / 255.0
        else:
            alpha = np.full(fg.shape[:2] + (1,), float(alpha), dtype=np.float32)
        
        # 确保 alpha 维度匹配
        if alpha.shape[:2] != fg.shape[:2]:
            import cv2
            alpha = cv2.resize(alpha.squeeze(), (fg.shape[1], fg.shape[0]))
            if alpha.ndim == 2:
                alpha = np.expand_dims(alpha, axis=-1)
        
        # 混合
        result = fg * alpha + bg * (1 - alpha)
        
        # 转换回原始类型
        if foreground.dtype == np.uint8:
            result = (result * 255).clip(0, 255).astype(np.uint8)
        elif foreground.dtype == np.uint16:
            result = (result * 65535).clip(0, 65535).astype(np.uint16)
        else:
            result = result.astype(foreground.dtype)
        
        if mode == OperationMode.COPY:
            return result.copy()
        return result
    
    # ==================== 掩码叠加 ====================
    
    @staticmethod
    def mask_overlay(
        image: np.ndarray,
        mask: np.ndarray,
        color: Tuple[int, int, int] = (255, 0, 0),
        alpha: float = 0.5,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        掩码叠加（用于分割结果可视化）
        
        Args:
            image: 原始图像
            mask: 二值掩码
            color: 叠加颜色 (R, G, B)
            alpha: 透明度
            mode: 操作模式
            
        Returns:
            叠加后的图像
        """
        import cv2
        
        # 转换为 RGB
        if image.ndim == 2:
            image_rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        else:
            if image.shape[2] == 3:
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            else:
                image_rgb = image.copy()
        
        # 创建彩色掩码
        mask_binary = (mask > 0).astype(np.uint8)
        color_mask = np.zeros_like(image_rgb)
        color_mask[mask_binary > 0] = color
        
        # 混合
        result = ImageCompositor.alpha_blend(
            color_mask,
            image_rgb,
            alpha=alpha * mask_binary,
            mode=mode
        )
        
        return result
    
    @staticmethod
    def multi_mask_overlay(
        image: np.ndarray,
        masks: List[np.ndarray],
        colors: Optional[List[Tuple[int, int, int]]] = None,
        alpha: float = 0.5,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        多掩码叠加
        
        Args:
            image: 原始图像
            masks: 掩码列表
            colors: 颜色列表
            alpha: 透明度
            mode: 操作模式
            
        Returns:
            叠加后的图像
        """
        if colors is None:
            # 默认颜色
            colors = [
                (255, 0, 0),
                (0, 255, 0),
                (0, 0, 255),
                (255, 255, 0),
                (255, 0, 255),
                (0, 255, 255),
            ]
        
        result = image.copy() if mode == OperationMode.COPY else image
        
        for i, mask in enumerate(masks):
            color = colors[i % len(colors)]
            result = ImageCompositor.mask_overlay(
                result,
                mask,
                color=color,
                alpha=alpha,
                mode=OperationMode.COPY
            )
        
        return result
    
    # ==================== 热力图叠加 ====================
    
    @staticmethod
    def heatmap_overlay(
        image: np.ndarray,
        heatmap: np.ndarray,
        colormap: str = "jet",
        alpha: float = 0.5,
        normalize: bool = True,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        热力图叠加
        
        Args:
            image: 原始图像
            heatmap: 热力图（单通道）
            colormap: 颜色映射
            alpha: 透明度
            normalize: 是否归一化热力图
            mode: 操作模式
            
        Returns:
            叠加后的图像
        """
        import cv2
        
        # 归一化热力图
        if normalize:
            heatmap_norm = heatmap.astype(np.float32)
            if heatmap_norm.max() > 0:
                heatmap_norm = (heatmap_norm / heatmap_norm.max() * 255).astype(np.uint8)
            else:
                heatmap_norm = heatmap_norm.astype(np.uint8)
        else:
            heatmap_norm = heatmap.astype(np.uint8)
        
        # 应用颜色映射
        colormap_map = {
            "jet": cv2.COLORMAP_JET,
            "hot": cv2.COLORMAP_HOT,
            "viridis": cv2.COLORMAP_VIRIDIS,
            "plasma": cv2.COLORMAP_PLASMA,
            "cool": cv2.COLORMAP_COOL,
        }
        
        cm = colormap_map.get(colormap, cv2.COLORMAP_JET)
        heatmap_color = cv2.applyColorMap(heatmap_norm, cm)
        heatmap_color = cv2.cvtColor(heatmap_color, cv2.COLOR_BGR2RGB)
        
        # 调整大小
        if heatmap_color.shape[:2] != image.shape[:2]:
            heatmap_color = cv2.resize(heatmap_color, (image.shape[1], image.shape[0]))
        
        # 转换为 RGB
        if image.ndim == 2:
            image_rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        else:
            if image.shape[2] == 3:
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            else:
                image_rgb = image.copy()
        
        # 混合
        result = ImageCompositor.alpha_blend(
            heatmap_color,
            image_rgb,
            alpha=alpha,
            mode=mode
        )
        
        return result
    
    # ==================== 图像拼接 ====================
    
    @staticmethod
    def concatenate(
        images: List[np.ndarray],
        direction: str = "horizontal",
        spacing: int = 0,
        background_color: Tuple[int, int, int] = (0, 0, 0),
    ) -> np.ndarray:
        """
        拼接图像
        
        Args:
            images: 图像列表
            direction: 方向 (horizontal, vertical)
            spacing: 间距（像素）
            background_color: 背景颜色
            
        Returns:
            拼接后的图像
        """
        if not images:
            raise ValueError("图像列表为空")
        
        # 统一尺寸和通道
        max_h = max(img.shape[0] for img in images)
        max_w = max(img.shape[1] for img in images)
        max_c = max(img.shape[2] if img.ndim == 3 else 1 for img in images)
        
        # 填充和转换
        import cv2
        
        processed_images = []
        for img in images:
            # 转换为 RGB
            if img.ndim == 2:
                img_rgb = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
            else:
                if img.shape[2] == 3:
                    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                else:
                    img_rgb = img
            
            # 调整大小
            if img_rgb.shape[:2] != (max_h, max_w):
                img_rgb = cv2.resize(img_rgb, (max_w, max_h))
            
            processed_images.append(img_rgb)
        
        if direction == "horizontal":
            # 水平拼接
            if spacing > 0:
                spacer = np.full((max_h, spacing, 3), background_color, dtype=np.uint8)
                result_parts = []
                for i, img in enumerate(processed_images):
                    result_parts.append(img)
                    if i < len(processed_images) - 1:
                        result_parts.append(spacer)
                result = np.hstack(result_parts)
            else:
                result = np.hstack(processed_images)
        else:
            # 垂直拼接
            if spacing > 0:
                spacer = np.full((spacing, max_w, 3), background_color, dtype=np.uint8)
                result_parts = []
                for i, img in enumerate(processed_images):
                    result_parts.append(img)
                    if i < len(processed_images) - 1:
                        result_parts.append(spacer)
                result = np.vstack(result_parts)
            else:
                result = np.vstack(processed_images)
        
        return result
    
    @staticmethod
    def grid_layout(
        images: List[np.ndarray],
        grid_shape: Optional[Tuple[int, int]] = None,
        spacing: int = 5,
        background_color: Tuple[int, int, int] = (0, 0, 0),
    ) -> np.ndarray:
        """
        网格布局
        
        Args:
            images: 图像列表
            grid_shape: 网格形状 (rows, cols)，None 自动计算
            spacing: 间距
            background_color: 背景颜色
            
        Returns:
            网格图像
        """
        if not images:
            raise ValueError("图像列表为空")
        
        if grid_shape is None:
            # 自动计算网格
            n = len(images)
            cols = int(np.ceil(np.sqrt(n)))
            rows = int(np.ceil(n / cols))
        else:
            rows, cols = grid_shape
        
        # 填充到网格大小
        total = rows * cols
        while len(images) < total:
            # 添加空白图像
            h, w = images[0].shape[:2]
            blank = np.full((h, w, 3), background_color, dtype=np.uint8)
            images.append(blank)
        
        # 排列成网格
        row_images = []
        for r in range(rows):
            row = images[r * cols:(r + 1) * cols]
            row_img = ImageCompositor.concatenate(row, direction="horizontal", spacing=spacing)
            row_images.append(row_img)
        
        result = ImageCompositor.concatenate(row_images, direction="vertical", spacing=spacing)
        return result
    
    # ==================== 渐变过渡 ====================
    
    @staticmethod
    def gradient_blend(
        image1: np.ndarray,
        image2: np.ndarray,
        direction: str = "horizontal",
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        渐变过渡
        
        Args:
            image1: 第一张图像
            image2: 第二张图像
            direction: 渐变方向 (horizontal, vertical, diagonal)
            mode: 操作模式
            
        Returns:
            渐变混合图像
        """
        # 统一尺寸
        if image1.shape != image2.shape:
            import cv2
            h = max(image1.shape[0], image2.shape[0])
            w = max(image1.shape[1], image2.shape[1])
            image1 = cv2.resize(image1, (w, h))
            image2 = cv2.resize(image2, (w, h))
        
        h, w = image1.shape[:2]
        
        # 创建渐变 alpha
        if direction == "horizontal":
            alpha = np.linspace(0, 1, w).reshape(1, -1)
            alpha = np.repeat(alpha, h, axis=0)
        elif direction == "vertical":
            alpha = np.linspace(0, 1, h).reshape(-1, 1)
            alpha = np.repeat(alpha, w, axis=1)
        elif direction == "diagonal":
            y, x = np.meshgrid(np.linspace(0, 1, h), np.linspace(0, 1, w), indexing="ij")
            alpha = (x + y) / 2
        else:
            raise ValueError(f"未知的方向: {direction}")
        
        # 转换为适当的形状
        if image1.ndim == 3:
            alpha = np.expand_dims(alpha, axis=-1)
        
        # 混合
        result = ImageCompositor.alpha_blend(image1, image2, alpha=alpha, mode=mode)
        
        return result

