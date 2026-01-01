"""
图像加载器
Image Loader

支持多种图像格式的加载。
"""

import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import numpy as np

from .base import BaseLoader, LoadResult, LoaderError, FileCorruptedError
from ..models.image_data import ImageData, ImageMetadata, ColorSpace, ImageFormat


class ImageLoader(BaseLoader):
    """
    图像加载器
    
    支持格式:
        - PNG, JPEG, BMP, WebP（通过 Pillow/OpenCV）
        - TIFF（支持多页）
        - EXR, HDR（高动态范围）
    
    Examples:
        >>> loader = ImageLoader()
        >>> result = loader.load("image.png")
        >>> if result.success:
        ...     image = result.data
        ...     print(f"图像尺寸: {image.width}x{image.height}")
    """
    
    @property
    def supported_extensions(self) -> List[str]:
        return ["png", "jpg", "jpeg", "tiff", "tif", "bmp", "webp", "exr", "hdr"]
    
    def load(
        self,
        file_path: Union[str, Path],
        color_space: ColorSpace = ColorSpace.RGB,
        as_float: bool = False,
        **kwargs
    ) -> LoadResult:
        """
        加载图像文件
        
        Args:
            file_path: 文件路径
            color_space: 目标颜色空间
            as_float: 是否转换为浮点数（0-1 范围）
            **kwargs: 额外参数
            
        Returns:
            加载结果
        """
        start_time = time.time()
        
        try:
            path = self._check_file(file_path)
            ext = path.suffix.lower().lstrip(".")
            
            # 根据扩展名选择加载方法
            if ext in ["exr", "hdr"]:
                data = self._load_hdr(path)
            elif ext in ["tiff", "tif"]:
                data = self._load_tiff(path)
            else:
                data = self._load_standard(path)
            
            # 颜色空间转换
            if color_space == ColorSpace.GRAYSCALE and data.ndim == 3:
                data = self._to_grayscale(data)
            elif color_space == ColorSpace.RGB and data.ndim == 3 and data.shape[2] == 4:
                data = data[:, :, :3]  # 移除 alpha
            
            # 转换为浮点数
            if as_float and data.dtype != np.float32:
                if data.dtype == np.uint8:
                    data = data.astype(np.float32) / 255.0
                elif data.dtype == np.uint16:
                    data = data.astype(np.float32) / 65535.0
                else:
                    data = data.astype(np.float32)
            
            # 创建元数据
            metadata = self._extract_metadata(path, data)
            
            # 创建图像数据对象
            image_data = ImageData(
                data=data,
                metadata=metadata,
                color_space=color_space,
            )
            
            load_time = time.time() - start_time
            
            return self._create_result(
                success=True,
                data=image_data,
                file_path=path,
                load_time=load_time,
            )
            
        except Exception as e:
            load_time = time.time() - start_time
            return self._create_result(
                success=False,
                file_path=file_path,
                error=str(e),
                load_time=load_time,
            )
    
    def validate(self, file_path: Union[str, Path]) -> bool:
        """验证图像文件"""
        try:
            path = Path(file_path)
            
            if not path.exists():
                return False
            
            if not self.supports(path):
                return False
            
            # 尝试读取文件头
            ext = path.suffix.lower().lstrip(".")
            
            with open(path, "rb") as f:
                header = f.read(16)
            
            # 检查文件签名
            if ext == "png":
                return header[:8] == b"\x89PNG\r\n\x1a\n"
            elif ext in ["jpg", "jpeg"]:
                return header[:2] == b"\xff\xd8"
            elif ext in ["tiff", "tif"]:
                return header[:2] in [b"II", b"MM"]
            elif ext == "bmp":
                return header[:2] == b"BM"
            elif ext == "webp":
                return header[:4] == b"RIFF" and header[8:12] == b"WEBP"
            
            return True
            
        except Exception:
            return False
    
    def get_metadata(self, file_path: Union[str, Path]) -> ImageMetadata:
        """提取图像元数据"""
        from PIL import Image
        
        path = Path(file_path)
        
        metadata = ImageMetadata(
            name=path.stem,
            source_path=str(path),
            file_size=path.stat().st_size,
            format=path.suffix.lower().lstrip("."),
        )
        
        try:
            with Image.open(path) as img:
                metadata.width = img.width
                metadata.height = img.height
                metadata.channels = len(img.getbands())
                
                if img.mode == "L":
                    metadata.color_space = ColorSpace.GRAYSCALE
                elif img.mode == "RGB":
                    metadata.color_space = ColorSpace.RGB
                elif img.mode == "RGBA":
                    metadata.color_space = ColorSpace.RGBA
                    metadata.has_alpha = True
                
                # 获取 DPI
                dpi = img.info.get("dpi", (72, 72))
                if isinstance(dpi, tuple):
                    metadata.dpi = dpi
                
                # 获取 EXIF
                if hasattr(img, "_getexif") and img._getexif():
                    metadata.exif = {str(k): str(v) for k, v in img._getexif().items()}
                
                # 多帧检测
                try:
                    metadata.frame_count = img.n_frames
                    metadata.is_animated = img.n_frames > 1
                except AttributeError:
                    pass
                
        except Exception:
            pass
        
        return metadata
    
    def _load_standard(self, path: Path) -> np.ndarray:
        """使用 Pillow 加载标准格式"""
        from PIL import Image
        
        with Image.open(path) as img:
            # 处理动画图像
            if hasattr(img, "n_frames") and img.n_frames > 1:
                frames = []
                for i in range(img.n_frames):
                    img.seek(i)
                    frame = img.convert("RGB")
                    frames.append(np.array(frame))
                return np.stack(frames)
            else:
                # 转换模式
                if img.mode == "P":
                    img = img.convert("RGB")
                elif img.mode == "LA":
                    img = img.convert("RGBA")
                
                return np.array(img)
    
    def _load_tiff(self, path: Path) -> np.ndarray:
        """加载 TIFF 文件"""
        from PIL import Image
        
        with Image.open(path) as img:
            # 多页 TIFF
            if hasattr(img, "n_frames") and img.n_frames > 1:
                frames = []
                for i in range(img.n_frames):
                    img.seek(i)
                    frames.append(np.array(img))
                return np.stack(frames)
            else:
                return np.array(img)
    
    def _load_hdr(self, path: Path) -> np.ndarray:
        """加载 HDR/EXR 文件"""
        try:
            import cv2
            
            # OpenCV 支持 EXR 和 HDR
            img = cv2.imread(str(path), cv2.IMREAD_ANYCOLOR | cv2.IMREAD_ANYDEPTH)
            
            if img is None:
                raise FileCorruptedError(f"无法加载 HDR 文件: {path}")
            
            # BGR -> RGB
            if img.ndim == 3 and img.shape[2] >= 3:
                img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            
            return img.astype(np.float32)
            
        except ImportError:
            raise LoaderError("加载 HDR/EXR 文件需要 OpenCV 支持")
    
    def _to_grayscale(self, data: np.ndarray) -> np.ndarray:
        """转换为灰度"""
        if data.shape[-1] == 3:
            # RGB to grayscale
            return np.dot(data[..., :3], [0.299, 0.587, 0.114]).astype(data.dtype)
        elif data.shape[-1] == 4:
            # RGBA to grayscale
            return np.dot(data[..., :3], [0.299, 0.587, 0.114]).astype(data.dtype)
        else:
            return data
    
    def _extract_metadata(self, path: Path, data: np.ndarray) -> ImageMetadata:
        """从加载的数据提取元数据"""
        metadata = self.get_metadata(path)
        
        # 更新实际数据信息
        if data.ndim == 2:
            metadata.height, metadata.width = data.shape
            metadata.channels = 1
        elif data.ndim == 3:
            if data.shape[2] <= 4:
                metadata.height, metadata.width, metadata.channels = data.shape
            else:
                metadata.frame_count, metadata.height, metadata.width = data.shape
                metadata.channels = 1
                metadata.is_animated = True
        elif data.ndim == 4:
            metadata.frame_count, metadata.height, metadata.width, metadata.channels = data.shape
            metadata.is_animated = True
        
        metadata.bit_depth = data.dtype.itemsize * 8
        
        return metadata

