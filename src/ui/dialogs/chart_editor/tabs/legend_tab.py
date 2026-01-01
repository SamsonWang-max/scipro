"""
图例与标题标签页
Legend Tab

配置图例和标题
"""

from typing import Dict, Any
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QGroupBox, QCheckBox,
    QLineEdit, QComboBox, QLabel, QSpinBox, QPushButton
)
from PyQt6.QtCore import pyqtSignal

from src.ui.panels.property_panel.editors.font_editor import FontEditor
from src.ui.panels.property_panel.editors.color_editor import ColorEditor

from src.utils.logger import get_logger

logger = get_logger(__name__)


class LegendTab(QWidget):
    """图例与标题标签页"""
    
    # 信号
    config_changed = pyqtSignal(dict)  # config update
    
    def __init__(self, parent=None):
        """初始化图例标签页"""
        super().__init__(parent)
        
        self._config: Dict[str, Any] = {}
        
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 图表标题
        title_group = QGroupBox("图表标题", self)
        title_layout = QVBoxLayout()
        
        self._title_show = QCheckBox("显示标题", self)
        self._title_show.toggled.connect(self._on_config_changed)
        title_layout.addWidget(self._title_show)
        
        title_layout.addWidget(QLabel("标题文本:", self))
        self._title_text = QLineEdit(self)
        self._title_text.textChanged.connect(self._on_config_changed)
        title_layout.addWidget(self._title_text)
        
        title_layout.addWidget(QLabel("字体:", self))
        self._title_font = FontEditor()
        self._title_font.value_changed.connect(self._on_config_changed)
        title_layout.addWidget(self._title_font)
        
        title_layout.addWidget(QLabel("位置:", self))
        self._title_position = QComboBox(self)
        self._title_position.addItems(["顶部居中", "顶部左", "顶部右", "底部居中"])
        self._title_position.currentTextChanged.connect(self._on_config_changed)
        title_layout.addWidget(self._title_position)
        
        title_group.setLayout(title_layout)
        layout.addWidget(title_group)
        
        # 图例
        legend_group = QGroupBox("图例", self)
        legend_layout = QVBoxLayout()
        
        self._legend_show = QCheckBox("显示图例", self)
        self._legend_show.setChecked(True)
        self._legend_show.toggled.connect(self._on_config_changed)
        legend_layout.addWidget(self._legend_show)
        
        legend_layout.addWidget(QLabel("位置:", self))
        self._legend_position = QComboBox(self)
        self._legend_position.addItems([
            "右上 (upper right)", "左上 (upper left)",
            "右下 (lower right)", "左下 (lower left)",
            "右中 (right)", "左中 (left)",
            "上中 (upper center)", "下中 (lower center)",
            "中 (center)", "外 (outside)"
        ])
        self._legend_position.currentTextChanged.connect(self._on_config_changed)
        legend_layout.addWidget(self._legend_position)
        
        legend_layout.addWidget(QLabel("列数:", self))
        self._legend_ncol = QSpinBox(self)
        self._legend_ncol.setRange(1, 10)
        self._legend_ncol.setValue(1)
        self._legend_ncol.valueChanged.connect(self._on_config_changed)
        legend_layout.addWidget(self._legend_ncol)
        
        legend_layout.addWidget(QLabel("样式:", self))
        self._legend_style = QComboBox(self)
        self._legend_style.addItems(["标准", "无边框", "阴影"])
        self._legend_style.currentTextChanged.connect(self._on_config_changed)
        legend_layout.addWidget(self._legend_style)
        
        legend_group.setLayout(legend_layout)
        layout.addWidget(legend_group)
        
        # 注释
        annotation_group = QGroupBox("注释", self)
        annotation_layout = QVBoxLayout()
        
        self._annotation_text_btn = QPushButton("添加文本标注", self)
        self._annotation_text_btn.clicked.connect(self._on_add_text_annotation)
        annotation_layout.addWidget(self._annotation_text_btn)
        
        self._annotation_arrow_btn = QPushButton("添加箭头标注", self)
        self._annotation_arrow_btn.clicked.connect(self._on_add_arrow_annotation)
        annotation_layout.addWidget(self._annotation_arrow_btn)
        
        annotation_group.setLayout(annotation_layout)
        layout.addWidget(annotation_group)
        
        # 颜色条
        colorbar_group = QGroupBox("颜色条", self)
        colorbar_layout = QVBoxLayout()
        
        self._colorbar_show = QCheckBox("显示颜色条", self)
        self._colorbar_show.toggled.connect(self._on_config_changed)
        colorbar_layout.addWidget(self._colorbar_show)
        
        colorbar_layout.addWidget(QLabel("位置:", self))
        self._colorbar_position = QComboBox(self)
        self._colorbar_position.addItems(["右侧", "左侧", "上方", "下方"])
        self._colorbar_position.currentTextChanged.connect(self._on_config_changed)
        colorbar_layout.addWidget(self._colorbar_position)
        
        colorbar_layout.addWidget(QLabel("标签:", self))
        self._colorbar_label = QLineEdit(self)
        self._colorbar_label.textChanged.connect(self._on_config_changed)
        colorbar_layout.addWidget(self._colorbar_label)
        
        colorbar_group.setLayout(colorbar_layout)
        layout.addWidget(colorbar_group)
        
        layout.addStretch()
    
    def _on_config_changed(self) -> None:
        """配置改变"""
        config = self.get_config()
        self.config_changed.emit(config)
    
    def _on_add_text_annotation(self) -> None:
        """添加文本标注"""
        # TODO: 打开文本标注对话框
        pass
    
    def _on_add_arrow_annotation(self) -> None:
        """添加箭头标注"""
        # TODO: 打开箭头标注对话框
        pass
    
    def set_config(self, config: Dict[str, Any]) -> None:
        """设置配置"""
        self._config = config
        
        # 标题
        title_config = config.get("title", {})
        self._title_show.setChecked(title_config.get("show", False))
        self._title_text.setText(title_config.get("text", ""))
        
        # 图例
        legend_config = config.get("legend", {})
        self._legend_show.setChecked(legend_config.get("show", True))
        position = legend_config.get("position", "upper right")
        position_map = {
            "upper right": "右上 (upper right)",
            "upper left": "左上 (upper left)",
            "lower right": "右下 (lower right)",
            "lower left": "左下 (lower left)",
        }
        self._legend_position.setCurrentText(position_map.get(position, "右上 (upper right)"))
        self._legend_ncol.setValue(legend_config.get("ncol", 1))
    
    def get_config(self) -> Dict[str, Any]:
        """获取配置"""
        # 标题
        title_config = {
            "show": self._title_show.isChecked(),
            "text": self._title_text.text(),
            "font": self._title_font.get_value(),
            "position": self._title_position.currentText(),
        }
        
        # 图例
        position_text = self._legend_position.currentText()
        position_map = {
            "右上 (upper right)": "upper right",
            "左上 (upper left)": "upper left",
            "右下 (lower right)": "lower right",
            "左下 (lower left)": "lower left",
            "右中 (right)": "right",
            "左中 (left)": "left",
            "上中 (upper center)": "upper center",
            "下中 (lower center)": "lower center",
            "中 (center)": "center",
        }
        
        legend_config = {
            "show": self._legend_show.isChecked(),
            "position": position_map.get(position_text, "upper right"),
            "ncol": self._legend_ncol.value(),
            "style": self._legend_style.currentText(),
        }
        
        # 颜色条
        colorbar_config = {
            "show": self._colorbar_show.isChecked(),
            "position": self._colorbar_position.currentText(),
            "label": self._colorbar_label.text(),
        }
        
        return {
            "title": title_config,
            "legend": legend_config,
            "colorbar": colorbar_config,
        }

