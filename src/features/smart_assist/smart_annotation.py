"""
智能标注
Smart Annotation

自动放置标签、箭头路径规划等
"""

from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass
import math

from src.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class LabelPosition:
    """标签位置"""
    x: float
    y: float
    angle: float = 0.0  # 标签角度
    anchor: str = "center"  # 锚点位置


@dataclass
class ArrowPath:
    """箭头路径"""
    start_x: float
    start_y: float
    end_x: float
    end_y: float
    waypoints: List[Tuple[float, float]] = None  # 路径点


class SmartAnnotator:
    """智能标注器"""
    
    def __init__(self):
        """初始化智能标注器"""
        self._min_label_distance = 20.0
        self._preferred_label_offset = 30.0
    
    def place_labels(
        self,
        elements: List[Dict[str, Any]],
        labels: List[str],
        canvas_width: float = 1920.0,
        canvas_height: float = 1080.0
    ) -> Dict[str, LabelPosition]:
        """
        自动放置标签避免重叠
        
        Args:
            elements: 元素列表（包含位置信息）
            labels: 标签文本列表
            canvas_width: 画布宽度
            canvas_height: 画布高度
            
        Returns:
            标签位置字典 {label_id: LabelPosition}
        """
        positions = {}
        
        if len(elements) != len(labels):
            logger.warning("元素数量与标签数量不匹配")
            return positions
        
        # 计算标签位置
        for i, (element, label) in enumerate(zip(elements, labels)):
            # 初始位置：元素右侧
            element_x = element.get("x", 0)
            element_y = element.get("y", 0)
            element_width = element.get("width", 0)
            element_height = element.get("height", 0)
            
            # 标签位置（元素中心右侧）
            label_x = element_x + element_width + self._preferred_label_offset
            label_y = element_y + element_height / 2
            
            # 检查是否与其他标签重叠
            for j, (other_element, other_label) in enumerate(zip(elements[:i], labels[:i])):
                other_pos = positions.get(f"label_{j}")
                if other_pos:
                    distance = math.sqrt(
                        (label_x - other_pos.x) ** 2 + (label_y - other_pos.y) ** 2
                    )
                    if distance < self._min_label_distance:
                        # 调整位置
                        label_y += self._min_label_distance
            
            # 检查边界
            if label_x + 100 > canvas_width:  # 假设标签宽度 100
                # 移到左侧
                label_x = element_x - 100 - self._preferred_label_offset
            
            if label_y < 0:
                label_y = 0
            if label_y > canvas_height:
                label_y = canvas_height - 20  # 假设标签高度 20
            
            positions[f"label_{i}"] = LabelPosition(
                x=label_x,
                y=label_y,
                anchor="left"
            )
        
        return positions
    
    def plan_arrow_path(
        self,
        start_x: float,
        start_y: float,
        end_x: float,
        end_y: float,
        obstacles: List[Dict[str, Any]] = None
    ) -> ArrowPath:
        """
        规划箭头路径避免障碍物
        
        Args:
            start_x, start_y: 起点
            end_x, end_y: 终点
            obstacles: 障碍物列表
            
        Returns:
            箭头路径
        """
        if obstacles is None:
            obstacles = []
        
        # 简单实现：直线路径，如果遇到障碍物则绕行
        waypoints = []
        
        # 检查直线路径是否与障碍物相交
        path_blocked = False
        for obstacle in obstacles:
            if self._line_intersects_obstacle(
                start_x, start_y, end_x, end_y, obstacle
            ):
                path_blocked = True
                break
        
        if path_blocked:
            # 添加中间路径点绕行
            mid_x = (start_x + end_x) / 2
            mid_y = (start_y + end_y) / 2
            
            # 尝试上方或下方绕行
            offset = 50.0
            waypoints.append((mid_x, mid_y - offset))
        else:
            # 直线路径
            pass
        
        return ArrowPath(
            start_x=start_x,
            start_y=start_y,
            end_x=end_x,
            end_y=end_y,
            waypoints=waypoints
        )
    
    def optimize_legend_position(
        self,
        elements: List[Dict[str, Any]],
        legend_size: Tuple[float, float],
        canvas_width: float = 1920.0,
        canvas_height: float = 1080.0
    ) -> Tuple[float, float]:
        """
        优化图例位置
        
        Args:
            elements: 元素列表
            legend_size: 图例尺寸 (width, height)
            canvas_width: 画布宽度
            canvas_height: 画布高度
            
        Returns:
            推荐位置 (x, y)
        """
        # 计算元素占用的区域
        if not elements:
            # 默认位置：右上角
            return (canvas_width - legend_size[0] - 20, 20)
        
        # 找到元素的边界
        min_x = min(e.get("x", 0) for e in elements)
        max_x = max(e.get("x", 0) + e.get("width", 0) for e in elements)
        min_y = min(e.get("y", 0) for e in elements)
        max_y = max(e.get("y", 0) + e.get("height", 0) for e in elements)
        
        # 推荐位置：元素区域右侧或下方
        legend_x = max_x + 20
        legend_y = min_y
        
        # 检查是否超出边界
        if legend_x + legend_size[0] > canvas_width:
            # 移到下方
            legend_x = min_x
            legend_y = max_y + 20
        
        if legend_y + legend_size[1] > canvas_height:
            # 移到上方
            legend_y = min_y - legend_size[1] - 20
        
        return (max(0, legend_x), max(0, legend_y))
    
    def suggest_title_position(
        self,
        elements: List[Dict[str, Any]],
        title_size: Tuple[float, float],
        canvas_width: float = 1920.0,
        canvas_height: float = 1080.0
    ) -> Tuple[float, float]:
        """
        建议标题位置
        
        Args:
            elements: 元素列表
            title_size: 标题尺寸 (width, height)
            canvas_width: 画布宽度
            canvas_height: 画布高度
            
        Returns:
            推荐位置 (x, y)
        """
        if not elements:
            # 默认位置：顶部居中
            return ((canvas_width - title_size[0]) / 2, 20)
        
        # 找到元素区域
        min_y = min(e.get("y", 0) for e in elements)
        
        # 标题放在元素上方
        title_x = (canvas_width - title_size[0]) / 2
        title_y = max(20, min_y - title_size[1] - 20)
        
        return (title_x, title_y)
    
    def _line_intersects_obstacle(
        self,
        x1: float, y1: float,
        x2: float, y2: float,
        obstacle: Dict[str, Any]
    ) -> bool:
        """检查线段是否与障碍物相交"""
        obs_x = obstacle.get("x", 0)
        obs_y = obstacle.get("y", 0)
        obs_w = obstacle.get("width", 0)
        obs_h = obstacle.get("height", 0)
        
        # 简化的相交检测（检查线段是否与矩形相交）
        # 实际可以使用更精确的算法
        
        # 检查线段端点是否在矩形内
        if (obs_x <= x1 <= obs_x + obs_w and obs_y <= y1 <= obs_y + obs_h):
            return True
        if (obs_x <= x2 <= obs_x + obs_w and obs_y <= y2 <= obs_y + obs_h):
            return True
        
        # 检查线段是否与矩形边相交（简化）
        return False

