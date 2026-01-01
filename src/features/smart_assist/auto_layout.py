"""
自动布局建议
Auto Layout Advisor

分析当前元素并推荐最优布局方案
"""

from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import math

from src.utils.logger import get_logger

logger = get_logger(__name__)


class LayoutType(Enum):
    """布局类型"""
    GRID = "grid"
    HORIZONTAL = "horizontal"
    VERTICAL = "vertical"
    CIRCULAR = "circular"
    CUSTOM = "custom"


@dataclass
class ElementInfo:
    """元素信息"""
    element_id: str
    x: float
    y: float
    width: float
    height: float
    element_type: str = "unknown"
    priority: int = 0  # 优先级（数字越大优先级越高）


@dataclass
class LayoutRecommendation:
    """布局建议"""
    layout_type: LayoutType
    positions: Dict[str, Tuple[float, float]]  # {element_id: (x, y)}
    spacing: float = 10.0
    alignment: str = "center"
    score: float = 0.0  # 评分（0-1，越高越好）
    description: str = ""


class AutoLayoutAdvisor:
    """自动布局建议器"""
    
    def __init__(self):
        """初始化布局建议器"""
        self._min_spacing = 10.0
        self._preferred_spacing = 20.0
        self._canvas_width = 1920.0
        self._canvas_height = 1080.0
    
    def analyze_and_recommend(
        self,
        elements: List[ElementInfo],
        canvas_width: float = 1920.0,
        canvas_height: float = 1080.0
    ) -> List[LayoutRecommendation]:
        """
        分析元素并推荐布局方案
        
        Args:
            elements: 元素列表
            canvas_width: 画布宽度
            canvas_height: 画布高度
            
        Returns:
            推荐方案列表（按评分排序）
        """
        if not elements:
            return []
        
        self._canvas_width = canvas_width
        self._canvas_height = canvas_height
        
        recommendations = []
        
        # 网格布局
        grid_rec = self._recommend_grid_layout(elements)
        if grid_rec:
            recommendations.append(grid_rec)
        
        # 水平布局
        horizontal_rec = self._recommend_horizontal_layout(elements)
        if horizontal_rec:
            recommendations.append(horizontal_rec)
        
        # 垂直布局
        vertical_rec = self._recommend_vertical_layout(elements)
        if vertical_rec:
            recommendations.append(vertical_rec)
        
        # 按评分排序
        recommendations.sort(key=lambda r: r.score, reverse=True)
        
        return recommendations
    
    def _recommend_grid_layout(self, elements: List[ElementInfo]) -> Optional[LayoutRecommendation]:
        """推荐网格布局"""
        if not elements:
            return None
        
        # 计算网格行列数
        count = len(elements)
        cols = int(math.ceil(math.sqrt(count)))
        rows = int(math.ceil(count / cols))
        
        # 计算元素平均尺寸
        avg_width = sum(e.width for e in elements) / len(elements)
        avg_height = sum(e.height for e in elements) / len(elements)
        
        # 计算间距
        total_width = cols * avg_width
        total_height = rows * avg_height
        spacing_x = (self._canvas_width - total_width) / (cols + 1) if cols > 1 else 0
        spacing_y = (self._canvas_height - total_height) / (rows + 1) if rows > 1 else 0
        spacing = min(spacing_x, spacing_y, self._preferred_spacing * 2)
        
        # 居中偏移
        offset_x = (self._canvas_width - (cols * avg_width + (cols - 1) * spacing)) / 2
        offset_y = (self._canvas_height - (rows * avg_height + (rows - 1) * spacing)) / 2
        
        # 计算位置
        positions = {}
        for i, element in enumerate(elements):
            row = i // cols
            col = i % cols
            x = offset_x + col * (avg_width + spacing)
            y = offset_y + row * (avg_height + spacing)
            positions[element.element_id] = (x, y)
        
        # 计算评分
        score = self._evaluate_layout(elements, positions, spacing)
        
        return LayoutRecommendation(
            layout_type=LayoutType.GRID,
            positions=positions,
            spacing=spacing,
            alignment="center",
            score=score,
            description=f"{rows}×{cols} 网格布局"
        )
    
    def _recommend_horizontal_layout(self, elements: List[ElementInfo]) -> Optional[LayoutRecommendation]:
        """推荐水平布局"""
        if not elements:
            return None
        
        # 按优先级和 Y 坐标排序
        sorted_elements = sorted(elements, key=lambda e: (e.priority, e.y))
        
        # 计算总宽度
        total_width = sum(e.width for e in sorted_elements)
        spacing = min(
            (self._canvas_width - total_width) / (len(sorted_elements) + 1),
            self._preferred_spacing * 2
        )
        
        # 居中
        offset_x = (self._canvas_width - (total_width + (len(sorted_elements) - 1) * spacing)) / 2
        center_y = self._canvas_height / 2
        
        positions = {}
        current_x = offset_x
        for element in sorted_elements:
            x = current_x
            y = center_y - element.height / 2
            positions[element.element_id] = (x, y)
            current_x += element.width + spacing
        
        score = self._evaluate_layout(elements, positions, spacing)
        
        return LayoutRecommendation(
            layout_type=LayoutType.HORIZONTAL,
            positions=positions,
            spacing=spacing,
            alignment="center",
            score=score,
            description="水平排列布局"
        )
    
    def _recommend_vertical_layout(self, elements: List[ElementInfo]) -> Optional[LayoutRecommendation]:
        """推荐垂直布局"""
        if not elements:
            return None
        
        # 按优先级和 X 坐标排序
        sorted_elements = sorted(elements, key=lambda e: (e.priority, e.x))
        
        # 计算总高度
        total_height = sum(e.height for e in sorted_elements)
        spacing = min(
            (self._canvas_height - total_height) / (len(sorted_elements) + 1),
            self._preferred_spacing * 2
        )
        
        # 居中
        offset_y = (self._canvas_height - (total_height + (len(sorted_elements) - 1) * spacing)) / 2
        center_x = self._canvas_width / 2
        
        positions = {}
        current_y = offset_y
        for element in sorted_elements:
            x = center_x - element.width / 2
            y = current_y
            positions[element.element_id] = (x, y)
            current_y += element.height + spacing
        
        score = self._evaluate_layout(elements, positions, spacing)
        
        return LayoutRecommendation(
            layout_type=LayoutType.VERTICAL,
            positions=positions,
            spacing=spacing,
            alignment="center",
            score=score,
            description="垂直排列布局"
        )
    
    def _evaluate_layout(
        self,
        elements: List[ElementInfo],
        positions: Dict[str, Tuple[float, float]],
        spacing: float
    ) -> float:
        """
        评估布局质量
        
        Returns:
            评分（0-1）
        """
        if not elements:
            return 0.0
        
        score = 1.0
        
        # 检查重叠
        overlap_penalty = self._check_overlaps(elements, positions)
        score *= (1.0 - overlap_penalty)
        
        # 检查边界
        boundary_penalty = self._check_boundaries(elements, positions)
        score *= (1.0 - boundary_penalty)
        
        # 检查间距
        spacing_score = min(spacing / self._preferred_spacing, 1.0)
        score *= (0.7 + 0.3 * spacing_score)
        
        # 检查对齐
        alignment_score = self._check_alignment(elements, positions)
        score *= (0.8 + 0.2 * alignment_score)
        
        return max(0.0, min(1.0, score))
    
    def _check_overlaps(
        self,
        elements: List[ElementInfo],
        positions: Dict[str, Tuple[float, float]]
    ) -> float:
        """检查重叠（返回惩罚值 0-1）"""
        overlaps = 0
        total_pairs = len(elements) * (len(elements) - 1) / 2
        
        if total_pairs == 0:
            return 0.0
        
        for i, elem1 in enumerate(elements):
            pos1 = positions.get(elem1.element_id)
            if not pos1:
                continue
            
            for elem2 in elements[i+1:]:
                pos2 = positions.get(elem2.element_id)
                if not pos2:
                    continue
                
                # 检查矩形重叠
                if self._rectangles_overlap(
                    pos1[0], pos1[1], elem1.width, elem1.height,
                    pos2[0], pos2[1], elem2.width, elem2.height
                ):
                    overlaps += 1
        
        return overlaps / total_pairs if total_pairs > 0 else 0.0
    
    def _rectangles_overlap(
        self, x1: float, y1: float, w1: float, h1: float,
        x2: float, y2: float, w2: float, h2: float
    ) -> bool:
        """检查两个矩形是否重叠"""
        return not (x1 + w1 <= x2 or x2 + w2 <= x1 or y1 + h1 <= y2 or y2 + h2 <= y1)
    
    def _check_boundaries(
        self,
        elements: List[ElementInfo],
        positions: Dict[str, Tuple[float, float]]
    ) -> float:
        """检查边界（返回惩罚值 0-1）"""
        out_of_bounds = 0
        
        for element in elements:
            pos = positions.get(element.element_id)
            if not pos:
                out_of_bounds += 1
                continue
            
            x, y = pos
            if (x < 0 or x + element.width > self._canvas_width or
                y < 0 or y + element.height > self._canvas_height):
                out_of_bounds += 1
        
        return out_of_bounds / len(elements) if elements else 0.0
    
    def _check_alignment(
        self,
        elements: List[ElementInfo],
        positions: Dict[str, Tuple[float, float]]
    ) -> float:
        """检查对齐（返回评分 0-1）"""
        if len(elements) < 2:
            return 1.0
        
        # 检查水平对齐
        x_coords = [positions.get(e.element_id, (0, 0))[0] for e in elements]
        y_coords = [positions.get(e.element_id, (0, 0))[1] for e in elements]
        
        x_variance = self._variance(x_coords)
        y_variance = self._variance(y_coords)
        
        # 归一化
        max_variance = max(self._canvas_width, self._canvas_height)
        alignment_score = 1.0 - min((x_variance + y_variance) / (max_variance * 2), 1.0)
        
        return alignment_score
    
    def _variance(self, values: List[float]) -> float:
        """计算方差"""
        if not values:
            return 0.0
        mean = sum(values) / len(values)
        return sum((x - mean) ** 2 for x in values) / len(values)
    
    def optimize_spacing(self, elements: List[ElementInfo]) -> float:
        """
        优化间距
        
        Args:
            elements: 元素列表
            
        Returns:
            推荐间距
        """
        if len(elements) < 2:
            return self._preferred_spacing
        
        # 计算元素之间的平均距离
        distances = []
        for i, elem1 in enumerate(elements):
            for elem2 in elements[i+1:]:
                dist = math.sqrt(
                    (elem1.x - elem2.x) ** 2 + (elem1.y - elem2.y) ** 2
                )
                distances.append(dist)
        
        if distances:
            avg_distance = sum(distances) / len(distances)
            # 使用平均距离的 0.3-0.5 倍作为推荐间距
            recommended = avg_distance * 0.4
            return max(self._min_spacing, min(recommended, self._preferred_spacing * 3))
        
        return self._preferred_spacing

