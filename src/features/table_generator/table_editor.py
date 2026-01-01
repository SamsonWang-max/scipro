"""
表格编辑器
Table Editor

可视化表格编辑界面（简化实现，提供接口框架）
"""

from typing import Optional, List, Tuple
from PyQt6.QtWidgets import QWidget, QTableWidget, QVBoxLayout
from PyQt6.QtCore import Qt

from .table_model import Table

from src.utils.logger import get_logger

logger = get_logger(__name__)


class TableEditor(QWidget):
    """表格编辑器（基于 QTableWidget）"""
    
    def __init__(self, table: Optional[Table] = None, parent=None):
        """
        初始化表格编辑器
        
        Args:
            table: 表格对象
            parent: 父窗口
        """
        super().__init__(parent)
        
        self._table = table or Table()
        self._table_widget = QTableWidget(self)
        
        self._init_ui()
        self._load_table()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._table_widget)
        
        # 连接信号
        self._table_widget.cellChanged.connect(self._on_cell_changed)
    
    def _load_table(self) -> None:
        """加载表格到 QTableWidget"""
        # 清空
        self._table_widget.clear()
        
        # 设置行列数
        row_count = self._table.get_row_count()
        col_count = self._table.get_column_count()
        
        self._table_widget.setRowCount(row_count)
        self._table_widget.setColumnCount(col_count)
        
        # 填充数据
        for row_idx, row in enumerate(self._table.rows):
            for cell in row.cells:
                # 处理合并
                if cell.rowspan > 1 or cell.colspan > 1:
                    self._table_widget.setSpan(cell.row, cell.col, cell.rowspan, cell.colspan)
                
                # 设置内容
                item = self._table_widget.item(cell.row, cell.col)
                if not item:
                    from PyQt6.QtWidgets import QTableWidgetItem
                    item = QTableWidgetItem(str(cell.content))
                    self._table_widget.setItem(cell.row, cell.col, item)
                else:
                    item.setText(str(cell.content))
        
        # 设置列宽
        for col_idx, col in enumerate(self._table.columns):
            self._table_widget.setColumnWidth(col_idx, int(col.width))
    
    def _on_cell_changed(self, row: int, col: int) -> None:
        """单元格变更回调"""
        item = self._table_widget.item(row, col)
        if item:
            content = item.text()
            self._table.set_cell(row, col, content)
    
    def get_table(self) -> Table:
        """获取表格对象"""
        return self._table
    
    def set_table(self, table: Table) -> None:
        """设置表格对象"""
        self._table = table
        self._load_table()
    
    def add_row(self) -> None:
        """添加行"""
        row = self._table.add_row()
        self._table_widget.insertRow(row.row_index)
        self._load_table()
    
    def remove_row(self, row_index: int) -> None:
        """删除行"""
        if self._table.remove_row(row_index):
            self._table_widget.removeRow(row_index)
    
    def add_column(self) -> None:
        """添加列"""
        col = self._table.add_column()
        self._table_widget.insertColumn(col.col_index)
        self._load_table()
    
    def remove_column(self, col_index: int) -> None:
        """删除列"""
        if self._table.remove_column(col_index):
            self._table_widget.removeColumn(col_index)
    
    def merge_cells(self, start_row: int, start_col: int, rowspan: int, colspan: int) -> bool:
        """合并单元格"""
        if self._table.merge_cells(start_row, start_col, rowspan, colspan):
            self._table_widget.setSpan(start_row, start_col, rowspan, colspan)
            return True
        return False

