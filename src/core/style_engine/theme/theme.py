"""
主题
Theme

完整主题定义，包含颜色、字体、线条等所有样式。
"""

from typing import Dict, Optional
from dataclasses import dataclass

from ..color import ColorPalette, PresetPalettes
from ..font import FontConfig, PresetFonts
from ..line_marker import LineStyle, MarkerStyle, PresetLineMarkers
from ..color import Color


@dataclass
class Theme:
    """
    主题类
    
    定义完整的可视化样式主题。
    """
    
    def __init__(
        self,
        name: str,
        palette: Optional[ColorPalette] = None,
        font: Optional[FontConfig] = None,
        background_color: Optional[Color] = None,
        foreground_color: Optional[Color] = None,
        grid_color: Optional[Color] = None,
        grid_alpha: float = 0.3,
        line_styles: Optional[list] = None,
        marker_styles: Optional[list] = None,
        dpi: float = 300.0,
        figure_size: tuple = (10, 8),
    ):
        """
        初始化主题
        
        Args:
            name: 主题名称
            palette: 颜色调色板
            font: 字体配置
            background_color: 背景颜色
            foreground_color: 前景颜色
            grid_color: 网格颜色
            grid_alpha: 网格透明度
            line_styles: 线条样式列表
            marker_styles: 标记样式列表
            dpi: DPI
            figure_size: 图像尺寸（英寸）
        """
        self._name = name
        self._palette = palette or PresetPalettes.tab10()
        self._font = font or PresetFonts.arial()
        self._background_color = background_color or Color.white()
        self._foreground_color = foreground_color or Color.black()
        self._grid_color = grid_color or Color.black()
        self._grid_alpha = float(grid_alpha)
        self._dpi = float(dpi)
        self._figure_size = figure_size
        
        # 默认线条和标记样式
        if line_styles is None:
            line_styles, marker_styles = zip(*PresetLineMarkers.get_print_safe_combinations())
        
        self._line_styles = list(line_styles) if line_styles else []
        self._marker_styles = list(marker_styles) if marker_styles else []
        
        # 父主题（用于继承）
        self._parent: Optional[Theme] = None
    
    @property
    def name(self) -> str:
        """主题名称"""
        return self._name
    
    @property
    def palette(self) -> ColorPalette:
        """调色板"""
        return self._palette
    
    @property
    def font(self) -> FontConfig:
        """字体配置"""
        return self._font
    
    @property
    def background_color(self) -> Color:
        """背景颜色"""
        return self._background_color
    
    @property
    def foreground_color(self) -> Color:
        """前景颜色"""
        return self._foreground_color
    
    @property
    def grid_color(self) -> Color:
        """网格颜色"""
        return self._grid_color
    
    @property
    def grid_alpha(self) -> float:
        """网格透明度"""
        return self._grid_alpha
    
    @property
    def dpi(self) -> float:
        """DPI"""
        return self._dpi
    
    @property
    def figure_size(self) -> tuple:
        """图像尺寸"""
        return self._figure_size
    
    @property
    def line_styles(self) -> list:
        """线条样式列表"""
        return self._line_styles.copy()
    
    @property
    def marker_styles(self) -> list:
        """标记样式列表"""
        return self._marker_styles.copy()
    
    def get_line_style(self, index: int) -> LineStyle:
        """获取线条样式"""
        if self._line_styles:
            return self._line_styles[index % len(self._line_styles)]
        return LineStyle()
    
    def get_marker_style(self, index: int) -> MarkerStyle:
        """获取标记样式"""
        if self._marker_styles:
            return self._marker_styles[index % len(self._marker_styles)]
        return MarkerStyle()
    
    def inherit_from(self, parent: "Theme") -> None:
        """从父主题继承"""
        self._parent = parent
        
        # 如果没有设置，使用父主题的值
        if self._palette is None:
            self._palette = parent.palette
        if self._font is None:
            self._font = parent.font
        if self._background_color is None:
            self._background_color = parent.background_color
        if self._foreground_color is None:
            self._foreground_color = parent.foreground_color
    
    def override(self, **kwargs) -> "Theme":
        """创建覆盖版本"""
        new_theme = Theme(
            name=f"{self._name}_override",
            palette=kwargs.get("palette", self._palette),
            font=kwargs.get("font", self._font),
            background_color=kwargs.get("background_color", self._background_color),
            foreground_color=kwargs.get("foreground_color", self._foreground_color),
            grid_color=kwargs.get("grid_color", self._grid_color),
            grid_alpha=kwargs.get("grid_alpha", self._grid_alpha),
            line_styles=kwargs.get("line_styles", self._line_styles),
            marker_styles=kwargs.get("marker_styles", self._marker_styles),
            dpi=kwargs.get("dpi", self._dpi),
            figure_size=kwargs.get("figure_size", self._figure_size),
        )
        new_theme._parent = self
        return new_theme
    
    def to_dict(self) -> Dict:
        """序列化"""
        return {
            "name": self._name,
            "palette": self._palette.to_dict(),
            "font": self._font.to_dict(),
            "background_color": self._background_color.to_dict(),
            "foreground_color": self._foreground_color.to_dict(),
            "grid_color": self._grid_color.to_dict(),
            "grid_alpha": self._grid_alpha,
            "dpi": self._dpi,
            "figure_size": list(self._figure_size),
            "line_styles": [ls.to_dict() for ls in self._line_styles],
            "marker_styles": [ms.to_dict() for ms in self._marker_styles],
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "Theme":
        """从字典创建"""
        from ..color import ColorPalette
        from ..font import FontConfig
        from ..line_marker import LineStyle, MarkerStyle
        from ..color import Color
        
        return cls(
            name=data["name"],
            palette=ColorPalette.from_dict(data.get("palette", {})),
            font=FontConfig.from_dict(data.get("font", {})),
            background_color=Color.from_dict(data.get("background_color", {})),
            foreground_color=Color.from_dict(data.get("foreground_color", {})),
            grid_color=Color.from_dict(data.get("grid_color", {})),
            grid_alpha=data.get("grid_alpha", 0.3),
            line_styles=[LineStyle.from_dict(ls) for ls in data.get("line_styles", [])],
            marker_styles=[MarkerStyle.from_dict(ms) for ms in data.get("marker_styles", [])],
            dpi=data.get("dpi", 300.0),
            figure_size=tuple(data.get("figure_size", [10, 8])),
        )


class PresetThemes:
    """预设主题"""
    
    @staticmethod
    def default() -> Theme:
        """默认主题"""
        return Theme(
            name="Default",
            palette=PresetPalettes.tab10(),
            font=PresetFonts.arial(),
        )
    
    @staticmethod
    def ieee() -> Theme:
        """IEEE 主题"""
        return Theme(
            name="IEEE",
            palette=PresetPalettes.ieee(),
            font=PresetFonts.arial(),
            dpi=300.0,
        )
    
    @staticmethod
    def nature() -> Theme:
        """Nature 主题"""
        return Theme(
            name="Nature",
            palette=PresetPalettes.nature(),
            font=PresetFonts.arial(),
            dpi=300.0,
        )
    
    @staticmethod
    def science() -> Theme:
        """Science 主题"""
        return Theme(
            name="Science",
            palette=PresetPalettes.science(),
            font=PresetFonts.arial(),
            dpi=300.0,
        )
    
    @staticmethod
    def cvpr() -> Theme:
        """CVPR 会议主题"""
        return Theme(
            name="CVPR",
            palette=PresetPalettes.tab10(),
            font=PresetFonts.times_new_roman(),
            dpi=300.0,
        )
    
    @staticmethod
    def neurips() -> Theme:
        """NeurIPS 会议主题"""
        return Theme(
            name="NeurIPS",
            palette=PresetPalettes.tab10(),
            font=PresetFonts.times_new_roman(),
            dpi=300.0,
        )
    
    @staticmethod
    def dark() -> Theme:
        """暗色主题（演示用）"""
        from ..color import Color
        
        return Theme(
            name="Dark",
            palette=PresetPalettes.tab10(),
            font=PresetFonts.arial(),
            background_color=Color(0.1, 0.1, 0.1),
            foreground_color=Color.white(),
            grid_color=Color(0.3, 0.3, 0.3),
        )
    
    @staticmethod
    def minimal() -> Theme:
        """极简主题"""
        from ..color import Color
        
        return Theme(
            name="Minimal",
            palette=PresetPalettes.tab10(),
            font=PresetFonts.arial(),
            grid_alpha=0.1,
        )
    
    @staticmethod
    def get_all() -> Dict[str, Theme]:
        """获取所有预设主题"""
        return {
            "Default": PresetThemes.default(),
            "IEEE": PresetThemes.ieee(),
            "Nature": PresetThemes.nature(),
            "Science": PresetThemes.science(),
            "CVPR": PresetThemes.cvpr(),
            "NeurIPS": PresetThemes.neurips(),
            "Dark": PresetThemes.dark(),
            "Minimal": PresetThemes.minimal(),
        }
    
    @staticmethod
    def get(name: str) -> Optional[Theme]:
        """根据名称获取预设主题"""
        return PresetThemes.get_all().get(name)

