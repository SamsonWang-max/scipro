"""
字体配置
Font Configuration

字体配置和预设方案。
"""

from dataclasses import dataclass
from enum import Enum
from typing import Dict, Optional, Tuple

import platform
from pathlib import Path


class FontWeight(Enum):
    """字体粗细"""
    NORMAL = "normal"
    BOLD = "bold"
    LIGHT = "light"
    MEDIUM = "medium"


class FontStyle(Enum):
    """字体样式"""
    NORMAL = "normal"
    ITALIC = "italic"
    OBLIQUE = "oblique"


@dataclass
class FontSizeSpec:
    """字体大小规范"""
    title: float = 14.0
    axis_label: float = 12.0
    tick_label: float = 10.0
    legend: float = 10.0
    annotation: float = 9.0
    caption: float = 10.0


@dataclass
class FontConfig:
    """
    字体配置类
    
    管理字体家族、大小、样式等。
    """
    
    def __init__(
        self,
        family: str = "sans-serif",
        size: float = 10.0,
        weight: FontWeight = FontWeight.NORMAL,
        style: FontStyle = FontStyle.NORMAL,
        chinese_family: Optional[str] = None,
        math_family: Optional[str] = None,
        path: Optional[str] = None,
    ):
        """
        初始化字体配置
        
        Args:
            family: 字体家族
            size: 字体大小（点）
            weight: 字体粗细
            style: 字体样式
            chinese_family: 中文字体家族
            math_family: 数学字体家族（LaTeX）
            path: 字体文件路径
        """
        self._family = family
        self._size = float(size)
        self._weight = weight if isinstance(weight, FontWeight) else FontWeight(weight)
        self._style = style if isinstance(style, FontStyle) else FontStyle(style)
        self._chinese_family = chinese_family
        self._math_family = math_family
        self._path = path
    
    @property
    def family(self) -> str:
        """字体家族"""
        return self._family
    
    @property
    def size(self) -> float:
        """字体大小"""
        return self._size
    
    @property
    def weight(self) -> FontWeight:
        """字体粗细"""
        return self._weight
    
    @property
    def style(self) -> FontStyle:
        """字体样式"""
        return self._style
    
    @property
    def chinese_family(self) -> Optional[str]:
        """中文字体家族"""
        return self._chinese_family
    
    @property
    def math_family(self) -> Optional[str]:
        """数学字体家族"""
        return self._math_family
    
    @property
    def path(self) -> Optional[str]:
        """字体文件路径"""
        return self._path
    
    def get_matplotlib_properties(self) -> Dict:
        """获取 Matplotlib 字体属性"""
        props = {
            "family": self._family,
            "size": self._size,
            "weight": self._weight.value,
            "style": self._style.value,
        }
        
        if self._path:
            from matplotlib import font_manager
            props["fontproperties"] = font_manager.FontProperties(fname=self._path)
        
        return props
    
    def get_chinese_font_properties(self):
        """获取中文字体属性"""
        if self._chinese_family:
            font_path = self._find_chinese_font(self._chinese_family)
            if font_path:
                from matplotlib import font_manager
                return font_manager.FontProperties(fname=font_path)
        return None
    
    def _find_chinese_font(self, family_name: str) -> Optional[str]:
        """查找中文字体文件"""
        system = platform.system()
        
        font_paths = []
        
        if system == "Windows":
            font_paths = [
                Path("C:/Windows/Fonts/simhei.ttf"),  # 黑体
                Path("C:/Windows/Fonts/simsun.ttc"),  # 宋体
                Path("C:/Windows/Fonts/msyh.ttc"),    # 微软雅黑
                Path("C:/Windows/Fonts/simkai.ttf"),  # 楷体
            ]
        elif system == "Darwin":  # macOS
            font_paths = [
                Path("/System/Library/Fonts/PingFang.ttc"),
                Path("/System/Library/Fonts/STHeiti Light.ttc"),
            ]
        else:  # Linux
            font_paths = [
                Path("/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"),
                Path("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"),
            ]
        
        # 根据 family_name 选择
        family_map = {
            "simhei": "simhei.ttf",
            "simsun": "simsun.ttc",
            "msyh": "msyh.ttc",
            "simkai": "simkai.ttf",
            "pingfang": "PingFang.ttc",
            "wqy": "wqy-microhei.ttc",
        }
        
        target_file = family_map.get(family_name.lower())
        if target_file:
            for font_path in font_paths:
                if font_path.name.lower() == target_file.lower() and font_path.exists():
                    return str(font_path)
        
        # 返回第一个存在的字体
        for font_path in font_paths:
            if font_path.exists():
                return str(font_path)
        
        return None
    
    def to_dict(self) -> Dict:
        """序列化"""
        return {
            "family": self._family,
            "size": self._size,
            "weight": self._weight.value,
            "style": self._style.value,
            "chinese_family": self._chinese_family,
            "math_family": self._math_family,
            "path": self._path,
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "FontConfig":
        """从字典创建"""
        return cls(
            family=data.get("family", "sans-serif"),
            size=data.get("size", 10.0),
            weight=FontWeight(data.get("weight", "normal")),
            style=FontStyle(data.get("style", "normal")),
            chinese_family=data.get("chinese_family"),
            math_family=data.get("math_family"),
            path=data.get("path"),
        )


class PresetFonts:
    """预设字体方案"""
    
    @staticmethod
    def arial() -> FontConfig:
        """Arial/Helvetica（IEEE 推荐）"""
        return FontConfig(
            family="Arial",
            size=10.0,
            weight=FontWeight.NORMAL,
        )
    
    @staticmethod
    def times_new_roman() -> FontConfig:
        """Times New Roman（传统学术）"""
        return FontConfig(
            family="Times New Roman",
            size=12.0,
            weight=FontWeight.NORMAL,
        )
    
    @staticmethod
    def computer_modern() -> FontConfig:
        """Computer Modern（LaTeX 风格）"""
        return FontConfig(
            family="Computer Modern",
            math_family="cm",
            size=10.0,
        )
    
    @staticmethod
    def source_sans_pro() -> FontConfig:
        """Source Sans Pro（现代风格）"""
        return FontConfig(
            family="Source Sans Pro",
            size=10.0,
        )
    
    @staticmethod
    def with_chinese(chinese_family: str = "simhei") -> FontConfig:
        """带中文支持的字体配置"""
        base = PresetFonts.arial()
        base._chinese_family = chinese_family
        return base
    
    @staticmethod
    def get_all() -> Dict[str, FontConfig]:
        """获取所有预设字体"""
        return {
            "Arial": PresetFonts.arial(),
            "Times New Roman": PresetFonts.times_new_roman(),
            "Computer Modern": PresetFonts.computer_modern(),
            "Source Sans Pro": PresetFonts.source_sans_pro(),
        }
    
    @staticmethod
    def get(name: str) -> Optional[FontConfig]:
        """根据名称获取预设字体"""
        return PresetFonts.get_all().get(name)

