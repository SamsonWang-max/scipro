"""
差异计算
Difference Operations

提供图像差异计算和可视化功能。
"""

from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np

from .base import OperationMode
from .analysis import ImageAnalyzer


class ImageDiffOps:
    """
    图像差异计算
    
    提供图像差异分析和可视化功能。
    """
    
    def __init__(self):
        """初始化差异计算器"""
        pass
    
    # ==================== 像素级差异 ====================
    
    @staticmethod
    def pixel_diff(
        image1: np.ndarray,
        image2: np.ndarray,
        method: str = "absolute",
        normalize: bool = True,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        计算像素级差异图
        
        Args:
            image1: 参考图像
            image2: 待比较图像
            method: 差异方法 (absolute, squared, relative)
            normalize: 是否归一化到 [0, 255]
            mode: 操作模式
            
        Returns:
            差异图
        """
        if image1.shape != image2.shape:
            raise ValueError("图像尺寸不匹配")
        
        img1 = image1.astype(np.float32)
        img2 = image2.astype(np.float32)
        
        if method == "absolute":
            diff = np.abs(img1 - img2)
        elif method == "squared":
            diff = (img1 - img2) ** 2
        elif method == "relative":
            # 避免除以零
            denom = np.abs(img1) + 1e-10
            diff = np.abs((img1 - img2) / denom)
        else:
            raise ValueError(f"未知的差异方法: {method}")
        
        # 归一化
        if normalize:
            if diff.max() > 0:
                diff = (diff / diff.max() * 255).astype(np.uint8)
            else:
                diff = diff.astype(np.uint8)
        else:
            diff = diff.astype(np.uint8)
        
        if mode == OperationMode.COPY:
            return diff.copy()
        return diff
    
    # ==================== 结构差异 ====================
    
    @staticmethod
    def structural_diff(
        image1: np.ndarray,
        image2: np.ndarray,
        window_size: int = 11,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        计算结构差异图（基于 SSIM）
        
        Args:
            image1: 参考图像
            image2: 待比较图像
            window_size: 窗口大小
            mode: 操作模式
            
        Returns:
            结构差异图（值越小差异越大）
        """
        if image1.shape != image2.shape:
            raise ValueError("图像尺寸不匹配")
        
        # 转换为灰度
        if image1.ndim == 3:
            img1 = np.mean(image1, axis=-1)
        else:
            img1 = image1
        
        if image2.ndim == 3:
            img2 = np.mean(image2, axis=-1)
        else:
            img2 = image2
        
        # 计算局部 SSIM
        from scipy.ndimage import uniform_filter
        
        C1 = 0.01 ** 2
        C2 = 0.03 ** 2
        L = 255.0
        
        mu1 = uniform_filter(img1.astype(np.float32), size=window_size)
        mu2 = uniform_filter(img2.astype(np.float32), size=window_size)
        
        mu1_sq = mu1 ** 2
        mu2_sq = mu2 ** 2
        mu1_mu2 = mu1 * mu2
        
        sigma1_sq = uniform_filter(img1.astype(np.float32) ** 2, size=window_size) - mu1_sq
        sigma2_sq = uniform_filter(img2.astype(np.float32) ** 2, size=window_size) - mu2_sq
        sigma12 = uniform_filter((img1.astype(np.float32) * img2.astype(np.float32)), size=window_size) - mu1_mu2
        
        ssim_map = ((2 * mu1_mu2 + C1) * (2 * sigma12 + C2)) / ((mu1_sq + mu2_sq + C1) * (sigma1_sq + sigma2_sq + C2))
        
        # 转换为差异图（1 - SSIM）
        diff = 1.0 - ssim_map
        diff = (diff * 255).astype(np.uint8)
        
        if mode == OperationMode.COPY:
            return diff.copy()
        return diff
    
    # ==================== 误差热力图 ====================
    
    @staticmethod
    def error_heatmap(
        image1: np.ndarray,
        image2: np.ndarray,
        colormap: str = "hot",
        alpha: float = 0.7,
        mode: OperationMode = OperationMode.COPY,
    ) -> np.ndarray:
        """
        生成误差热力图
        
        Args:
            image1: 参考图像
            image2: 待比较图像
            colormap: 颜色映射 (hot, jet, viridis, plasma)
            alpha: 透明度
            mode: 操作模式
            
        Returns:
            RGB 热力图
        """
        import cv2
        
        # 计算差异
        diff = ImageDiffOps.pixel_diff(image1, image2, method="absolute", normalize=True, mode=OperationMode.COPY)
        
        # 应用颜色映射
        if colormap == "hot":
            heatmap = cv2.applyColorMap(diff, cv2.COLORMAP_HOT)
        elif colormap == "jet":
            heatmap = cv2.applyColorMap(diff, cv2.COLORMAP_JET)
        elif colormap == "viridis":
            heatmap = cv2.applyColorMap(diff, cv2.COLORMAP_VIRIDIS)
        elif colormap == "plasma":
            heatmap = cv2.applyColorMap(diff, cv2.COLORMAP_PLASMA)
        else:
            heatmap = cv2.applyColorMap(diff, cv2.COLORMAP_HOT)
        
        # 转换为 RGB
        if heatmap.shape[2] == 3:
            heatmap = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB)
        
        # 与原图混合（如果需要）
        if alpha < 1.0:
            if image1.ndim == 2:
                image1_rgb = cv2.cvtColor(image1, cv2.COLOR_GRAY2RGB)
            else:
                image1_rgb = image1.copy()
                if image1_rgb.shape[2] == 3:
                    image1_rgb = cv2.cvtColor(image1_rgb, cv2.COLOR_BGR2RGB)
            
            # 调整大小匹配
            if heatmap.shape[:2] != image1_rgb.shape[:2]:
                heatmap = cv2.resize(heatmap, (image1_rgb.shape[1], image1_rgb.shape[0]))
            
            # 混合
            heatmap = (alpha * heatmap + (1 - alpha) * image1_rgb).astype(np.uint8)
        
        if mode == OperationMode.COPY:
            return heatmap.copy()
        return heatmap
    
    # ==================== 多图差异统计 ====================
    
    @staticmethod
    def multi_image_diff_stats(
        images: List[np.ndarray],
        reference_index: int = 0,
    ) -> Dict[str, Any]:
        """
        多图差异统计
        
        Args:
            images: 图像列表
            reference_index: 参考图像索引
            
        Returns:
            统计信息
        """
        if not images:
            return {}
        
        reference = images[reference_index]
        stats_list = []
        
        for i, img in enumerate(images):
            if i == reference_index:
                continue
            
            if img.shape != reference.shape:
                continue
            
            # PSNR
            psnr = ImageAnalyzer.compute_psnr(reference, img)
            
            # SSIM
            ssim = ImageAnalyzer.compute_ssim(reference, img)
            
            # MSE
            mse = ImageAnalyzer.compute_mse(reference, img)
            
            # MAE
            mae = ImageAnalyzer.compute_mae(reference, img)
            
            stats_list.append({
                "index": i,
                "psnr": psnr,
                "ssim": ssim,
                "mse": mse,
                "mae": mae,
            })
        
        # 汇总统计
        psnrs = [s["psnr"] for s in stats_list]
        ssims = [s["ssim"] for s in stats_list]
        mses = [s["mse"] for s in stats_list]
        maes = [s["mae"] for s in stats_list]
        
        return {
            "reference_index": reference_index,
            "num_comparisons": len(stats_list),
            "individual_stats": stats_list,
            "summary": {
                "psnr": {
                    "mean": float(np.mean(psnrs)),
                    "std": float(np.std(psnrs)),
                    "min": float(np.min(psnrs)),
                    "max": float(np.max(psnrs)),
                },
                "ssim": {
                    "mean": float(np.mean(ssims)),
                    "std": float(np.std(ssims)),
                    "min": float(np.min(ssims)),
                    "max": float(np.max(ssims)),
                },
                "mse": {
                    "mean": float(np.mean(mses)),
                    "std": float(np.std(mses)),
                    "min": float(np.min(mses)),
                    "max": float(np.max(mses)),
                },
                "mae": {
                    "mean": float(np.mean(maes)),
                    "std": float(np.std(maes)),
                    "min": float(np.min(maes)),
                    "max": float(np.max(maes)),
                },
            },
        }
    
    # ==================== 差异可视化 ====================
    
    @staticmethod
    def visualize_diff(
        image1: np.ndarray,
        image2: np.ndarray,
        method: str = "side_by_side",
        diff_method: str = "absolute",
        colormap: str = "hot",
    ) -> np.ndarray:
        """
        可视化差异
        
        Args:
            image1: 参考图像
            image2: 待比较图像
            method: 可视化方法 (side_by_side, overlay, heatmap, grid)
            diff_method: 差异计算方法
            colormap: 颜色映射
            
        Returns:
            可视化结果
        """
        import cv2
        
        if method == "side_by_side":
            # 并排显示
            if image1.shape != image2.shape:
                h = max(image1.shape[0], image2.shape[0])
                w = max(image1.shape[1], image2.shape[1])
                
                img1_resized = cv2.resize(image1, (w, h))
                img2_resized = cv2.resize(image2, (w, h))
            else:
                img1_resized = image1
                img2_resized = image2
            
            result = np.hstack([img1_resized, img2_resized])
            
        elif method == "overlay":
            # 叠加显示
            diff = ImageDiffOps.pixel_diff(image1, image2, method=diff_method)
            result = ImageDiffOps.error_heatmap(image1, image2, colormap=colormap)
            
        elif method == "heatmap":
            # 纯热力图
            result = ImageDiffOps.error_heatmap(image1, image2, colormap=colormap, alpha=1.0)
            
        elif method == "grid":
            # 网格布局
            diff = ImageDiffOps.pixel_diff(image1, image2, method=diff_method)
            heatmap = ImageDiffOps.error_heatmap(image1, image2, colormap=colormap, alpha=1.0)
            
            if image1.shape != image2.shape:
                h = max(image1.shape[0], image2.shape[0])
                w = max(image1.shape[1], image2.shape[1])
                img1_resized = cv2.resize(image1, (w, h))
                img2_resized = cv2.resize(image2, (w, h))
            else:
                img1_resized = image1
                img2_resized = image2
            
            top = np.hstack([img1_resized, img2_resized])
            bottom = np.hstack([diff, heatmap])
            
            if top.shape[1] != bottom.shape[1]:
                max_w = max(top.shape[1], bottom.shape[1])
                top = cv2.resize(top, (max_w, top.shape[0]))
                bottom = cv2.resize(bottom, (max_w, bottom.shape[0]))
            
            result = np.vstack([top, bottom])
            
        else:
            raise ValueError(f"未知的可视化方法: {method}")
        
        return result

