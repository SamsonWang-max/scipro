"""
颜色类
Color Class

支持 RGB, RGBA, HEX, HSL, CMYK 表示和转换。
"""

import re
from typing import Optional, Tuple, Union
from dataclasses import dataclass

import numpy as np


class ColorError(Exception):
    """颜色错误"""
    pass


@dataclass
class Color:
    """
    颜色类
    
    支持多种颜色表示和转换。
    """
    
    def __init__(
        self,
        r: Optional[float] = None,
        g: Optional[float] = None,
        b: Optional[float] = None,
        a: float = 1.0,
        hex_color: Optional[str] = None,
        hsl: Optional[Tuple[float, float, float]] = None,
        cmyk: Optional[Tuple[float, float, float, float]] = None,
    ):
        """
        初始化颜色
        
        支持多种初始化方式：
        1. RGB: Color(r=255, g=128, b=64)
        2. HEX: Color(hex_color="#FF8040")
        3. HSL: Color(hsl=(0.08, 1.0, 0.63))
        4. CMYK: Color(cmyk=(0.0, 0.5, 0.75, 0.0))
        """
        if hex_color:
            r, g, b = self._hex_to_rgb(hex_color)
        elif hsl:
            r, g, b = self._hsl_to_rgb(*hsl)
        elif cmyk:
            r, g, b = self._cmyk_to_rgb(*cmyk)
        
        if r is None or g is None or b is None:
            raise ColorError("必须提供 RGB、HEX、HSL 或 CMYK 值")
        
        # 归一化到 [0, 1]
        if r > 1.0 or g > 1.0 or b > 1.0:
            self._r = r / 255.0
            self._g = g / 255.0
            self._b = b / 255.0
        else:
            self._r = float(r)
            self._g = float(g)
            self._b = float(b)
        
        self._a = float(a)
        
        # 确保范围
        self._r = max(0.0, min(1.0, self._r))
        self._g = max(0.0, min(1.0, self._g))
        self._b = max(0.0, min(1.0, self._b))
        self._a = max(0.0, min(1.0, self._a))
    
    @property
    def r(self) -> float:
        """红色分量 [0, 1]"""
        return self._r
    
    @property
    def g(self) -> float:
        """绿色分量 [0, 1]"""
        return self._g
    
    @property
    def b(self) -> float:
        """蓝色分量 [0, 1]"""
        return self._b
    
    @property
    def a(self) -> float:
        """Alpha 分量 [0, 1]"""
        return self._a
    
    @property
    def rgb(self) -> Tuple[float, float, float]:
        """RGB 元组 [0, 1]"""
        return (self._r, self._g, self._b)
    
    @property
    def rgba(self) -> Tuple[float, float, float, float]:
        """RGBA 元组 [0, 1]"""
        return (self._r, self._g, self._b, self._a)
    
    @property
    def rgb_uint8(self) -> Tuple[int, int, int]:
        """RGB 元组 [0, 255]"""
        return (int(self._r * 255), int(self._g * 255), int(self._b * 255))
    
    @property
    def rgba_uint8(self) -> Tuple[int, int, int, int]:
        """RGBA 元组 [0, 255]"""
        return (int(self._r * 255), int(self._g * 255), int(self._b * 255), int(self._a * 255))
    
    @property
    def hex(self) -> str:
        """HEX 字符串"""
        return f"#{int(self._r * 255):02x}{int(self._g * 255):02x}{int(self._b * 255):02x}"
    
    @property
    def hex_alpha(self) -> str:
        """带 Alpha 的 HEX 字符串"""
        return f"#{int(self._r * 255):02x}{int(self._g * 255):02x}{int(self._b * 255):02x}{int(self._a * 255):02x}"
    
    @property
    def hsl(self) -> Tuple[float, float, float]:
        """HSL 元组"""
        return self._rgb_to_hsl(self._r, self._g, self._b)
    
    @property
    def cmyk(self) -> Tuple[float, float, float, float]:
        """CMYK 元组"""
        return self._rgb_to_cmyk(self._r, self._g, self._b)
    
    # ==================== 转换方法 ====================
    
    @staticmethod
    def _hex_to_rgb(hex_color: str) -> Tuple[float, float, float]:
        """HEX 转 RGB"""
        hex_color = hex_color.lstrip("#")
        
        if len(hex_color) == 3:
            hex_color = "".join(c * 2 for c in hex_color)
        
        if len(hex_color) != 6:
            raise ColorError(f"无效的 HEX 颜色: {hex_color}")
        
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        
        return (r, g, b)
    
    @staticmethod
    def _rgb_to_hsl(r: float, g: float, b: float) -> Tuple[float, float, float]:
        """RGB 转 HSL"""
        max_val = max(r, g, b)
        min_val = min(r, g, b)
        delta = max_val - min_val
        
        # 亮度
        l = (max_val + min_val) / 2.0
        
        if delta == 0:
            h = s = 0.0
        else:
            # 饱和度
            if l < 0.5:
                s = delta / (max_val + min_val)
            else:
                s = delta / (2.0 - max_val - min_val)
            
            # 色相
            if max_val == r:
                h = ((g - b) / delta) % 6.0
            elif max_val == g:
                h = (b - r) / delta + 2.0
            else:
                h = (r - g) / delta + 4.0
            
            h /= 6.0
        
        return (h, s, l)
    
    @staticmethod
    def _hsl_to_rgb(h: float, s: float, l: float) -> Tuple[float, float, float]:
        """HSL 转 RGB"""
        if s == 0:
            r = g = b = l
        else:
            def hue_to_rgb(p, q, t):
                if t < 0:
                    t += 1
                if t > 1:
                    t -= 1
                if t < 1/6:
                    return p + (q - p) * 6 * t
                if t < 1/2:
                    return q
                if t < 2/3:
                    return p + (q - p) * (2/3 - t) * 6
                return p
            
            if l < 0.5:
                q = l * (1 + s)
            else:
                q = l + s - l * s
            
            p = 2 * l - q
            
            r = hue_to_rgb(p, q, h + 1/3)
            g = hue_to_rgb(p, q, h)
            b = hue_to_rgb(p, q, h - 1/3)
        
        return (r, g, b)
    
    @staticmethod
    def _rgb_to_cmyk(r: float, g: float, b: float) -> Tuple[float, float, float, float]:
        """RGB 转 CMYK"""
        k = 1.0 - max(r, g, b)
        
        if k == 1.0:
            return (0.0, 0.0, 0.0, 1.0)
        
        c = (1.0 - r - k) / (1.0 - k)
        m = (1.0 - g - k) / (1.0 - k)
        y = (1.0 - b - k) / (1.0 - k)
        
        return (c, m, y, k)
    
    @staticmethod
    def _cmyk_to_rgb(c: float, m: float, y: float, k: float) -> Tuple[float, float, float]:
        """CMYK 转 RGB"""
        r = (1.0 - c) * (1.0 - k)
        g = (1.0 - m) * (1.0 - k)
        b = (1.0 - y) * (1.0 - k)
        
        return (r, g, b)
    
    # ==================== 实用方法 ====================
    
    def lighter(self, factor: float = 0.2) -> "Color":
        """变亮"""
        h, s, l = self.hsl
        l = min(1.0, l + factor)
        r, g, b = self._hsl_to_rgb(h, s, l)
        return Color(r=r, g=g, b=b, a=self._a)
    
    def darker(self, factor: float = 0.2) -> "Color":
        """变暗"""
        h, s, l = self.hsl
        l = max(0.0, l - factor)
        r, g, b = self._hsl_to_rgb(h, s, l)
        return Color(r=r, g=g, b=b, a=self._a)
    
    def saturate(self, factor: float = 0.2) -> "Color":
        """增加饱和度"""
        h, s, l = self.hsl
        s = min(1.0, s + factor)
        r, g, b = self._hsl_to_rgb(h, s, l)
        return Color(r=r, g=g, b=b, a=self._a)
    
    def desaturate(self, factor: float = 0.2) -> "Color":
        """降低饱和度"""
        h, s, l = self.hsl
        s = max(0.0, s - factor)
        r, g, b = self._hsl_to_rgb(h, s, l)
        return Color(r=r, g=g, b=b, a=self._a)
    
    def with_alpha(self, alpha: float) -> "Color":
        """设置透明度"""
        return Color(r=self._r, g=self._g, b=self._b, a=alpha)
    
    def contrast_ratio(self, other: "Color") -> float:
        """
        计算对比度（WCAG 标准）
        
        Returns:
            对比度比例（>= 4.5 符合 AA 标准，>= 7 符合 AAA 标准）
        """
        def luminance(r, g, b):
            def to_linear(c):
                if c <= 0.03928:
                    return c / 12.92
                return ((c + 0.055) / 1.055) ** 2.4
            
            r = to_linear(r)
            g = to_linear(g)
            b = to_linear(b)
            return 0.2126 * r + 0.7152 * g + 0.0722 * b
        
        l1 = luminance(self._r, self._g, self._b)
        l2 = luminance(other._r, other._g, other._b)
        
        lighter = max(l1, l2)
        darker = min(l1, l2)
        
        return (lighter + 0.05) / (darker + 0.05)
    
    def is_colorblind_friendly(self, colorblind_type: str = "deutan") -> bool:
        """
        检查是否对色盲友好
        
        Args:
            colorblind_type: 色盲类型 ("deutan", "protan", "tritan")
            
        Returns:
            是否友好
        """
        # 简化检查：检查是否使用区分度足够的颜色
        # 实际应该使用专门的色盲模拟算法
        h, s, l = self.hsl
        
        # 避免红绿色盲问题区域
        if colorblind_type in ["deutan", "protan"]:
            # 避免在 0.0-0.15 和 0.5-0.65 的色相范围（红绿色）
            if 0.0 <= h <= 0.15 or 0.5 <= h <= 0.65:
                return s < 0.5  # 低饱和度的红绿色可以接受
        
        return True
    
    def to_dict(self) -> dict:
        """序列化为字典"""
        return {
            "r": self._r,
            "g": self._g,
            "b": self._b,
            "a": self._a,
            "hex": self.hex,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Color":
        """从字典创建"""
        if "hex" in data:
            return cls(hex_color=data["hex"], a=data.get("a", 1.0))
        else:
            return cls(
                r=data.get("r"),
                g=data.get("g"),
                b=data.get("b"),
                a=data.get("a", 1.0)
            )
    
    def __repr__(self) -> str:
        return f"Color(hex='{self.hex}', rgba={self.rgba})"
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Color):
            return False
        return (abs(self._r - other._r) < 1e-6 and
                abs(self._g - other._g) < 1e-6 and
                abs(self._b - other._b) < 1e-6 and
                abs(self._a - other._a) < 1e-6)
    
    # 常用颜色常量
    @classmethod
    def black(cls) -> "Color":
        return cls(0, 0, 0)
    
    @classmethod
    def white(cls) -> "Color":
        return cls(1, 1, 1)
    
    @classmethod
    def red(cls) -> "Color":
        return cls(1, 0, 0)
    
    @classmethod
    def green(cls) -> "Color":
        return cls(0, 1, 0)
    
    @classmethod
    def blue(cls) -> "Color":
        return cls(0, 0, 1)
    
    @classmethod
    def transparent(cls) -> "Color":
        return cls(1, 1, 1, 0.0)

