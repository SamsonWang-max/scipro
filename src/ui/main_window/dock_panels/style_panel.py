"""样式面板"""
from typing import Optional, Dict
from PyQt6.QtWidgets import (
    QVBoxLayout, QPushButton, QColorDialog, QComboBox,
    QSpinBox, QLabel, QGroupBox, QGridLayout
)
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QColor

from .base_panel import BasePanel

from src.utils.logger import get_logger

logger = get_logger(__name__)


class StylePanel(BasePanel):
    """样式面板"""
    
    # 信号
    fill_color_changed = pyqtSignal(QColor)
    stroke_color_changed = pyqtSignal(QColor)
    stroke_width_changed = pyqtSignal(int)
    font_changed = pyqtSignal(str, int)  # font family, size
    
    def __init__(self, parent=None):
        """初始化样式面板"""
        # 先设置属性，因为 _init_ui() 会立即被调用
        self._fill_color = QColor(255, 255, 255)
        self._stroke_color = QColor(0, 0, 0)
        self._stroke_width = 1
        super().__init__("样式", parent)
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        # 调用基类方法创建布局
        super()._init_ui()
        layout = self.layout()
        
        # 颜色组
        color_group = QGroupBox("颜色", self)
        color_layout = QGridLayout()
        
        # 填充色
        color_layout.addWidget(QLabel("填充:", self), 0, 0)
        self._fill_color_btn = QPushButton(self)
        self._fill_color_btn.setStyleSheet(f"background-color: {self._fill_color.name()};")
        self._fill_color_btn.clicked.connect(self._on_fill_color_clicked)
        color_layout.addWidget(self._fill_color_btn, 0, 1)
        
        # 描边色
        color_layout.addWidget(QLabel("描边:", self), 1, 0)
        self._stroke_color_btn = QPushButton(self)
        self._stroke_color_btn.setStyleSheet(f"background-color: {self._stroke_color.name()};")
        self._stroke_color_btn.clicked.connect(self._on_stroke_color_clicked)
        color_layout.addWidget(self._stroke_color_btn, 1, 1)
        
        color_group.setLayout(color_layout)
        layout.addWidget(color_group)
        
        # 描边宽度
        stroke_group = QGroupBox("描边", self)
        stroke_layout = QVBoxLayout()
        
        stroke_layout.addWidget(QLabel("宽度:", self))
        self._stroke_width_spin = QSpinBox(self)
        self._stroke_width_spin.setRange(1, 20)
        self._stroke_width_spin.setValue(self._stroke_width)
        self._stroke_width_spin.valueChanged.connect(self._on_stroke_width_changed)
        stroke_layout.addWidget(self._stroke_width_spin)
        
        stroke_group.setLayout(stroke_layout)
        layout.addWidget(stroke_group)
        
        # 字体组
        font_group = QGroupBox("字体", self)
        font_layout = QVBoxLayout()
        
        font_layout.addWidget(QLabel("字体:", self))
        self._font_combo = QComboBox(self)
        self._font_combo.addItems(["Arial", "Times New Roman", "Courier New", "Helvetica", "宋体", "黑体"])
        self._font_combo.currentTextChanged.connect(self._on_font_changed)
        font_layout.addWidget(self._font_combo)
        
        font_layout.addWidget(QLabel("字号:", self))
        self._font_size_spin = QSpinBox(self)
        self._font_size_spin.setRange(6, 144)
        self._font_size_spin.setValue(12)
        self._font_size_spin.valueChanged.connect(self._on_font_changed)
        font_layout.addWidget(self._font_size_spin)
        
        font_group.setLayout(font_layout)
        layout.addWidget(font_group)
        
        layout.addStretch()
    
    def _on_fill_color_clicked(self) -> None:
        """填充色点击"""
        color = QColorDialog.getColor(self._fill_color, self)
        if color.isValid():
            self._fill_color = color
            self._fill_color_btn.setStyleSheet(f"background-color: {color.name()};")
            self.fill_color_changed.emit(color)
    
    def _on_stroke_color_clicked(self) -> None:
        """描边色点击"""
        color = QColorDialog.getColor(self._stroke_color, self)
        if color.isValid():
            self._stroke_color = color
            self._stroke_color_btn.setStyleSheet(f"background-color: {color.name()};")
            self.stroke_color_changed.emit(color)
    
    def _on_stroke_width_changed(self, value: int) -> None:
        """描边宽度改变"""
        self._stroke_width = value
        self.stroke_width_changed.emit(value)
    
    def _on_font_changed(self) -> None:
        """字体改变"""
        font_family = self._font_combo.currentText()
        font_size = self._font_size_spin.value()
        self.font_changed.emit(font_family, font_size)

