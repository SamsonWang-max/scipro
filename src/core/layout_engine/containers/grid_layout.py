"""
网格布局容器
Grid Layout Container

支持行列合并的网格布局。
"""

from typing import Any, Dict, List, Optional, Tuple

from ..base import LayoutContainer, Size, Rect, Unit


class GridLayout(LayoutContainer):
    """
    网格布局容器
    
    支持行列合并的网格布局。
    """
    
    def __init__(
        self,
        rows: int,
        cols: int,
        element_id: Optional[str] = None,
        name: str = "GridLayout",
        row_spacing: float = 0.0,
        col_spacing: float = 0.0,
        unit: Unit = Unit.PIXEL,
    ):
        """
        初始化网格布局
        
        Args:
            rows: 行数
            cols: 列数
            element_id: 元素 ID
            name: 名称
            row_spacing: 行间距
            col_spacing: 列间距
            unit: 单位
        """
        super().__init__(element_id, name, visible=True)
        self._rows = rows
        self._cols = cols
        self._row_spacing = row_spacing
        self._col_spacing = col_spacing
        self._unit = unit
        
        # 网格配置：每个单元格的配置
        self._grid_config: Dict[Tuple[int, int], Dict[str, Any]] = {}
        # 行高比例
        self._row_weights: List[float] = [1.0] * rows
        # 列宽比例
        self._col_weights: List[float] = [1.0] * cols
    
    def set_cell(
        self,
        row: int,
        col: int,
        element: Optional["LayoutElement"] = None,
        rowspan: int = 1,
        colspan: int = 1,
    ) -> None:
        """
        设置单元格
        
        Args:
            row: 行索引
            col: 列索引
            element: 元素（None 表示空）
            rowspan: 行跨度
            colspan: 列跨度
        """
        if not (0 <= row < self._rows and 0 <= col < self._cols):
            raise ValueError(f"单元格索引超出范围: ({row}, {col})")
        
        # 移除旧元素
        old_config = self._grid_config.get((row, col))
        if old_config:
            old_element = old_config.get("element")
            if old_element:
                self.remove_child(old_element)
        
        # 设置新元素
        if element:
            self.add_child(element)
            self._grid_config[(row, col)] = {
                "element": element,
                "rowspan": rowspan,
                "colspan": colspan,
            }
        else:
            if (row, col) in self._grid_config:
                del self._grid_config[(row, col)]
    
    def set_row_weight(self, row: int, weight: float) -> None:
        """设置行权重"""
        if 0 <= row < self._rows:
            self._row_weights[row] = weight
    
    def set_col_weight(self, col: int, weight: float) -> None:
        """设置列权重"""
        if 0 <= col < self._cols:
            self._col_weights[col] = weight
    
    def get_preferred_size(self, available_size: Size) -> Size:
        """获取首选尺寸"""
        # 简化实现：返回可用尺寸
        return available_size
    
    def layout(self, rect: Rect) -> None:
        """
        执行布局
        
        Args:
            rect: 布局区域
        """
        if self._bounds is None:
            self._bounds = rect
        
        # 计算单元格尺寸
        content_rect = self._get_content_rect(rect)
        
        total_row_weight = sum(self._row_weights)
        total_col_weight = sum(self._col_weights)
        
        available_height = content_rect.height - (self._rows - 1) * self._row_spacing
        available_width = content_rect.width - (self._cols - 1) * self._col_spacing
        
        row_heights = [
            available_height * w / total_row_weight
            for w in self._row_weights
        ]
        col_widths = [
            available_width * w / total_col_weight
            for w in self._col_weights
        ]
        
        # 计算每个单元格的位置和尺寸
        y = content_rect.y
        for row in range(self._rows):
            x = content_rect.x
            for col in range(self._cols):
                config = self._grid_config.get((row, col))
                if config:
                    element = config["element"]
                    rowspan = config["rowspan"]
                    colspan = config["colspan"]
                    
                    # 计算单元格尺寸
                    cell_width = sum(col_widths[col:col+colspan]) + (colspan - 1) * self._col_spacing
                    cell_height = sum(row_heights[row:row+rowspan]) + (rowspan - 1) * self._row_spacing
                    
                    # 设置元素边界
                    cell_rect = Rect(x, y, cell_width, cell_height, rect.unit)
                    element.bounds = cell_rect
                
                x += col_widths[col] + self._col_spacing
            
            y += row_heights[row] + self._row_spacing
    
    def _get_content_rect(self, rect: Rect) -> Rect:
        """获取内容区域（减去 padding）"""
        return Rect(
            rect.x + self._padding.x,
            rect.y + self._padding.y,
            rect.width - self._padding.width * 2,
            rect.height - self._padding.height * 2,
            rect.unit
        )
    
    def render(self) -> Any:
        """渲染网格布局"""
        if self._bounds:
            self.layout(self._bounds)
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """序列化"""
        data = super().to_dict()
        data.update({
            "rows": self._rows,
            "cols": self._cols,
            "row_spacing": self._row_spacing,
            "col_spacing": self._col_spacing,
            "unit": self._unit.value,
            "row_weights": self._row_weights,
            "col_weights": self._col_weights,
            "grid_config": {
                f"{r}_{c}": {
                    "element_id": config["element"].id,
                    "rowspan": config["rowspan"],
                    "colspan": config["colspan"],
                }
                for (r, c), config in self._grid_config.items()
            },
        })
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GridLayout":
        """反序列化"""
        from ..base import Unit
        
        layout = cls(
            rows=data["rows"],
            cols=data["cols"],
            element_id=data.get("id"),
            name=data.get("name", "GridLayout"),
            row_spacing=data.get("row_spacing", 0.0),
            col_spacing=data.get("col_spacing", 0.0),
            unit=Unit(data.get("unit", "px")),
        )
        
        layout._row_weights = data.get("row_weights", [1.0] * data["rows"])
        layout._col_weights = data.get("col_weights", [1.0] * data["cols"])
        
        # 恢复网格配置（需要元素已创建）
        # 这里简化处理
        
        return layout

