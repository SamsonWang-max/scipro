"""
高级配置标签页
Advanced Tab

高级配置选项
"""

from typing import Dict, Any
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QGroupBox, QSpinBox,
    QDoubleSpinBox, QLabel, QLineEdit, QComboBox,
    QCheckBox, QPushButton, QTextEdit
)
from PyQt6.QtCore import pyqtSignal

from src.ui.panels.property_panel.editors.color_editor import ColorEditor
from src.ui.panels.property_panel.editors.size_editor import SizeEditor

from src.utils.logger import get_logger

logger = get_logger(__name__)


class AdvancedTab(QWidget):
    """高级配置标签页"""
    
    # 信号
    config_changed = pyqtSignal(dict)  # config update
    
    def __init__(self, parent=None):
        """初始化高级标签页"""
        super().__init__(parent)
        
        self._config: Dict[str, Any] = {}
        
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 图表尺寸
        size_group = QGroupBox("图表尺寸", self)
        size_layout = QVBoxLayout()
        
        self._size_editor = SizeEditor(label="", min_value=100.0, max_value=10000.0)
        self._size_editor.value_changed.connect(self._on_config_changed)
        size_layout.addWidget(QLabel("尺寸 (宽 × 高):"))
        size_layout.addWidget(self._size_editor)
        
        size_group.setLayout(size_layout)
        layout.addWidget(size_group)
        
        # 边距配置
        margin_group = QGroupBox("边距", self)
        margin_layout = QVBoxLayout()
        
        margin_layout.addWidget(QLabel("上边距:"))
        self._margin_top = QDoubleSpinBox(self)
        self._margin_top.setRange(0, 1)
        self._margin_top.setValue(0.1)
        self._margin_top.setDecimals(2)
        self._margin_top.valueChanged.connect(self._on_config_changed)
        margin_layout.addWidget(self._margin_top)
        
        margin_layout.addWidget(QLabel("右边距:"))
        self._margin_right = QDoubleSpinBox(self)
        self._margin_right.setRange(0, 1)
        self._margin_right.setValue(0.1)
        self._margin_right.setDecimals(2)
        self._margin_right.valueChanged.connect(self._on_config_changed)
        margin_layout.addWidget(self._margin_right)
        
        margin_layout.addWidget(QLabel("下边距:"))
        self._margin_bottom = QDoubleSpinBox(self)
        self._margin_bottom.setRange(0, 1)
        self._margin_bottom.setValue(0.1)
        self._margin_bottom.setDecimals(2)
        self._margin_bottom.valueChanged.connect(self._on_config_changed)
        margin_layout.addWidget(self._margin_bottom)
        
        margin_layout.addWidget(QLabel("左边距:"))
        self._margin_left = QDoubleSpinBox(self)
        self._margin_left.setRange(0, 1)
        self._margin_left.setValue(0.1)
        self._margin_left.setDecimals(2)
        self._margin_left.valueChanged.connect(self._on_config_changed)
        margin_layout.addWidget(self._margin_left)
        
        margin_group.setLayout(margin_layout)
        layout.addWidget(margin_group)
        
        # 背景配置
        background_group = QGroupBox("背景", self)
        background_layout = QVBoxLayout()
        
        self._background_color = ColorEditor(allow_alpha=True)
        self._background_color.value_changed.connect(self._on_config_changed)
        background_layout.addWidget(QLabel("背景颜色:"))
        background_layout.addWidget(self._background_color)
        
        self._transparent_check = QCheckBox("透明背景", self)
        self._transparent_check.toggled.connect(self._on_config_changed)
        background_layout.addWidget(self._transparent_check)
        
        background_group.setLayout(background_layout)
        layout.addWidget(background_group)
        
        # 字体全局配置
        font_group = QGroupBox("全局字体", self)
        font_layout = QVBoxLayout()
        
        font_layout.addWidget(QLabel("默认字体族:"))
        self._font_family = QComboBox(self)
        self._font_family.addItems(["Arial", "Times New Roman", "Courier New", "Helvetica", "宋体", "黑体"])
        self._font_family.currentTextChanged.connect(self._on_config_changed)
        font_layout.addWidget(self._font_family)
        
        font_layout.addWidget(QLabel("默认字号:"))
        self._font_size = QSpinBox(self)
        self._font_size.setRange(6, 24)
        self._font_size.setValue(10)
        self._font_size.valueChanged.connect(self._on_config_changed)
        font_layout.addWidget(self._font_size)
        
        font_group.setLayout(font_layout)
        layout.addWidget(font_group)
        
        # 导出配置
        export_group = QGroupBox("导出配置", self)
        export_layout = QVBoxLayout()
        
        export_layout.addWidget(QLabel("DPI:"))
        self._export_dpi = QSpinBox(self)
        self._export_dpi.setRange(72, 600)
        self._export_dpi.setValue(300)
        self._export_dpi.valueChanged.connect(self._on_config_changed)
        export_layout.addWidget(self._export_dpi)
        
        export_layout.addWidget(QLabel("格式:"))
        self._export_format = QComboBox(self)
        self._export_format.addItems(["PNG", "PDF", "SVG", "TIFF", "EPS"])
        self._export_format.currentTextChanged.connect(self._on_config_changed)
        export_layout.addWidget(self._export_format)
        
        export_group.setLayout(export_layout)
        layout.addWidget(export_group)
        
        # 自定义 rcParams
        rcparams_group = QGroupBox("自定义 Matplotlib 参数", self)
        rcparams_layout = QVBoxLayout()
        
        self._rcparams_edit = QTextEdit(self)
        self._rcparams_edit.setPlaceholderText("例如:\nfont.size: 12\naxes.linewidth: 1.5")
        self._rcparams_edit.setMaximumHeight(100)
        self._rcparams_edit.textChanged.connect(self._on_config_changed)
        rcparams_layout.addWidget(self._rcparams_edit)
        
        rcparams_group.setLayout(rcparams_layout)
        layout.addWidget(rcparams_group)
        
        layout.addStretch()
    
    def _on_config_changed(self) -> None:
        """配置改变"""
        config = self.get_config()
        self.config_changed.emit(config)
    
    def set_config(self, config: Dict[str, Any]) -> None:
        """设置配置"""
        self._config = config
        
        # 尺寸
        size = config.get("size", (800, 600))
        if isinstance(size, (list, tuple)) and len(size) == 2:
            from PyQt6.QtCore import QSizeF
            self._size_editor.set_value(QSizeF(size[0], size[1]))
        
        # 边距
        margins = config.get("margins", {})
        self._margin_top.setValue(margins.get("top", 0.1))
        self._margin_right.setValue(margins.get("right", 0.1))
        self._margin_bottom.setValue(margins.get("bottom", 0.1))
        self._margin_left.setValue(margins.get("left", 0.1))
        
        # 背景
        background = config.get("background", {})
        if "color" in background:
            from PyQt6.QtGui import QColor
            color = QColor(background["color"])
            self._background_color.set_value(color)
        self._transparent_check.setChecked(background.get("transparent", False))
        
        # 字体
        font = config.get("font", {})
        self._font_family.setCurrentText(font.get("family", "Arial"))
        self._font_size.setValue(font.get("size", 10))
        
        # 导出
        export = config.get("export", {})
        self._export_dpi.setValue(export.get("dpi", 300))
        self._export_format.setCurrentText(export.get("format", "PNG"))
        
        # rcParams
        rcparams = config.get("rcparams", "")
        self._rcparams_edit.setPlainText(rcparams)
    
    def get_config(self) -> Dict[str, Any]:
        """获取配置"""
        size = self._size_editor.get_value()
        
        return {
            "size": (size.width(), size.height()),
            "margins": {
                "top": self._margin_top.value(),
                "right": self._margin_right.value(),
                "bottom": self._margin_bottom.value(),
                "left": self._margin_left.value(),
            },
            "background": {
                "color": self._background_color.get_value().name(),
                "transparent": self._transparent_check.isChecked(),
            },
            "font": {
                "family": self._font_family.currentText(),
                "size": self._font_size.value(),
            },
            "export": {
                "dpi": self._export_dpi.value(),
                "format": self._export_format.currentText(),
            },
            "rcparams": self._rcparams_edit.toPlainText(),
        }

