"""图像质量指标"""
from typing import Dict, Optional
import numpy as np


class ImageQualityMetrics:
    """图像质量指标计算"""
    
    @staticmethod
    def psnr(
        img1: np.ndarray,
        img2: np.ndarray,
        max_value: Optional[float] = None,
    ) -> float:
        """
        PSNR (Peak Signal-to-Noise Ratio)
        
        Args:
            img1: 参考图像
            img2: 待评估图像
            max_value: 最大值（None 自动检测）
        """
        if max_value is None:
            max_value = float(np.max(img1))
        
        mse = np.mean((img1.astype(np.float32) - img2.astype(np.float32)) ** 2)
        
        if mse == 0:
            return float('inf')
        
        return float(20 * np.log10(max_value / np.sqrt(mse)))
    
    @staticmethod
    def ssim(
        img1: np.ndarray,
        img2: np.ndarray,
        window_size: int = 11,
    ) -> float:
        """
        SSIM (Structural Similarity Index)
        
        Args:
            img1: 参考图像
            img2: 待评估图像
            window_size: 窗口大小
        """
        from scipy.ndimage import uniform_filter
        
        if img1.shape != img2.shape:
            raise ValueError("图像尺寸不匹配")
        
        # 转换为灰度
        if img1.ndim == 3:
            img1 = np.mean(img1, axis=-1)
        if img2.ndim == 3:
            img2 = np.mean(img2, axis=-1)
        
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
        
        return float(np.mean(ssim_map))
    
    @staticmethod
    def lpips(
        img1: np.ndarray,
        img2: np.ndarray,
    ) -> float:
        """
        LPIPS (Learned Perceptual Image Patch Similarity)
        
        注意：这需要预训练的模型，这里提供简化版本。
        实际应用中应该使用 lpips 库。
        """
        # 简化实现：基于特征距离
        # 实际应该使用预训练的网络特征
        try:
            import torch
            import lpips
            loss_fn = lpips.LPIPS(net='alex')
            
            # 转换为 torch tensor
            img1_t = torch.from_numpy(img1).permute(2, 0, 1).unsqueeze(0).float() / 255.0
            img2_t = torch.from_numpy(img2).permute(2, 0, 1).unsqueeze(0).float() / 255.0
            
            with torch.no_grad():
                distance = loss_fn(img1_t, img2_t)
            
            return float(distance.item())
        except ImportError:
            # 回退到简化的感知距离
            return float(np.mean(np.abs(img1.astype(float) - img2.astype(float))))
    
    @staticmethod
    def fid(
        images1: np.ndarray,
        images2: np.ndarray,
    ) -> float:
        """
        FID (Fréchet Inception Distance)
        
        注意：这需要预训练的 Inception 模型。
        """
        try:
            from scipy.linalg import sqrtm
            
            # 简化实现：使用特征的均值和协方差
            # 实际应该使用 Inception 网络提取特征
            mu1 = np.mean(images1, axis=0)
            mu2 = np.mean(images2, axis=0)
            sigma1 = np.cov(images1.reshape(len(images1), -1).T)
            sigma2 = np.cov(images2.reshape(len(images2), -1).T)
            
            diff = mu1 - mu2
            covmean = sqrtm(sigma1 @ sigma2)
            
            if np.iscomplexobj(covmean):
                covmean = covmean.real
            
            fid = np.sum(diff ** 2) + np.trace(sigma1 + sigma2 - 2 * covmean)
            
            return float(fid)
        except Exception:
            return float('inf')
    
    @staticmethod
    def is_score(
        images: np.ndarray,
    ) -> float:
        """
        IS (Inception Score)
        
        注意：这需要预训练的 Inception 模型。
        """
        # 简化实现：返回 0
        # 实际应该使用 Inception 网络和 KL 散度
        return 0.0
    
    @staticmethod
    def all_metrics(
        img1: np.ndarray,
        img2: np.ndarray,
    ) -> Dict[str, float]:
        """计算所有图像质量指标"""
        metrics = {
            "psnr": ImageQualityMetrics.psnr(img1, img2),
            "ssim": ImageQualityMetrics.ssim(img1, img2),
        }
        
        # LPIPS 可能需要额外依赖
        try:
            metrics["lpips"] = ImageQualityMetrics.lpips(img1, img2)
        except Exception:
            pass
        
        return metrics

