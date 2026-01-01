"""
调色板
Color Palette

调色板管理和预设科研配色方案。
"""

from typing import Dict, List, Optional, Union
from dataclasses import dataclass, field

from .color import Color


@dataclass
class ColorPalette:
    """
    调色板类
    
    管理一组颜色。
    """
    
    def __init__(
        self,
        name: str,
        colors: List[Union[Color, str]],
        category: str = "qualitative",
    ):
        """
        初始化调色板
        
        Args:
            name: 调色板名称
            colors: 颜色列表（Color 对象或 HEX 字符串）
            category: 类别 (sequential, divergent, qualitative)
        """
        self._name = name
        self._category = category
        self._colors: List[Color] = []
        
        # 转换颜色
        for color in colors:
            if isinstance(color, str):
                self._colors.append(Color(hex_color=color))
            elif isinstance(color, Color):
                self._colors.append(color)
            else:
                raise ValueError(f"不支持的颜色类型: {type(color)}")
    
    @property
    def name(self) -> str:
        """调色板名称"""
        return self._name
    
    @property
    def category(self) -> str:
        """类别"""
        return self._category
    
    @property
    def colors(self) -> List[Color]:
        """颜色列表"""
        return self._colors.copy()
    
    @property
    def count(self) -> int:
        """颜色数量"""
        return len(self._colors)
    
    def get_color(self, index: int) -> Color:
        """获取指定索引的颜色"""
        return self._colors[index % len(self._colors)]
    
    def is_colorblind_friendly(self, colorblind_type: str = "deutan") -> bool:
        """检查调色板是否对色盲友好"""
        return all(c.is_colorblind_friendly(colorblind_type) for c in self._colors)
    
    def to_dict(self) -> dict:
        """序列化"""
        return {
            "name": self._name,
            "category": self._category,
            "colors": [c.hex for c in self._colors],
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "ColorPalette":
        """从字典创建"""
        return cls(
            name=data["name"],
            colors=data["colors"],
            category=data.get("category", "qualitative"),
        )


class PresetPalettes:
    """预设调色板"""
    
    # ==================== 顺序色 ====================
    
    @staticmethod
    def viridis() -> ColorPalette:
        """Viridis 顺序色"""
        colors = [
            "#440154", "#482777", "#3F4A8A", "#31678E", "#26838F",
            "#1F9D8A", "#6CCE5A", "#B6DE2B", "#FEE825"
        ]
        return ColorPalette("viridis", colors, "sequential")
    
    @staticmethod
    def plasma() -> ColorPalette:
        """Plasma 顺序色"""
        colors = [
            "#0D0887", "#46039F", "#7201A8", "#9C179E", "#BD3786",
            "#D8576B", "#ED7953", "#FB9F3A", "#FDC926", "#F0F921"
        ]
        return ColorPalette("plasma", colors, "sequential")
    
    @staticmethod
    def inferno() -> ColorPalette:
        """Inferno 顺序色"""
        colors = [
            "#000004", "#1B0C42", "#4B0C5B", "#781C6D", "#A52C60",
            "#CF4446", "#ED6925", "#FB9A06", "#FCFFA4"
        ]
        return ColorPalette("inferno", colors, "sequential")
    
    @staticmethod
    def magma() -> ColorPalette:
        """Magma 顺序色"""
        colors = [
            "#000004", "#1D1147", "#51127C", "#822681", "#B63679",
            "#E65164", "#FB8861", "#FEC287", "#FCFDBF"
        ]
        return ColorPalette("magma", colors, "sequential")
    
    @staticmethod
    def cividis() -> ColorPalette:
        """Cividis 顺序色（色盲友好）"""
        colors = [
            "#00204D", "#003570", "#00457A", "#00557D", "#1E6A71",
            "#4A8269", "#7A9B5A", "#A8B44D", "#D5CA46", "#FFEA46"
        ]
        return ColorPalette("cividis", colors, "sequential")
    
    # ==================== 发散色 ====================
    
    @staticmethod
    def rdbu() -> ColorPalette:
        """红-蓝发散色"""
        colors = [
            "#67001F", "#B2182B", "#D6604D", "#F4A582", "#FDDBC7",
            "#F7F7F7", "#D1E5F0", "#92C5DE", "#4393C3", "#2166AC", "#053061"
        ]
        return ColorPalette("RdBu", colors, "divergent")
    
    @staticmethod
    def coolwarm() -> ColorPalette:
        """冷-暖发散色"""
        colors = [
            "#3B4CC0", "#5C7BD8", "#7CA9E7", "#9CC8F2", "#BEE4F8",
            "#DCF0F9", "#F7F7F7", "#FDDDC9", "#FCC49F", "#F9A975",
            "#F08A54", "#E6652F", "#D33F0F"
        ]
        return ColorPalette("coolwarm", colors, "divergent")
    
    @staticmethod
    def seismic() -> ColorPalette:
        """Seismic 发散色"""
        colors = [
            "#000000", "#1A0000", "#330000", "#4D0000", "#660000",
            "#800000", "#B30000", "#E60000", "#FF3333", "#FF6666",
            "#FFFFFF", "#B3FFE6", "#80FFCC", "#4DFFB3", "#00FF99",
            "#00CC7A", "#00995C", "#00663D", "#00331F"
        ]
        return ColorPalette("seismic", colors, "divergent")
    
    @staticmethod
    def piyg() -> ColorPalette:
        """紫-绿发散色"""
        colors = [
            "#8E0152", "#C51B7D", "#DE77AE", "#F1B6DA", "#FDE0EF",
            "#F7F7F7", "#E6F5D0", "#B8E186", "#7FBC41", "#4D9221", "#276419"
        ]
        return ColorPalette("PiYG", colors, "divergent")
    
    # ==================== 定性色 ====================
    
    @staticmethod
    def set1() -> ColorPalette:
        """Set1 定性色"""
        colors = [
            "#E41A1C", "#377EB8", "#4DAF4A", "#984EA3", "#FF7F00",
            "#FFFF33", "#A65628", "#F781BF", "#999999"
        ]
        return ColorPalette("Set1", colors, "qualitative")
    
    @staticmethod
    def set2() -> ColorPalette:
        """Set2 定性色"""
        colors = [
            "#66C2A5", "#FC8D62", "#8DA0CB", "#E78AC3", "#A6D854",
            "#FFD92F", "#E5C494", "#B3B3B3"
        ]
        return ColorPalette("Set2", colors, "qualitative")
    
    @staticmethod
    def paired() -> ColorPalette:
        """Paired 定性色"""
        colors = [
            "#A6CEE3", "#1F78B4", "#B2DF8A", "#33A02C", "#FB9A99",
            "#E31A1C", "#FDBF6F", "#FF7F00", "#CAB2D6", "#6A3D9A",
            "#FFFF99", "#B15928"
        ]
        return ColorPalette("Paired", colors, "qualitative")
    
    @staticmethod
    def tab10() -> ColorPalette:
        """Tab10 定性色"""
        colors = [
            "#1F77B4", "#FF7F0E", "#2CA02C", "#D62728", "#9467BD",
            "#8C564B", "#E377C2", "#7F7F7F", "#BCBD22", "#17BECF"
        ]
        return ColorPalette("tab10", colors, "qualitative")
    
    @staticmethod
    def tab20() -> ColorPalette:
        """Tab20 定性色"""
        colors = [
            "#1F77B4", "#AEC7E8", "#FF7F0E", "#FFBB78", "#2CA02C",
            "#98DF8A", "#D62728", "#FF9896", "#9467BD", "#C5B0D5",
            "#8C564B", "#C49C94", "#E377C2", "#F7B6D3", "#7F7F7F",
            "#C7C7C7", "#BCBD22", "#DBDB8D", "#17BECF", "#9EDAE5"
        ]
        return ColorPalette("tab20", colors, "qualitative")
    
    # ==================== 期刊推荐色 ====================
    
    @staticmethod
    def nature() -> ColorPalette:
        """Nature 风格配色"""
        colors = [
            "#000000", "#E69F00", "#56B4E9", "#009E73", "#F0E442",
            "#0072B2", "#D55E00", "#CC79A7"
        ]
        return ColorPalette("Nature", colors, "qualitative")
    
    @staticmethod
    def science() -> ColorPalette:
        """Science 风格配色"""
        colors = [
            "#000000", "#006BA4", "#FF800E", "#ABABAB", "#595959",
            "#5F9ED1", "#C85200", "#898989"
        ]
        return ColorPalette("Science", colors, "qualitative")
    
    @staticmethod
    def ieee() -> ColorPalette:
        """IEEE 风格配色（色盲友好）"""
        colors = [
            "#000000", "#E69F00", "#56B4E9", "#009E73", "#F0E442",
            "#0072B2", "#D55E00", "#CC79A7"
        ]
        return ColorPalette("IEEE", colors, "qualitative")
    
    # ==================== 获取所有预设 ====================
    
    @staticmethod
    def get_all() -> Dict[str, ColorPalette]:
        """获取所有预设调色板"""
        return {
            # 顺序色
            "viridis": PresetPalettes.viridis(),
            "plasma": PresetPalettes.plasma(),
            "inferno": PresetPalettes.inferno(),
            "magma": PresetPalettes.magma(),
            "cividis": PresetPalettes.cividis(),
            # 发散色
            "RdBu": PresetPalettes.rdbu(),
            "coolwarm": PresetPalettes.coolwarm(),
            "seismic": PresetPalettes.seismic(),
            "PiYG": PresetPalettes.piyg(),
            # 定性色
            "Set1": PresetPalettes.set1(),
            "Set2": PresetPalettes.set2(),
            "Paired": PresetPalettes.paired(),
            "tab10": PresetPalettes.tab10(),
            "tab20": PresetPalettes.tab20(),
            # 期刊
            "Nature": PresetPalettes.nature(),
            "Science": PresetPalettes.science(),
            "IEEE": PresetPalettes.ieee(),
        }
    
    @staticmethod
    def get(name: str) -> Optional[ColorPalette]:
        """根据名称获取预设调色板"""
        return PresetPalettes.get_all().get(name)

