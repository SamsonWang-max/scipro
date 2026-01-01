"""
期刊规范
Journal Specification

期刊样式规范和合规性检查。
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum


class ImageFormat(Enum):
    """图像格式"""
    PNG = "png"
    TIFF = "tiff"
    EPS = "eps"
    PDF = "pdf"
    JPEG = "jpeg"


@dataclass
class JournalSpec:
    """
    期刊规范配置
    """
    
    def __init__(
        self,
        name: str,
        single_column_width: float = 3.5,  # 英寸
        double_column_width: float = 7.0,
        full_page_width: float = 8.5,
        min_dpi: int = 300,
        preferred_dpi: int = 300,
        max_dpi: int = 1200,
        min_font_size: float = 8.0,
        preferred_font_size: float = 10.0,
        min_line_width: float = 0.5,  # 点
        preferred_line_width: float = 1.0,
        allowed_formats: List[ImageFormat] = None,
        preferred_format: ImageFormat = ImageFormat.TIFF,
        color_mode: str = "RGB",  # RGB, CMYK, Grayscale
        max_file_size_mb: Optional[float] = None,
    ):
        """
        初始化期刊规范
        
        Args:
            name: 期刊名称
            single_column_width: 单栏宽度（英寸）
            double_column_width: 双栏宽度（英寸）
            full_page_width: 全页宽度（英寸）
            min_dpi: 最小 DPI
            preferred_dpi: 推荐 DPI
            max_dpi: 最大 DPI
            min_font_size: 最小字体大小（点）
            preferred_font_size: 推荐字体大小（点）
            min_line_width: 最小线宽（点）
            preferred_line_width: 推荐线宽（点）
            allowed_formats: 允许的格式
            preferred_format: 推荐格式
            color_mode: 颜色模式
            max_file_size_mb: 最大文件大小（MB）
        """
        self._name = name
        self._single_column_width = single_column_width
        self._double_column_width = double_column_width
        self._full_page_width = full_page_width
        self._min_dpi = min_dpi
        self._preferred_dpi = preferred_dpi
        self._max_dpi = max_dpi
        self._min_font_size = min_font_size
        self._preferred_font_size = preferred_font_size
        self._min_line_width = min_line_width
        self._preferred_line_width = preferred_line_width
        self._allowed_formats = allowed_formats or [ImageFormat.TIFF, ImageFormat.PNG, ImageFormat.EPS]
        self._preferred_format = preferred_format
        self._color_mode = color_mode
        self._max_file_size_mb = max_file_size_mb
    
    @property
    def name(self) -> str:
        return self._name
    
    @property
    def single_column_width(self) -> float:
        return self._single_column_width
    
    @property
    def double_column_width(self) -> float:
        return self._double_column_width
    
    @property
    def full_page_width(self) -> float:
        return self._full_page_width
    
    @property
    def min_dpi(self) -> int:
        return self._min_dpi
    
    @property
    def preferred_dpi(self) -> int:
        return self._preferred_dpi
    
    @property
    def max_dpi(self) -> int:
        return self._max_dpi
    
    def to_dict(self) -> Dict:
        """序列化"""
        return {
            "name": self._name,
            "single_column_width": self._single_column_width,
            "double_column_width": self._double_column_width,
            "full_page_width": self._full_page_width,
            "min_dpi": self._min_dpi,
            "preferred_dpi": self._preferred_dpi,
            "max_dpi": self._max_dpi,
            "min_font_size": self._min_font_size,
            "preferred_font_size": self._preferred_font_size,
            "min_line_width": self._min_line_width,
            "preferred_line_width": self._preferred_line_width,
            "allowed_formats": [f.value for f in self._allowed_formats],
            "preferred_format": self._preferred_format.value,
            "color_mode": self._color_mode,
            "max_file_size_mb": self._max_file_size_mb,
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "JournalSpec":
        """从字典创建"""
        return cls(
            name=data["name"],
            single_column_width=data.get("single_column_width", 3.5),
            double_column_width=data.get("double_column_width", 7.0),
            full_page_width=data.get("full_page_width", 8.5),
            min_dpi=data.get("min_dpi", 300),
            preferred_dpi=data.get("preferred_dpi", 300),
            max_dpi=data.get("max_dpi", 1200),
            min_font_size=data.get("min_font_size", 8.0),
            preferred_font_size=data.get("preferred_font_size", 10.0),
            min_line_width=data.get("min_line_width", 0.5),
            preferred_line_width=data.get("preferred_line_width", 1.0),
            allowed_formats=[ImageFormat(f) for f in data.get("allowed_formats", ["tiff"])],
            preferred_format=ImageFormat(data.get("preferred_format", "tiff")),
            color_mode=data.get("color_mode", "RGB"),
            max_file_size_mb=data.get("max_file_size_mb"),
        )
    
    # 预设期刊规范
    @staticmethod
    def ieee() -> "JournalSpec":
        """IEEE 规范"""
        return JournalSpec(
            name="IEEE",
            single_column_width=3.5,
            double_column_width=7.0,
            min_dpi=300,
            preferred_dpi=300,
            allowed_formats=[ImageFormat.TIFF, ImageFormat.EPS, ImageFormat.PDF],
            preferred_format=ImageFormat.TIFF,
            min_font_size=8.0,
            preferred_font_size=10.0,
        )
    
    @staticmethod
    def nature() -> "JournalSpec":
        """Nature 规范"""
        return JournalSpec(
            name="Nature",
            single_column_width=3.5,
            double_column_width=7.2,
            min_dpi=300,
            preferred_dpi=300,
            allowed_formats=[ImageFormat.TIFF, ImageFormat.EPS],
            preferred_format=ImageFormat.TIFF,
            color_mode="CMYK",
            min_font_size=7.0,
        )
    
    @staticmethod
    def science() -> "JournalSpec":
        """Science 规范"""
        return JournalSpec(
            name="Science",
            single_column_width=3.5,
            double_column_width=7.2,
            min_dpi=300,
            preferred_dpi=300,
            allowed_formats=[ImageFormat.TIFF, ImageFormat.EPS, ImageFormat.PDF],
            preferred_format=ImageFormat.TIFF,
            min_font_size=8.0,
        )


class ComplianceChecker:
    """合规性检查器"""
    
    def __init__(self, spec: JournalSpec):
        """
        初始化检查器
        
        Args:
            spec: 期刊规范
        """
        self._spec = spec
        self._warnings: List[str] = []
        self._errors: List[str] = []
    
    def check_theme(self, theme) -> Dict[str, List[str]]:
        """
        检查主题是否符合规范
        
        Args:
            theme: 主题对象
            
        Returns:
            检查结果 {"warnings": [...], "errors": [...]}
        """
        self._warnings.clear()
        self._errors.clear()
        
        # 检查 DPI
        if theme.dpi < self._spec.min_dpi:
            self._errors.append(f"DPI ({theme.dpi}) 低于最小值 ({self._spec.min_dpi})")
        elif theme.dpi != self._spec.preferred_dpi:
            self._warnings.append(f"DPI ({theme.dpi}) 不等于推荐值 ({self._spec.preferred_dpi})")
        
        # 检查字体大小
        font_size = theme.font.size
        if font_size < self._spec.min_font_size:
            self._errors.append(f"字体大小 ({font_size}) 低于最小值 ({self._spec.min_font_size})")
        elif font_size != self._spec.preferred_font_size:
            self._warnings.append(f"字体大小 ({font_size}) 不等于推荐值 ({self._spec.preferred_font_size})")
        
        # 检查线宽
        if theme.line_styles:
            min_line_width = min(ls.width for ls in theme.line_styles)
            if min_line_width < self._spec.min_line_width:
                self._warnings.append(f"部分线条宽度 ({min_line_width}) 低于推荐值 ({self._spec.min_line_width})")
        
        # 检查颜色模式
        if self._spec.color_mode == "CMYK" and theme.palette.name not in ["Nature"]:
            self._warnings.append("期刊要求 CMYK 颜色模式，当前使用 RGB")
        
        return {
            "warnings": self._warnings.copy(),
            "errors": self._errors.copy(),
            "compliant": len(self._errors) == 0,
        }
    
    def check_dimensions(self, width: float, height: float, layout: str = "single") -> Dict[str, List[str]]:
        """
        检查图像尺寸
        
        Args:
            width: 宽度（英寸）
            height: 高度（英寸）
            layout: 布局类型 ("single", "double", "full")
            
        Returns:
            检查结果
        """
        self._warnings.clear()
        self._errors.clear()
        
        if layout == "single":
            max_width = self._spec.single_column_width
        elif layout == "double":
            max_width = self._spec.double_column_width
        else:
            max_width = self._spec.full_page_width
        
        if width > max_width:
            self._errors.append(f"宽度 ({width:.2f} in) 超过 {layout} 列限制 ({max_width:.2f} in)")
        elif width < max_width * 0.9:
            self._warnings.append(f"宽度 ({width:.2f} in) 小于推荐值 ({max_width:.2f} in)")
        
        return {
            "warnings": self._warnings.copy(),
            "errors": self._errors.copy(),
            "compliant": len(self._errors) == 0,
        }
    
    def get_recommendations(self) -> List[str]:
        """获取推荐建议"""
        recommendations = []
        
        recommendations.append(f"使用 DPI: {self._spec.preferred_dpi}")
        recommendations.append(f"使用字体大小: {self._spec.preferred_font_size} pt")
        recommendations.append(f"使用线宽: {self._spec.preferred_line_width} pt")
        recommendations.append(f"使用格式: {self._spec.preferred_format.value.upper()}")
        
        return recommendations

