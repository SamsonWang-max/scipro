"""
格式选择面板
Format Panel

选择导出格式
"""

from typing import Dict, Any
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QGroupBox, QRadioButton,
    QButtonGroup, QLabel
)
from PyQt6.QtCore import pyqtSignal

from src.utils.logger import get_logger

logger = get_logger(__name__)


class FormatPanel(QWidget):
    """格式选择面板"""
    
    # 信号
    config_changed = pyqtSignal(dict)  # config update
    
    def __init__(self, parent=None):
        """初始化格式面板"""
        super().__init__(parent)
        
        self._config: Dict[str, Any] = {}
        self._format_group = QButtonGroup(self)
        
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 矢量格式
        vector_group = QGroupBox("矢量格式", self)
        vector_layout = QVBoxLayout()
        
        pdf_radio = QRadioButton("PDF（推荐，字体嵌入）", self)
        pdf_radio.setChecked(True)
        self._format_group.addButton(pdf_radio, 0)
        pdf_radio.toggled.connect(lambda checked: checked and self._on_format_selected("pdf"))
        vector_layout.addWidget(pdf_radio)
        
        svg_radio = QRadioButton("SVG（可编辑）", self)
        self._format_group.addButton(svg_radio, 1)
        svg_radio.toggled.connect(lambda checked: checked and self._on_format_selected("svg"))
        vector_layout.addWidget(svg_radio)
        
        eps_radio = QRadioButton("EPS（传统印刷）", self)
        self._format_group.addButton(eps_radio, 2)
        eps_radio.toggled.connect(lambda checked: checked and self._on_format_selected("eps"))
        vector_layout.addWidget(eps_radio)
        
        emf_radio = QRadioButton("EMF（Office 兼容）", self)
        self._format_group.addButton(emf_radio, 3)
        emf_radio.toggled.connect(lambda checked: checked and self._on_format_selected("emf"))
        vector_layout.addWidget(emf_radio)
        
        vector_group.setLayout(vector_layout)
        layout.addWidget(vector_group)
        
        # 位图格式
        raster_group = QGroupBox("位图格式", self)
        raster_layout = QVBoxLayout()
        
        png_radio = QRadioButton("PNG（透明背景）", self)
        self._format_group.addButton(png_radio, 10)
        png_radio.toggled.connect(lambda checked: checked and self._on_format_selected("png"))
        raster_layout.addWidget(png_radio)
        
        tiff_radio = QRadioButton("TIFF（无损、CMYK 支持）", self)
        self._format_group.addButton(tiff_radio, 11)
        tiff_radio.toggled.connect(lambda checked: checked and self._on_format_selected("tiff"))
        raster_layout.addWidget(tiff_radio)
        
        jpeg_radio = QRadioButton("JPEG（压缩）", self)
        self._format_group.addButton(jpeg_radio, 12)
        jpeg_radio.toggled.connect(lambda checked: checked and self._on_format_selected("jpeg"))
        raster_layout.addWidget(jpeg_radio)
        
        webp_radio = QRadioButton("WebP（网页展示）", self)
        self._format_group.addButton(webp_radio, 13)
        webp_radio.toggled.connect(lambda checked: checked and self._on_format_selected("webp"))
        raster_layout.addWidget(webp_radio)
        
        raster_group.setLayout(raster_layout)
        layout.addWidget(raster_group)
        
        # 特殊格式
        special_group = QGroupBox("特殊格式", self)
        special_layout = QVBoxLayout()
        
        tikz_radio = QRadioButton("LaTeX TikZ 代码", self)
        self._format_group.addButton(tikz_radio, 20)
        tikz_radio.toggled.connect(lambda checked: checked and self._on_format_selected("tikz"))
        special_layout.addWidget(tikz_radio)
        
        html_radio = QRadioButton("HTML（交互式）", self)
        self._format_group.addButton(html_radio, 21)
        html_radio.toggled.connect(lambda checked: checked and self._on_format_selected("html"))
        special_layout.addWidget(html_radio)
        
        pptx_radio = QRadioButton("PowerPoint (.pptx)", self)
        self._format_group.addButton(pptx_radio, 22)
        pptx_radio.toggled.connect(lambda checked: checked and self._on_format_selected("pptx"))
        special_layout.addWidget(pptx_radio)
        
        gif_radio = QRadioButton("GIF/MP4（动画）", self)
        self._format_group.addButton(gif_radio, 23)
        gif_radio.toggled.connect(lambda checked: checked and self._on_format_selected("gif"))
        special_layout.addWidget(gif_radio)
        
        special_group.setLayout(special_layout)
        layout.addWidget(special_group)
        
        # 格式说明
        self._description_label = QLabel("PDF 格式支持字体嵌入，适合印刷和文档。", self)
        self._description_label.setWordWrap(True)
        self._description_label.setStyleSheet("color: #666; font-style: italic;")
        layout.addWidget(self._description_label)
        
        layout.addStretch()
    
    def _on_format_selected(self, format_name: str) -> None:
        """格式选择"""
        self._config["format"] = format_name
        
        # 更新说明
        descriptions = {
            "pdf": "PDF 格式支持字体嵌入，适合印刷和文档。",
            "svg": "SVG 格式可编辑，适合网页和矢量图形。",
            "eps": "EPS 格式兼容传统印刷流程。",
            "emf": "EMF 格式与 Microsoft Office 兼容。",
            "png": "PNG 格式支持透明背景，适合网页。",
            "tiff": "TIFF 格式无损压缩，支持 CMYK。",
            "jpeg": "JPEG 格式有损压缩，文件小。",
            "webp": "WebP 格式现代网页格式，压缩比高。",
            "tikz": "LaTeX TikZ 代码，可在 LaTeX 文档中使用。",
            "html": "HTML 格式支持交互式图表。",
            "pptx": "PowerPoint 格式，可直接插入演示文稿。",
            "gif": "GIF/MP4 格式，支持动画导出。",
        }
        self._description_label.setText(descriptions.get(format_name, ""))
        
        self.config_changed.emit({"format": format_name})
    
    def set_config(self, config: Dict[str, Any]) -> None:
        """设置配置"""
        self._config = config
        format_name = config.get("format", "pdf")
        
        # 选中对应按钮（简化处理）
        # 根据格式名称选择对应的按钮
        format_map = {
            "pdf": 0, "svg": 1, "eps": 2, "emf": 3,
            "png": 10, "tiff": 11, "jpeg": 12, "webp": 13,
            "tikz": 20, "html": 21, "pptx": 22, "gif": 23,
        }
        button_id = format_map.get(format_name, 0)
        button = self._format_group.button(button_id)
        if button:
            button.setChecked(True)
            self._on_format_selected(format_name)
    
    def get_config(self) -> Dict[str, Any]:
        """获取配置"""
        return {"format": self._config.get("format", "pdf")}

