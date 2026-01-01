"""
高级选项面板
Advanced Panel

高级导出选项
"""

from typing import Dict, Any
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QGroupBox, QCheckBox,
    QSpinBox, QDoubleSpinBox, QLabel, QLineEdit,
    QColorDialog, QPushButton, QComboBox
)
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QColor

from src.utils.logger import get_logger

logger = get_logger(__name__)


class AdvancedPanel(QWidget):
    """高级选项面板"""
    
    # 信号
    config_changed = pyqtSignal(dict)  # config update
    
    def __init__(self, parent=None):
        """初始化高级面板"""
        super().__init__(parent)
        
        self._config: Dict[str, Any] = {}
        
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 裁剪和边距
        crop_group = QGroupBox("裁剪与边距", self)
        crop_layout = QVBoxLayout()
        
        self._crop_whitespace = QCheckBox("裁剪白边", self)
        self._crop_whitespace.toggled.connect(self._on_config_changed)
        crop_layout.addWidget(self._crop_whitespace)
        
        self._add_margin = QCheckBox("添加边距", self)
        self._add_margin.toggled.connect(self._on_config_changed)
        crop_layout.addWidget(self._add_margin)
        
        crop_layout.addWidget(QLabel("边距大小:", self))
        self._margin_size = QDoubleSpinBox(self)
        self._margin_size.setRange(0, 100)
        self._margin_size.setValue(10)
        self._margin_size.setDecimals(1)
        self._margin_size.setEnabled(False)
        self._add_margin.toggled.connect(self._margin_size.setEnabled)
        self._margin_size.valueChanged.connect(self._on_config_changed)
        crop_layout.addWidget(self._margin_size)
        
        crop_group.setLayout(crop_layout)
        layout.addWidget(crop_group)
        
        # 边框
        border_group = QGroupBox("边框", self)
        border_layout = QVBoxLayout()
        
        self._add_border = QCheckBox("添加边框", self)
        self._add_border.toggled.connect(self._on_config_changed)
        border_layout.addWidget(self._add_border)
        
        border_layout.addWidget(QLabel("边框宽度:", self))
        self._border_width = QSpinBox(self)
        self._border_width.setRange(1, 50)
        self._border_width.setValue(1)
        self._border_width.setEnabled(False)
        self._add_border.toggled.connect(self._border_width.setEnabled)
        self._border_width.valueChanged.connect(self._on_config_changed)
        border_layout.addWidget(self._border_width)
        
        border_layout.addWidget(QLabel("边框颜色:", self))
        border_color_layout = QHBoxLayout()
        
        self._border_color_btn = QPushButton(self)
        self._border_color_btn.setFixedSize(40, 24)
        self._border_color_btn.setStyleSheet("background-color: #000000;")
        self._border_color_btn.clicked.connect(self._on_border_color_clicked)
        border_color_layout.addWidget(self._border_color_btn)
        border_color_layout.addStretch()
        
        border_layout.addLayout(border_color_layout)
        
        border_group.setLayout(border_layout)
        layout.addWidget(border_group)
        
        # 水印
        watermark_group = QGroupBox("水印", self)
        watermark_layout = QVBoxLayout()
        
        self._add_watermark = QCheckBox("添加水印", self)
        self._add_watermark.toggled.connect(self._on_config_changed)
        watermark_layout.addWidget(self._add_watermark)
        
        watermark_layout.addWidget(QLabel("水印文本:", self))
        self._watermark_text = QLineEdit(self)
        self._watermark_text.setPlaceholderText("例如: 草稿")
        self._watermark_text.setEnabled(False)
        self._add_watermark.toggled.connect(self._watermark_text.setEnabled)
        self._watermark_text.textChanged.connect(self._on_config_changed)
        watermark_layout.addWidget(self._watermark_text)
        
        watermark_group.setLayout(watermark_layout)
        layout.addWidget(watermark_group)
        
        # 元数据
        metadata_group = QGroupBox("元数据", self)
        metadata_layout = QVBoxLayout()
        
        self._embed_metadata = QCheckBox("嵌入元数据", self)
        self._embed_metadata.setChecked(True)
        self._embed_metadata.toggled.connect(self._on_config_changed)
        metadata_layout.addWidget(self._embed_metadata)
        
        metadata_layout.addWidget(QLabel("标题:", self))
        self._metadata_title = QLineEdit(self)
        self._metadata_title.textChanged.connect(self._on_config_changed)
        metadata_layout.addWidget(self._metadata_title)
        
        metadata_layout.addWidget(QLabel("作者:", self))
        self._metadata_author = QLineEdit(self)
        self._metadata_author.textChanged.connect(self._on_config_changed)
        metadata_layout.addWidget(self._metadata_author)
        
        metadata_layout.addWidget(QLabel("关键词:", self))
        self._metadata_keywords = QLineEdit(self)
        self._metadata_keywords.textChanged.connect(self._on_config_changed)
        metadata_layout.addWidget(self._metadata_keywords)
        
        metadata_group.setLayout(metadata_layout)
        layout.addWidget(metadata_group)
        
        # 多页 PDF
        multipage_group = QGroupBox("多页 PDF", self)
        multipage_layout = QVBoxLayout()
        
        self._multipage_pdf = QCheckBox("导出为多页 PDF", self)
        self._multipage_pdf.toggled.connect(self._on_config_changed)
        multipage_layout.addWidget(self._multipage_pdf)
        
        multipage_layout.addWidget(QLabel("页面布局:", self))
        self._page_layout = QComboBox(self)
        self._page_layout.addItems(["单页", "2×2", "3×3", "自定义"])
        self._page_layout.setEnabled(False)
        self._multipage_pdf.toggled.connect(self._page_layout.setEnabled)
        self._page_layout.currentTextChanged.connect(self._on_config_changed)
        multipage_layout.addWidget(self._page_layout)
        
        multipage_group.setLayout(multipage_layout)
        layout.addWidget(multipage_group)
        
        layout.addStretch()
    
    def _on_border_color_clicked(self) -> None:
        """边框颜色点击"""
        current_color = QColor(0, 0, 0)
        color = QColorDialog.getColor(current_color, self)
        if color.isValid():
            self._border_color_btn.setStyleSheet(f"background-color: {color.name()};")
            self._config["border_color"] = color.name()
            self._on_config_changed()
    
    def _on_config_changed(self) -> None:
        """配置改变"""
        self._config.update({
            "crop_whitespace": self._crop_whitespace.isChecked(),
            "add_margin": self._add_margin.isChecked(),
            "margin_size": self._margin_size.value(),
            "add_border": self._add_border.isChecked(),
            "border_width": self._border_width.value(),
            "border_color": self._config.get("border_color", "#000000"),
            "add_watermark": self._add_watermark.isChecked(),
            "watermark_text": self._watermark_text.text(),
            "embed_metadata": self._embed_metadata.isChecked(),
            "metadata": {
                "title": self._metadata_title.text(),
                "author": self._metadata_author.text(),
                "keywords": self._metadata_keywords.text(),
            },
            "multipage_pdf": self._multipage_pdf.isChecked(),
            "page_layout": self._page_layout.currentText(),
        })
        self.config_changed.emit(self._config)
    
    def set_config(self, config: Dict[str, Any]) -> None:
        """设置配置"""
        self._config = config
        
        self._crop_whitespace.setChecked(config.get("crop_whitespace", False))
        self._add_margin.setChecked(config.get("add_margin", False))
        self._margin_size.setValue(config.get("margin_size", 10))
        
        self._add_border.setChecked(config.get("add_border", False))
        self._border_width.setValue(config.get("border_width", 1))
        border_color = config.get("border_color", "#000000")
        self._border_color_btn.setStyleSheet(f"background-color: {border_color};")
        
        self._add_watermark.setChecked(config.get("add_watermark", False))
        self._watermark_text.setText(config.get("watermark_text", ""))
        
        self._embed_metadata.setChecked(config.get("embed_metadata", True))
        metadata = config.get("metadata", {})
        self._metadata_title.setText(metadata.get("title", ""))
        self._metadata_author.setText(metadata.get("author", ""))
        self._metadata_keywords.setText(metadata.get("keywords", ""))
        
        self._multipage_pdf.setChecked(config.get("multipage_pdf", False))
        self._page_layout.setCurrentText(config.get("page_layout", "单页"))
    
    def get_config(self) -> Dict[str, Any]:
        """获取配置"""
        return {
            "crop_whitespace": self._crop_whitespace.isChecked(),
            "add_margin": self._add_margin.isChecked(),
            "margin_size": self._margin_size.value(),
            "add_border": self._add_border.isChecked(),
            "border_width": self._border_width.value(),
            "border_color": self._config.get("border_color", "#000000"),
            "add_watermark": self._add_watermark.isChecked(),
            "watermark_text": self._watermark_text.text(),
            "embed_metadata": self._embed_metadata.isChecked(),
            "metadata": {
                "title": self._metadata_title.text(),
                "author": self._metadata_author.text(),
                "keywords": self._metadata_keywords.text(),
            },
            "multipage_pdf": self._multipage_pdf.isChecked(),
            "page_layout": self._page_layout.currentText(),
        }

