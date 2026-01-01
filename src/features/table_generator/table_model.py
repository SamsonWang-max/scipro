"""
表格模型
Table Model

定义表格数据结构
"""

from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

from src.utils.logger import get_logger

logger = get_logger(__name__)


class Alignment(Enum):
    """对齐方式"""
    LEFT = "left"
    CENTER = "center"
    RIGHT = "right"
    JUSTIFY = "justify"


@dataclass
class CellStyle:
    """单元格样式"""
    font_family: str = "Arial"
    font_size: int = 10
    font_color: str = "#000000"
    font_bold: bool = False
    font_italic: bool = False
    
    background_color: str = "#FFFFFF"
    
    border_top: bool = True
    border_bottom: bool = True
    border_left: bool = True
    border_right: bool = True
    border_color: str = "#000000"
    border_width: float = 1.0
    
    alignment_horizontal: Alignment = Alignment.CENTER
    alignment_vertical: Alignment = Alignment.CENTER
    
    padding_top: float = 4.0
    padding_bottom: float = 4.0
    padding_left: float = 4.0
    padding_right: float = 4.0


@dataclass
class Cell:
    """单元格"""
    row: int = 0
    col: int = 0
    content: Any = ""
    
    # 合并信息
    rowspan: int = 1
    colspan: int = 1
    
    # 样式
    style: Optional[CellStyle] = None
    
    # 数据绑定
    binding_id: Optional[str] = None
    
    # 元数据
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def get_display_text(self) -> str:
        """获取显示文本"""
        if self.content is None:
            return ""
        return str(self.content)
    
    def is_spanned(self) -> bool:
        """是否为合并单元格"""
        return self.rowspan > 1 or self.colspan > 1


@dataclass
class Row:
    """行"""
    row_index: int
    height: float = 20.0
    cells: List[Cell] = field(default_factory=list)
    
    def get_cell(self, col: int) -> Optional[Cell]:
        """获取单元格"""
        for cell in self.cells:
            if cell.col == col:
                return cell
        return None


@dataclass
class Column:
    """列"""
    col_index: int
    width: float = 80.0
    alignment: Alignment = Alignment.CENTER
    
    def get_cells(self, table: 'Table') -> List[Cell]:
        """获取该列的所有单元格"""
        cells = []
        for row in table.rows:
            for cell in row.cells:
                if cell.col == self.col_index:
                    cells.append(cell)
        return cells


class Table:
    """表格"""
    
    def __init__(self, name: str = "Table"):
        """
        初始化表格
        
        Args:
            name: 表格名称
        """
        self.name = name
        self.rows: List[Row] = []
        self.columns: List[Column] = []
        self._default_style = CellStyle()
        
        # 表头行数（多级表头）
        self._header_row_count = 1
        
        # 数据绑定
        self._bindings: Dict[str, Any] = {}
    
    def add_row(self, row_index: Optional[int] = None) -> Row:
        """
        添加行
        
        Args:
            row_index: 行索引（None 表示追加）
            
        Returns:
            新创建的行
        """
        if row_index is None:
            row_index = len(self.rows)
        
        row = Row(row_index=row_index)
        self.rows.insert(row_index, row)
        
        # 更新后续行的索引
        for i in range(row_index + 1, len(self.rows)):
            self.rows[i].row_index = i
        
        return row
    
    def remove_row(self, row_index: int) -> bool:
        """删除行"""
        if 0 <= row_index < len(self.rows):
            self.rows.pop(row_index)
            
            # 更新后续行的索引
            for i in range(row_index, len(self.rows)):
                self.rows[i].row_index = i
            
            return True
        return False
    
    def add_column(self, col_index: Optional[int] = None) -> Column:
        """
        添加列
        
        Args:
            col_index: 列索引（None 表示追加）
            
        Returns:
            新创建的列
        """
        if col_index is None:
            col_index = len(self.columns)
        
        column = Column(col_index=col_index)
        self.columns.insert(col_index, column)
        
        # 更新后续列的索引
        for i in range(col_index + 1, len(self.columns)):
            self.columns[i].col_index = i
        
        # 更新所有行的单元格列索引
        for row in self.rows:
            for cell in row.cells:
                if cell.col >= col_index:
                    cell.col += 1
        
        return column
    
    def remove_column(self, col_index: int) -> bool:
        """删除列"""
        if 0 <= col_index < len(self.columns):
            self.columns.pop(col_index)
            
            # 更新后续列的索引
            for i in range(col_index, len(self.columns)):
                self.columns[i].col_index = i
            
            # 从所有行中删除该列的单元格
            for row in self.rows:
                row.cells = [c for c in row.cells if c.col != col_index]
                # 更新后续列的索引
                for cell in row.cells:
                    if cell.col > col_index:
                        cell.col -= 1
            
            return True
        return False
    
    def get_cell(self, row: int, col: int) -> Optional[Cell]:
        """获取单元格"""
        if 0 <= row < len(self.rows):
            return self.rows[row].get_cell(col)
        return None
    
    def set_cell(self, row: int, col: int, content: Any, style: Optional[CellStyle] = None) -> Cell:
        """
        设置单元格
        
        Args:
            row: 行索引
            col: 列索引
            content: 内容
            style: 样式
            
        Returns:
            单元格对象
        """
        # 确保行和列存在
        while len(self.rows) <= row:
            self.add_row()
        
        while len(self.columns) <= col:
            self.add_column()
        
        # 查找或创建单元格
        cell = self.get_cell(row, col)
        if cell:
            cell.content = content
            if style:
                cell.style = style
        else:
            cell = Cell(
                row=row,
                col=col,
                content=content,
                style=style or self._default_style
            )
            self.rows[row].cells.append(cell)
        
        return cell
    
    def merge_cells(self, start_row: int, start_col: int, rowspan: int, colspan: int) -> bool:
        """
        合并单元格
        
        Args:
            start_row: 起始行
            start_col: 起始列
            rowspan: 行跨度
            colspan: 列跨度
            
        Returns:
            是否成功
        """
        if rowspan < 1 or colspan < 1:
            return False
        
        # 检查边界
        if start_row + rowspan > len(self.rows) or start_col + colspan > len(self.columns):
            return False
        
        # 获取主单元格
        main_cell = self.get_cell(start_row, start_col)
        if not main_cell:
            main_cell = self.set_cell(start_row, start_col, "")
        
        # 设置合并
        main_cell.rowspan = rowspan
        main_cell.colspan = colspan
        
        # 删除被合并的单元格
        for r in range(start_row, start_row + rowspan):
            for c in range(start_col, start_col + colspan):
                if r == start_row and c == start_col:
                    continue
                cell = self.get_cell(r, c)
                if cell:
                    self.rows[r].cells.remove(cell)
        
        return True
    
    def get_row_count(self) -> int:
        """获取行数"""
        return len(self.rows)
    
    def get_column_count(self) -> int:
        """获取列数"""
        return len(self.columns) if self.columns else 0
    
    def get_header_row_count(self) -> int:
        """获取表头行数"""
        return self._header_row_count
    
    def set_header_row_count(self, count: int) -> None:
        """设置表头行数"""
        self._header_row_count = max(1, count)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "name": self.name,
            "header_row_count": self._header_row_count,
            "rows": [
                {
                    "row_index": row.row_index,
                    "height": row.height,
                    "cells": [
                        {
                            "row": cell.row,
                            "col": cell.col,
                            "content": str(cell.content),
                            "rowspan": cell.rowspan,
                            "colspan": cell.colspan,
                            "binding_id": cell.binding_id,
                            "metadata": cell.metadata,
                        }
                        for cell in row.cells
                    ]
                }
                for row in self.rows
            ],
            "columns": [
                {
                    "col_index": col.col_index,
                    "width": col.width,
                    "alignment": col.alignment.value,
                }
                for col in self.columns
            ],
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Table':
        """从字典创建"""
        table = cls(data.get("name", "Table"))
        table._header_row_count = data.get("header_row_count", 1)
        
        # 重建列
        for col_data in data.get("columns", []):
            col = Column(
                col_index=col_data["col_index"],
                width=col_data.get("width", 80.0),
                alignment=Alignment(col_data.get("alignment", "center"))
            )
            table.columns.append(col)
        
        # 重建行和单元格
        for row_data in data.get("rows", []):
            row = Row(
                row_index=row_data["row_index"],
                height=row_data.get("height", 20.0)
            )
            
            for cell_data in row_data.get("cells", []):
                cell = Cell(
                    row=cell_data["row"],
                    col=cell_data["col"],
                    content=cell_data.get("content", ""),
                    rowspan=cell_data.get("rowspan", 1),
                    colspan=cell_data.get("colspan", 1),
                    binding_id=cell_data.get("binding_id"),
                    metadata=cell_data.get("metadata", {})
                )
                row.cells.append(cell)
            
            table.rows.append(row)
        
        return table

