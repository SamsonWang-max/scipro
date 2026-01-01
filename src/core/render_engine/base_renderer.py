"""
渲染器基类
Base Renderer

定义所有渲染器的抽象基类和通用功能。
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field, asdict
from enum import Enum, auto
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
from PIL import Image


class OutputFormat(Enum):
    """输出格式"""
    NUMPY = "numpy"
    PIL = "pil"
    QPIXMAP = "qpixmap"
    SVG = "svg"
    PDF = "pdf"
    PNG = "png"
    TIFF = "tiff"
    JPEG = "jpeg"


class RenderError(Exception):
    """渲染错误"""
    pass


@dataclass
class RenderStyle:
    """
    渲染样式
    
    Attributes:
        figure_size: 图像尺寸 (width, height) in inches
        dpi: 分辨率
        bg_color: 背景颜色
        fg_color: 前景颜色
        font_size: 字体大小
        line_width: 线宽
        marker_size: 标记大小
        colormap: 颜色映射
        alpha: 透明度
    """
    figure_size: Tuple[float, float] = (10, 8)
    dpi: int = 100
    bg_color: str = "white"
    fg_color: str = "black"
    font_size: float = 12.0
    line_width: float = 1.0
    marker_size: float = 5.0
    colormap: str = "viridis"
    alpha: float = 1.0
    grid: bool = False
    grid_alpha: float = 0.3
    frame_on: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        """序列化为字典"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "RenderStyle":
        """从字典创建"""
        return cls(**data)


@dataclass
class RenderTheme:
    """
    渲染主题
    
    预定义的样式集合。
    """
    name: str
    style: RenderStyle
    color_palette: List[str] = field(default_factory=list)
    
    # 预定义主题
    @classmethod
    def default(cls) -> "RenderTheme":
        """默认主题"""
        return cls(
            name="default",
            style=RenderStyle(),
            color_palette=["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd"]
        )
    
    @classmethod
    def dark(cls) -> "RenderTheme":
        """暗色主题"""
        style = RenderStyle(
            bg_color="#1e1e1e",
            fg_color="#ffffff",
            grid_alpha=0.2,
        )
        return cls(
            name="dark",
            style=style,
            color_palette=["#66c2a5", "#fc8d62", "#8da0cb", "#e78ac3", "#a6d854"]
        )
    
    @classmethod
    def paper(cls) -> "RenderTheme":
        """论文主题"""
        style = RenderStyle(
            bg_color="white",
            fg_color="black",
            figure_size=(6, 4),
            dpi=300,
            font_size=10.0,
        )
        return cls(
            name="paper",
            style=style,
            color_palette=["#000000", "#E69F00", "#56B4E9", "#009E73", "#F0E442"]
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """序列化为字典"""
        return {
            "name": self.name,
            "style": self.style.to_dict(),
            "color_palette": self.color_palette,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "RenderTheme":
        """从字典创建"""
        return cls(
            name=data["name"],
            style=RenderStyle.from_dict(data["style"]),
            color_palette=data.get("color_palette", []),
        )


@dataclass
class RenderOutput:
    """
    渲染输出
    
    封装渲染结果，支持多种格式转换。
    """
    data: Any  # 原始数据
    format: str  # 数据格式
    width: int
    height: int
    dpi: int = 100
    
    def to_numpy(self) -> np.ndarray:
        """转换为 NumPy 数组"""
        if self.format == "numpy":
            return self.data
        
        if self.format == "pil":
            return np.array(self.data)
        
        if self.format == "matplotlib":
            # Matplotlib figure 转 NumPy
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            
            fig = self.data
            fig.canvas.draw()
            buf = np.frombuffer(fig.canvas.tostring_rgb(), dtype=np.uint8)
            buf = buf.reshape(fig.canvas.get_width_height()[::-1] + (3,))
            plt.close(fig)
            return buf
        
        raise RenderError(f"无法转换格式: {self.format} -> numpy")
    
    def to_pil(self) -> Image.Image:
        """转换为 PIL Image"""
        if self.format == "pil":
            return self.data
        
        if self.format == "numpy":
            arr = self.data
            if arr.ndim == 2:
                return Image.fromarray(arr, mode="L")
            elif arr.ndim == 3:
                return Image.fromarray(arr, mode="RGB")
            else:
                raise RenderError(f"不支持的数组维度: {arr.ndim}")
        
        if self.format == "matplotlib":
            import matplotlib.pyplot as plt
            fig = self.data
            fig.canvas.draw()
            buf = np.frombuffer(fig.canvas.tostring_rgb(), dtype=np.uint8)
            buf = buf.reshape(fig.canvas.get_width_height()[::-1] + (3,))
            img = Image.fromarray(buf)
            plt.close(fig)
            return img
        
        raise RenderError(f"无法转换格式: {self.format} -> pil")
    
    def to_qpixmap(self):
        """转换为 QPixmap"""
        try:
            from PyQt6.QtGui import QPixmap, QImage
            from PyQt6.QtCore import Qt
        except ImportError:
            raise RenderError("需要 PyQt6 支持")
        
        pil_img = self.to_pil()
        qimg = QImage(pil_img.tobytes(), pil_img.width, pil_img.height, QImage.Format.Format_RGB888)
        return QPixmap.fromImage(qimg)
    
    def save(
        self,
        path: Union[str, Path],
        format: Optional[str] = None,
        dpi: Optional[int] = None,
        **kwargs
    ) -> None:
        """
        保存到文件
        
        Args:
            path: 文件路径
            format: 输出格式（从扩展名推断）
            dpi: 分辨率
            **kwargs: 额外参数
        """
        path = Path(path)
        
        if format is None:
            format = path.suffix.lower().lstrip(".")
        
        save_dpi = dpi or self.dpi
        
        if format in ["svg", "pdf"]:
            # 矢量格式
            if self.format == "matplotlib":
                fig = self.data
                fig.savefig(path, format=format, dpi=save_dpi, **kwargs)
            else:
                # 需要先转换为 Matplotlib
                raise RenderError(f"矢量格式需要 Matplotlib figure")
        else:
            # 位图格式
            pil_img = self.to_pil()
            if format == "png":
                pil_img.save(path, format="PNG", dpi=(save_dpi, save_dpi), **kwargs)
            elif format in ["tiff", "tif"]:
                pil_img.save(path, format="TIFF", dpi=(save_dpi, save_dpi), **kwargs)
            elif format in ["jpg", "jpeg"]:
                pil_img.save(path, format="JPEG", quality=kwargs.get("quality", 95), **kwargs)
            else:
                pil_img.save(path, **kwargs)


class BaseRenderer(ABC):
    """
    渲染器基类
    
    所有渲染器的抽象基类。
    """
    
    def __init__(
        self,
        style: Optional[RenderStyle] = None,
        theme: Optional[RenderTheme] = None,
    ):
        """
        初始化渲染器
        
        Args:
            style: 渲染样式
            theme: 渲染主题
        """
        if theme:
            self._theme = theme
            self._style = theme.style
        elif style:
            self._style = style
            self._theme = None
        else:
            self._theme = RenderTheme.default()
            self._style = self._theme.style
        
        self._params: Dict[str, Any] = {}
    
    @property
    def style(self) -> RenderStyle:
        """获取样式"""
        return self._style
    
    @property
    def theme(self) -> Optional[RenderTheme]:
        """获取主题"""
        return self._theme
    
    def set_style(self, style: RenderStyle) -> None:
        """设置样式"""
        self._style = style
    
    def set_theme(self, theme: RenderTheme) -> None:
        """设置主题"""
        self._theme = theme
        self._style = theme.style
    
    def set_params(self, **params) -> None:
        """设置渲染参数"""
        self._params.update(params)
    
    def get_params(self) -> Dict[str, Any]:
        """获取渲染参数"""
        return self._params.copy()
    
    @abstractmethod
    def render(
        self,
        data: Any,
        **kwargs
    ) -> RenderOutput:
        """
        渲染数据
        
        Args:
            data: 输入数据
            **kwargs: 额外参数
            
        Returns:
            渲染输出
        """
        pass
    
    def update(
        self,
        data: Any,
        **kwargs
    ) -> RenderOutput:
        """
        更新渲染（可能复用已有资源）
        
        Args:
            data: 输入数据
            **kwargs: 额外参数
            
        Returns:
            渲染输出
        """
        return self.render(data, **kwargs)
    
    def export(
        self,
        output_path: Union[str, Path],
        data: Any,
        format: Optional[str] = None,
        **kwargs
    ) -> None:
        """
        渲染并导出
        
        Args:
            output_path: 输出路径
            data: 输入数据
            format: 输出格式
            **kwargs: 额外参数
        """
        result = self.render(data, **kwargs)
        result.save(output_path, format=format)
    
    def to_dict(self) -> Dict[str, Any]:
        """序列化为字典"""
        return {
            "style": self._style.to_dict(),
            "theme": self._theme.to_dict() if self._theme else None,
            "params": self._params,
        }
    
    @classmethod
    @abstractmethod
    def from_dict(cls, data: Dict[str, Any]) -> "BaseRenderer":
        """从字典反序列化"""
        pass
    
    def _create_figure(self, size: Optional[Tuple[float, float]] = None, dpi: Optional[int] = None):
        """创建 Matplotlib figure"""
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        
        figsize = size or self._style.figure_size
        figure_dpi = dpi or self._style.dpi
        
        fig, ax = plt.subplots(figsize=figsize, dpi=figure_dpi)
        fig.patch.set_facecolor(self._style.bg_color)
        ax.set_facecolor(self._style.bg_color)
        
        if not self._style.frame_on:
            ax.axis("off")
        
        return fig, ax
    
    def _apply_colormap(self, data: np.ndarray, colormap: Optional[str] = None) -> np.ndarray:
        """应用颜色映射"""
        import matplotlib.cm as cm
        
        cmap_name = colormap or self._style.colormap
        
        try:
            cmap = cm.get_cmap(cmap_name)
        except ValueError:
            cmap = cm.get_cmap("viridis")
        
        # 归一化数据
        if data.dtype != np.float32 and data.dtype != np.float64:
            data = data.astype(np.float32)
        
        if data.max() > 1.0 or data.min() < 0.0:
            data = (data - data.min()) / (data.max() - data.min() + 1e-10)
        
        colored = cmap(data)
        
        # 转换为 RGB (去掉 alpha)
        if colored.shape[-1] == 4:
            rgb = (colored[:, :, :3] * 255).astype(np.uint8)
        else:
            rgb = (colored * 255).astype(np.uint8)
        
        return rgb

