"""
模板匹配器
Template Matcher

从参考图片分析布局结构并匹配模板
"""

from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass

try:
    from PIL import Image
    import numpy as np
except ImportError:
    Image = None
    np = None

from src.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class TemplateMatch:
    """模板匹配结果"""
    template_id: str
    similarity: float  # 相似度（0-1）
    layout_structure: Dict[str, Any]
    color_scheme: List[str]
    typography_params: Dict[str, Any]


class TemplateMatcher:
    """模板匹配器"""
    
    def __init__(self):
        """初始化模板匹配器"""
        self._templates: Dict[str, Dict[str, Any]] = {}
    
    def analyze_reference_image(
        self,
        image_path: Path
    ) -> Dict[str, Any]:
        """
        分析参考图片
        
        Args:
            image_path: 参考图片路径
            
        Returns:
            分析结果（布局结构、配色方案、排版参数）
        """
        if Image is None:
            logger.error("PIL 未安装，无法分析图片")
            return {}
        
        try:
            img = Image.open(image_path)
            img_array = np.array(img)
            
            # 分析布局结构
            layout = self._analyze_layout(img_array)
            
            # 提取配色方案
            colors = self._extract_color_scheme(img_array)
            
            # 提取排版参数
            typography = self._extract_typography(img_array)
            
            return {
                "layout": layout,
                "color_scheme": colors,
                "typography": typography,
                "image_size": img.size,
            }
        
        except Exception as e:
            logger.error(f"分析参考图片失败: {e}")
            return {}
    
    def match_templates(
        self,
        analysis_result: Dict[str, Any],
        top_k: int = 5
    ) -> List[TemplateMatch]:
        """
        匹配相似模板
        
        Args:
            analysis_result: 分析结果
            top_k: 返回前 K 个匹配结果
            
        Returns:
            匹配结果列表（按相似度排序）
        """
        matches = []
        
        for template_id, template_info in self._templates.items():
            similarity = self._calculate_similarity(analysis_result, template_info)
            matches.append(TemplateMatch(
                template_id=template_id,
                similarity=similarity,
                layout_structure=template_info.get("layout", {}),
                color_scheme=template_info.get("color_scheme", []),
                typography_params=template_info.get("typography", {})
            ))
        
        # 按相似度排序
        matches.sort(key=lambda m: m.similarity, reverse=True)
        
        return matches[:top_k]
    
    def _analyze_layout(self, image_array: np.ndarray) -> Dict[str, Any]:
        """分析布局结构"""
        layout = {
            "grid_structure": None,
            "element_regions": [],
        }
        
        # 简单的布局分析（基于边缘检测）
        # TODO: 实现更复杂的布局分析
        
        height, width = image_array.shape[:2]
        
        # 检测网格结构
        # 简化实现：假设是网格布局
        layout["grid_structure"] = {
            "rows": 2,
            "cols": 3,
            "estimated": True
        }
        
        return layout
    
    def _extract_color_scheme(self, image_array: np.ndarray, k: int = 5) -> List[str]:
        """提取配色方案（K-means 聚类）"""
        if np is None:
            return []
        
        try:
            # 将图像重塑为像素列表
            pixels = image_array.reshape(-1, image_array.shape[-1])
            
            # 简化：直接采样主要颜色
            # 实际可以使用 K-means 聚类
            unique_colors, counts = np.unique(
                pixels.reshape(-1, pixels.shape[-1]),
                axis=0,
                return_counts=True
            )
            
            # 选择出现频率最高的 K 个颜色
            top_indices = np.argsort(counts)[-k:][::-1]
            top_colors = unique_colors[top_indices]
            
            # 转换为 HEX
            color_scheme = []
            for color in top_colors:
                if len(color) >= 3:
                    hex_color = f"#{int(color[0]):02x}{int(color[1]):02x}{int(color[2]):02x}"
                    color_scheme.append(hex_color)
            
            return color_scheme
        
        except Exception as e:
            logger.error(f"提取配色方案失败: {e}")
            return []
    
    def _extract_typography(self, image_array: np.ndarray) -> Dict[str, Any]:
        """提取排版参数"""
        typography = {
            "estimated_font_size": 12,
            "estimated_line_spacing": 1.5,
        }
        
        # TODO: 使用 OCR 或文本检测提取字体信息
        # 简化实现
        
        return typography
    
    def _calculate_similarity(
        self,
        analysis_result: Dict[str, Any],
        template_info: Dict[str, Any]
    ) -> float:
        """计算相似度"""
        similarity = 0.0
        
        # 布局相似度
        layout_sim = self._compare_layouts(
            analysis_result.get("layout", {}),
            template_info.get("layout", {})
        )
        similarity += layout_sim * 0.4
        
        # 配色相似度
        color_sim = self._compare_color_schemes(
            analysis_result.get("color_scheme", []),
            template_info.get("color_scheme", [])
        )
        similarity += color_sim * 0.4
        
        # 排版相似度
        typo_sim = self._compare_typography(
            analysis_result.get("typography", {}),
            template_info.get("typography", {})
        )
        similarity += typo_sim * 0.2
        
        return similarity
    
    def _compare_layouts(
        self,
        layout1: Dict[str, Any],
        layout2: Dict[str, Any]
    ) -> float:
        """比较布局相似度"""
        # 简化实现
        grid1 = layout1.get("grid_structure", {})
        grid2 = layout2.get("grid_structure", {})
        
        if not grid1 or not grid2:
            return 0.5
        
        rows_diff = abs(grid1.get("rows", 0) - grid2.get("rows", 0))
        cols_diff = abs(grid1.get("cols", 0) - grid2.get("cols", 0))
        
        max_diff = max(rows_diff + cols_diff, 1)
        similarity = 1.0 / max_diff
        
        return min(1.0, similarity)
    
    def _compare_color_schemes(
        self,
        scheme1: List[str],
        scheme2: List[str]
    ) -> float:
        """比较配色方案相似度"""
        if not scheme1 or not scheme2:
            return 0.0
        
        # 简化的颜色距离计算
        # 实际可以使用更复杂的颜色空间距离
        
        matches = 0
        for c1 in scheme1[:5]:
            for c2 in scheme2[:5]:
                if self._colors_similar(c1, c2):
                    matches += 1
                    break
        
        return matches / max(len(scheme1), len(scheme2))
    
    def _compare_typography(
        self,
        typo1: Dict[str, Any],
        typo2: Dict[str, Any]
    ) -> float:
        """比较排版相似度"""
        # 简化实现
        return 0.5
    
    def _colors_similar(self, color1: str, color2: str, threshold: int = 30) -> bool:
        """检查两个颜色是否相似"""
        try:
            def hex_to_rgb(hex_color):
                hex_color = hex_color.lstrip('#')
                return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            
            rgb1 = hex_to_rgb(color1)
            rgb2 = hex_to_rgb(color2)
            
            distance = sum(abs(a - b) for a, b in zip(rgb1, rgb2))
            return distance < threshold * 3
        
        except:
            return False
    
    def register_template(
        self,
        template_id: str,
        template_info: Dict[str, Any]
    ) -> None:
        """注册模板"""
        self._templates[template_id] = template_info

