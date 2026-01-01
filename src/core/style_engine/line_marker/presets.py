"""预设线条和标记组合"""
from typing import List, Tuple
from .line_style import LineStyle, LineType
from .marker_style import MarkerStyle, MarkerType
from ..color import Color, PresetPalettes


class PresetLineMarkers:
    """预设线条和标记组合（适合打印区分）"""
    
    @staticmethod
    def get_print_safe_combinations() -> List[Tuple[LineStyle, MarkerStyle]]:
        """获取打印安全的组合（线型+标记）"""
        palette = PresetPalettes.tab10()
        
        combinations = []
        
        # 组合1: 实线 + 圆形
        combinations.append((
            LineStyle(LineType.SOLID, width=1.5, color=palette.get_color(0)),
            MarkerStyle(MarkerType.CIRCLE, size=6, face_color=palette.get_color(0), fill=False, edge_width=1.5)
        ))
        
        # 组合2: 虚线 + 方形
        combinations.append((
            LineStyle(LineType.DASHED, width=1.5, color=palette.get_color(1)),
            MarkerStyle(MarkerType.SQUARE, size=6, face_color=palette.get_color(1), fill=False, edge_width=1.5)
        ))
        
        # 组合3: 点线 + 上三角
        combinations.append((
            LineStyle(LineType.DOTTED, width=1.5, color=palette.get_color(2)),
            MarkerStyle(MarkerType.TRIANGLE_UP, size=6, face_color=palette.get_color(2), fill=False, edge_width=1.5)
        ))
        
        # 组合4: 点划线 + 下三角
        combinations.append((
            LineStyle(LineType.DASHDOT, width=1.5, color=palette.get_color(3)),
            MarkerStyle(MarkerType.TRIANGLE_DOWN, size=6, face_color=palette.get_color(3), fill=False, edge_width=1.5)
        ))
        
        # 组合5: 实线 + 钻石
        combinations.append((
            LineStyle(LineType.SOLID, width=1.5, color=palette.get_color(4)),
            MarkerStyle(MarkerType.DIAMOND, size=6, face_color=palette.get_color(4), fill=False, edge_width=1.5)
        ))
        
        # 组合6: 虚线 + 星形
        combinations.append((
            LineStyle(LineType.DASHED, width=1.5, color=palette.get_color(5)),
            MarkerStyle(MarkerType.STAR, size=6, face_color=palette.get_color(5), fill=False, edge_width=1.5)
        ))
        
        return combinations
    
    @staticmethod
    def get_colorblind_safe_combinations() -> List[Tuple[LineStyle, MarkerStyle]]:
        """获取色盲友好的组合"""
        # 使用色盲友好调色板
        palette = PresetPalettes.cividis()
        
        combinations = []
        
        # 使用不同的线型和标记区分，不依赖颜色
        line_types = [LineType.SOLID, LineType.DASHED, LineType.DOTTED, LineType.DASHDOT]
        marker_types = [MarkerType.CIRCLE, MarkerType.SQUARE, MarkerType.TRIANGLE_UP, MarkerType.DIAMOND]
        
        for i in range(4):
            color = palette.get_color(i)
            combinations.append((
                LineStyle(line_types[i], width=2.0, color=color),
                MarkerStyle(marker_types[i], size=7, face_color=color, fill=False, edge_width=2.0)
            ))
        
        return combinations
    
    @staticmethod
    def get_minimal_combinations() -> List[Tuple[LineStyle, MarkerStyle]]:
        """获取极简组合（仅线条，无标记）"""
        palette = PresetPalettes.tab10()
        
        combinations = []
        line_types = [LineType.SOLID, LineType.DASHED, LineType.DOTTED, LineType.DASHDOT]
        
        for i, line_type in enumerate(line_types):
            combinations.append((
                LineStyle(line_type, width=1.5, color=palette.get_color(i)),
                MarkerStyle(MarkerType.NONE, size=0)
            ))
        
        return combinations

