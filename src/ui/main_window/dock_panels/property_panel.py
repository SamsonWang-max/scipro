"""属性面板"""
from typing import Optional, Dict, Any
from PyQt6.QtWidgets import (
    QTableWidget, QTableWidgetItem, QVBoxLayout,
    QLabel, QLineEdit, QSpinBox, QDoubleSpinBox,
    QComboBox, QCheckBox, QColorDialog, QPushButton
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor

from .base_panel import BasePanel

from src.utils.logger import get_logger

logger = get_logger(__name__)


class PropertyPanel(BasePanel):
    """属性面板"""
    
    # 信号
    property_changed = pyqtSignal(str, object)  # property name, value
    
    def __init__(self, parent=None):
        """初始化属性面板"""
        super().__init__("属性", parent)
        self._current_object: Optional[Any] = None
        self._properties: Dict[str, Any] = {}
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        # 调用基类方法创建布局
        super()._init_ui()
        layout = self.layout()
        
        # 标题
        title_label = QLabel("属性编辑", self)
        title_label.setStyleSheet("font-weight: bold; font-size: 12pt;")
        layout.addWidget(title_label)
        
        # 属性表格
        self._table = QTableWidget(self)
        self._table.setColumnCount(2)
        self._table.setHorizontalHeaderLabels(["属性", "值"])
        self._table.horizontalHeader().setStretchLastSection(True)
        self._table.verticalHeader().setVisible(False)
        self._table.setAlternatingRowColors(True)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        
        layout.addWidget(self._table)
    
    def set_object(self, obj: Any, properties: Dict[str, Any]) -> None:
        """
        设置编辑对象
        
        Args:
            obj: 对象
            properties: 属性字典 {属性名: (值, 类型, ...)}
        """
        self._current_object = obj
        self._properties = properties
        
        self._table.clearContents()
        self._table.setRowCount(len(properties))
        
        row = 0
        for prop_name, prop_info in properties.items():
            # 属性名
            name_item = QTableWidgetItem(prop_name)
            name_item.setFlags(name_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self._table.setItem(row, 0, name_item)
            
            # 属性值（根据类型创建不同控件）
            if isinstance(prop_info, tuple):
                value, prop_type, *extra = prop_info
            else:
                value = prop_info
                prop_type = type(value).__name__
            
            if prop_type == "int" or prop_type == int:
                spin = QSpinBox()
                spin.setRange(extra[0] if len(extra) > 0 else -999999, extra[1] if len(extra) > 1 else 999999)
                spin.setValue(value)
                spin.valueChanged.connect(lambda v, n=prop_name: self._on_property_changed(n, v))
                self._table.setCellWidget(row, 1, spin)
            elif prop_type == "float" or prop_type == float:
                spin = QDoubleSpinBox()
                spin.setRange(extra[0] if len(extra) > 0 else -999999.0, extra[1] if len(extra) > 1 else 999999.0)
                spin.setDecimals(extra[2] if len(extra) > 2 else 2)
                spin.setValue(value)
                spin.valueChanged.connect(lambda v, n=prop_name: self._on_property_changed(n, v))
                self._table.setCellWidget(row, 1, spin)
            elif prop_type == "bool" or prop_type == bool:
                checkbox = QCheckBox()
                checkbox.setChecked(value)
                checkbox.stateChanged.connect(lambda v, n=prop_name: self._on_property_changed(n, bool(v)))
                self._table.setCellWidget(row, 1, checkbox)
            elif prop_type == "color" or prop_type == QColor:
                btn = QPushButton()
                if isinstance(value, QColor):
                    color = value
                else:
                    color = QColor(*value) if isinstance(value, (list, tuple)) else QColor(value)
                btn.setStyleSheet(f"background-color: {color.name()};")
                btn.clicked.connect(lambda checked, n=prop_name, c=color: self._on_color_clicked(n, c))
                self._table.setCellWidget(row, 1, btn)
            elif prop_type == "choice" or isinstance(value, str) and len(extra) > 0:
                combo = QComboBox()
                combo.addItems(extra[0] if isinstance(extra[0], list) else [str(v) for v in extra[0]])
                if value in extra[0]:
                    combo.setCurrentText(str(value))
                combo.currentTextChanged.connect(lambda v, n=prop_name: self._on_property_changed(n, v))
                self._table.setCellWidget(row, 1, combo)
            else:
                # 字符串
                line_edit = QLineEdit(str(value))
                line_edit.editingFinished.connect(lambda n=prop_name, le=line_edit: self._on_property_changed(n, le.text()))
                self._table.setCellWidget(row, 1, line_edit)
            
            row += 1
        
        self._table.resizeColumnsToContents()
    
    def _on_property_changed(self, prop_name: str, value: Any) -> None:
        """属性改变"""
        self.property_changed.emit(prop_name, value)
        if self._current_object:
            setattr(self._current_object, prop_name, value)
    
    def _on_color_clicked(self, prop_name: str, current_color: QColor) -> None:
        """颜色按钮点击"""
        color = QColorDialog.getColor(current_color, self)
        if color.isValid():
            btn = self.sender()
            if btn:
                btn.setStyleSheet(f"background-color: {color.name()};")
            self._on_property_changed(prop_name, color)

