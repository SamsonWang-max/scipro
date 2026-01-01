"""
配色优化器
Color Optimizer

色盲友好检测、打印兼容性检查、对比度检查等
"""

from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import colorsys
import math

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ColorIssueType(Enum):
    """配色问题类型"""
    COLORBLIND_UNFRIENDLY = "colorblind_unfriendly"
    LOW_CONTRAST = "low_contrast"
    PRINT_INCOMPATIBLE = "print_incompatible"
    POOR_HARMONY = "poor_harmony"


@dataclass
class ColorIssue:
    """配色问题"""
    issue_type: ColorIssueType
    severity: str  # "low", "medium", "high"
    description: str
    affected_colors: List[str]
    suggestion: str


@dataclass
class ColorRecommendation:
    """配色建议"""
    original_colors: List[str]
    recommended_colors: List[str]
    reason: str
    score: float  # 改进评分


class ColorOptimizer:
    """配色优化器"""
    
    # WCAG 对比度标准
    WCAG_AA_NORMAL = 4.5
    WCAG_AA_LARGE = 3.0
    WCAG_AAA_NORMAL = 7.0
    WCAG_AAA_LARGE = 4.5
    
    def __init__(self):
        """初始化配色优化器"""
        pass
    
    def check_colors(self, colors: List[str]) -> List[ColorIssue]:
        """
        检查配色问题
        
        Args:
            colors: 颜色列表（HEX 格式）
            
        Returns:
            问题列表
        """
        issues = []
        
        # 色盲友好检测
        colorblind_issues = self._check_colorblind_friendly(colors)
        issues.extend(colorblind_issues)
        
        # 对比度检查
        contrast_issues = self._check_contrast(colors)
        issues.extend(contrast_issues)
        
        # 打印兼容性检查
        print_issues = self._check_print_compatibility(colors)
        issues.extend(print_issues)
        
        # 色彩和谐度检查
        harmony_issues = self._check_color_harmony(colors)
        issues.extend(harmony_issues)
        
        return issues
    
    def _check_colorblind_friendly(self, colors: List[str]) -> List[ColorIssue]:
        """检查色盲友好性"""
        issues = []
        
        # 转换为 RGB
        rgb_colors = [self._hex_to_rgb(c) for c in colors]
        
        # 检查红绿色盲
        protanopia_colors = [self._simulate_protanopia(rgb) for rgb in rgb_colors]
        if len(set(tuple(c) for c in protanopia_colors)) < len(rgb_colors) * 0.8:
            issues.append(ColorIssue(
                issue_type=ColorIssueType.COLORBLIND_UNFRIENDLY,
                severity="high",
                description="颜色在红绿色盲（Protanopia）下难以区分",
                affected_colors=colors,
                suggestion="使用更多亮度对比，而非色相对比"
            ))
        
        # 检查蓝黄色盲
        tritanopia_colors = [self._simulate_tritanopia(rgb) for rgb in rgb_colors]
        if len(set(tuple(c) for c in tritanopia_colors)) < len(rgb_colors) * 0.8:
            issues.append(ColorIssue(
                issue_type=ColorIssueType.COLORBLIND_UNFRIENDLY,
                severity="medium",
                description="颜色在蓝黄色盲（Tritanopia）下难以区分",
                affected_colors=colors,
                suggestion="调整色相差异，增加亮度差异"
            ))
        
        return issues
    
    def _check_contrast(self, colors: List[str]) -> List[ColorIssue]:
        """检查对比度"""
        issues = []
        
        # 检查每对颜色的对比度
        for i, color1 in enumerate(colors):
            for color2 in colors[i+1:]:
                contrast = self._calculate_contrast(color1, color2)
                
                if contrast < self.WCAG_AA_NORMAL:
                    issues.append(ColorIssue(
                        issue_type=ColorIssueType.LOW_CONTRAST,
                        severity="high" if contrast < 3.0 else "medium",
                        description=f"对比度过低: {contrast:.2f} (需要 ≥{self.WCAG_AA_NORMAL})",
                        affected_colors=[color1, color2],
                        suggestion=f"增加亮度差异或使用更高对比度的颜色"
                    ))
        
        return issues
    
    def _check_print_compatibility(self, colors: List[str]) -> List[ColorIssue]:
        """检查打印兼容性"""
        issues = []
        
        for color in colors:
            # 转换为灰度
            gray = self._color_to_grayscale(color)
            
            # 检查是否太浅（打印时可能看不清）
            if gray > 200:
                issues.append(ColorIssue(
                    issue_type=ColorIssueType.PRINT_INCOMPATIBLE,
                    severity="medium",
                    description=f"颜色太浅，打印时可能看不清（灰度值: {gray:.0f}）",
                    affected_colors=[color],
                    suggestion="使用更深的颜色或添加边框"
                ))
            
            # 检查是否太深
            if gray < 50:
                issues.append(ColorIssue(
                    issue_type=ColorIssueType.PRINT_INCOMPATIBLE,
                    severity="low",
                    description=f"颜色很深（灰度值: {gray:.0f}）",
                    affected_colors=[color],
                    suggestion="确保在浅色背景上可见"
                ))
        
        return issues
    
    def _check_color_harmony(self, colors: List[str]) -> List[ColorIssue]:
        """检查色彩和谐度"""
        issues = []
        
        if len(colors) < 2:
            return issues
        
        # 转换为 HSL
        hsl_colors = [self._rgb_to_hsl(self._hex_to_rgb(c)) for c in colors]
        
        # 检查色相分布
        hues = [h for h, s, l in hsl_colors]
        hue_variance = self._variance(hues)
        
        # 如果色相过于分散，可能不和谐
        if hue_variance > 0.15:  # 阈值可调
            issues.append(ColorIssue(
                issue_type=ColorIssueType.POOR_HARMONY,
                severity="low",
                description="色相分布较散，可能不够和谐",
                affected_colors=colors,
                suggestion="使用色相相近的颜色或采用色轮上对称的颜色"
            ))
        
        return issues
    
    def recommend_colors(
        self,
        original_colors: List[str],
        count: Optional[int] = None
    ) -> List[ColorRecommendation]:
        """
        推荐配色方案
        
        Args:
            original_colors: 原始颜色列表
            count: 推荐颜色数量（None 表示与原始数量相同）
            
        Returns:
            推荐方案列表
        """
        if count is None:
            count = len(original_colors)
        
        recommendations = []
        
        # 色盲友好方案
        cb_colors = self._generate_colorblind_friendly_palette(count)
        cb_score = self._evaluate_colors(cb_colors)
        recommendations.append(ColorRecommendation(
            original_colors=original_colors,
            recommended_colors=cb_colors,
            reason="色盲友好配色方案",
            score=cb_score
        ))
        
        # 高对比度方案
        hc_colors = self._generate_high_contrast_palette(count)
        hc_score = self._evaluate_colors(hc_colors)
        recommendations.append(ColorRecommendation(
            original_colors=original_colors,
            recommended_colors=hc_colors,
            reason="高对比度配色方案",
            score=hc_score
        ))
        
        # 和谐配色方案
        harmony_colors = self._generate_harmony_palette(count)
        harmony_score = self._evaluate_colors(harmony_colors)
        recommendations.append(ColorRecommendation(
            original_colors=original_colors,
            recommended_colors=harmony_colors,
            reason="和谐配色方案",
            score=harmony_score
        ))
        
        return recommendations
    
    def _hex_to_rgb(self, hex_color: str) -> Tuple[int, int, int]:
        """HEX 转 RGB"""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def _rgb_to_hex(self, r: int, g: int, b: int) -> str:
        """RGB 转 HEX"""
        return f"#{r:02x}{g:02x}{b:02x}"
    
    def _rgb_to_hsl(self, rgb: Tuple[int, int, int]) -> Tuple[float, float, float]:
        """RGB 转 HSL"""
        r, g, b = [x / 255.0 for x in rgb]
        return colorsys.rgb_to_hls(r, g, b)
    
    def _hsl_to_rgb(self, hsl: Tuple[float, float, float]) -> Tuple[int, int, int]:
        """HSL 转 RGB"""
        h, l, s = hsl
        r, g, b = colorsys.hls_to_rgb(h, l, s)
        return (int(r * 255), int(g * 255), int(b * 255))
    
    def _simulate_protanopia(self, rgb: Tuple[int, int, int]) -> Tuple[int, int, int]:
        """模拟红绿色盲（简化版）"""
        # 简化算法：减少红色通道
        r, g, b = rgb
        new_r = int(r * 0.567 + g * 0.433)
        return (new_r, g, b)
    
    def _simulate_tritanopia(self, rgb: Tuple[int, int, int]) -> Tuple[int, int, int]:
        """模拟蓝黄色盲（简化版）"""
        r, g, b = rgb
        new_b = int(r * 0.95 + g * 0.05)
        return (r, g, new_b)
    
    def _calculate_contrast(self, color1: str, color2: str) -> float:
        """计算对比度（WCAG 标准）"""
        rgb1 = self._hex_to_rgb(color1)
        rgb2 = self._hex_to_rgb(color2)
        
        l1 = self._relative_luminance(rgb1)
        l2 = self._relative_luminance(rgb2)
        
        lighter = max(l1, l2)
        darker = min(l1, l2)
        
        return (lighter + 0.05) / (darker + 0.05)
    
    def _relative_luminance(self, rgb: Tuple[int, int, int]) -> float:
        """计算相对亮度"""
        r, g, b = rgb
        
        def linearize(c):
            c = c / 255.0
            if c <= 0.03928:
                return c / 12.92
            return ((c + 0.055) / 1.055) ** 2.4
        
        return 0.2126 * linearize(r) + 0.7152 * linearize(g) + 0.0722 * linearize(b)
    
    def _color_to_grayscale(self, color: str) -> float:
        """转换为灰度值"""
        r, g, b = self._hex_to_rgb(color)
        # 使用标准灰度转换公式
        return 0.299 * r + 0.587 * g + 0.114 * b
    
    def _variance(self, values: List[float]) -> float:
        """计算方差"""
        if not values:
            return 0.0
        mean = sum(values) / len(values)
        return sum((x - mean) ** 2 for x in values) / len(values)
    
    def _generate_colorblind_friendly_palette(self, count: int) -> List[str]:
        """生成色盲友好调色板"""
        # 使用色盲友好的颜色
        base_colors = [
            "#000000", "#0072B2", "#56B4E9", "#009E73",
            "#F0E442", "#E69F00", "#D55E00", "#CC79A7"
        ]
        
        colors = []
        for i in range(count):
            idx = i % len(base_colors)
            colors.append(base_colors[idx])
        
        return colors
    
    def _generate_high_contrast_palette(self, count: int) -> List[str]:
        """生成高对比度调色板"""
        # 使用高对比度颜色对
        colors = []
        for i in range(count):
            if i % 2 == 0:
                colors.append("#000000")  # 黑色
            else:
                colors.append("#FFFFFF")  # 白色
        
        # 如果需要更多颜色，使用彩色高对比度组合
        if count > 2:
            high_contrast_colors = ["#FF0000", "#00FF00", "#0000FF", "#FFFF00"]
            for i in range(2, count):
                colors[i] = high_contrast_colors[(i - 2) % len(high_contrast_colors)]
        
        return colors
    
    def _generate_harmony_palette(self, count: int) -> List[str]:
        """生成和谐配色方案"""
        # 使用色相环上的相邻颜色
        colors = []
        base_hue = 0.0  # 红色起点
        for i in range(count):
            hue = (base_hue + i * (1.0 / count)) % 1.0
            # 使用中等饱和度和亮度
            rgb = self._hsl_to_rgb((hue, 0.7, 0.5))
            colors.append(self._rgb_to_hex(*rgb))
        
        return colors
    
    def _evaluate_colors(self, colors: List[str]) -> float:
        """评估配色质量（0-1）"""
        if not colors:
            return 0.0
        
        score = 1.0
        
        # 检查对比度
        min_contrast = float('inf')
        for i, c1 in enumerate(colors):
            for c2 in colors[i+1:]:
                contrast = self._calculate_contrast(c1, c2)
                min_contrast = min(min_contrast, contrast)
        
        # 对比度评分
        if min_contrast < self.WCAG_AA_NORMAL:
            score *= 0.5
        elif min_contrast < self.WCAG_AAA_NORMAL:
            score *= 0.8
        
        return score

