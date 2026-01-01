"""
质量配置面板
Quality Panel

配置导出质量选项
"""

from typing import Dict, Any
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QGroupBox, QSlider,
    QLabel, QComboBox, QCheckBox, QFileDialog,
    QPushButton, QLineEdit
)
from PyQt6.QtCore import Qt, pyqtSignal

from src.utils.logger import get_logger

logger = get_logger(__name__)


class QualityPanel(QWidget):
    """质量配置面板"""
    
    # 信号
    config_changed = pyqtSignal(dict)  # config update
    
    def __init__(self, parent=None):
        """初始化质量面板"""
        super().__init__(parent)
        
        self._config: Dict[str, Any] = {}
        
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 位图压缩质量
        compression_group = QGroupBox("压缩质量（JPEG）", self)
        compression_layout = QVBoxLayout()
        
        self._quality_slider = QSlider(Qt.Orientation.Horizontal, self)
        self._quality_slider.setRange(1, 100)
        self._quality_slider.setValue(95)
        self._quality_slider.valueChanged.connect(self._on_config_changed)
        compression_layout.addWidget(self._quality_slider)
        
        self._quality_label = QLabel("质量: 95", self)
        self._quality_slider.valueChanged.connect(lambda v: self._quality_label.setText(f"质量: {v}"))
        compression_layout.addWidget(self._quality_label)
        
        compression_group.setLayout(compression_layout)
        layout.addWidget(compression_group)
        
        # 渲染选项
        render_group = QGroupBox("渲染选项", self)
        render_layout = QVBoxLayout()
        
        self._antialiasing = QCheckBox("启用抗锯齿", self)
        self._antialiasing.setChecked(True)
        self._antialiasing.toggled.connect(self._on_config_changed)
        render_layout.addWidget(self._antialiasing)
        
        render_group.setLayout(render_layout)
        layout.addWidget(render_group)
        
        # 字体处理
        font_group = QGroupBox("字体处理", self)
        font_layout = QVBoxLayout()
        
        font_layout.addWidget(QLabel("字体处理方式:", self))
        self._font_mode = QComboBox(self)
        self._font_mode.addItems(["嵌入字体", "轮廓化字体", "保留字体名称"])
        self._font_mode.currentTextChanged.connect(self._on_config_changed)
        font_layout.addWidget(self._font_mode)
        
        font_group.setLayout(font_layout)
        layout.addWidget(font_group)
        
        # 色彩空间
        color_group = QGroupBox("色彩空间", self)
        color_layout = QVBoxLayout()
        
        color_layout.addWidget(QLabel("色彩模式:", self))
        self._color_mode = QComboBox(self)
        self._color_mode.addItems(["RGB", "CMYK", "灰度"])
        self._color_mode.currentTextChanged.connect(self._on_config_changed)
        color_layout.addWidget(self._color_mode)
        
        # 色彩配置文件
        color_layout.addWidget(QLabel("ICC 配置文件:", self))
        icc_layout = QHBoxLayout()
        
        self._icc_path = QLineEdit(self)
        self._icc_path.setPlaceholderText("使用默认配置文件")
        icc_layout.addWidget(self._icc_path)
        
        self._icc_browse_btn = QPushButton("浏览...", self)
        self._icc_browse_btn.clicked.connect(self._on_browse_icc)
        icc_layout.addWidget(self._icc_browse_btn)
        
        color_layout.addLayout(icc_layout)
        
        color_group.setLayout(color_layout)
        layout.addWidget(color_group)
        
        # 透明度处理
        transparency_group = QGroupBox("透明度处理", self)
        transparency_layout = QVBoxLayout()
        
        self._transparency_mode = QComboBox(self)
        self._transparency_mode.addItems(["保留透明", "白色背景", "黑色背景", "自定义颜色"])
        self._transparency_mode.currentTextChanged.connect(self._on_config_changed)
        transparency_layout.addWidget(self._transparency_mode)
        
        transparency_group.setLayout(transparency_layout)
        layout.addWidget(transparency_group)
        
        layout.addStretch()
    
    def _on_browse_icc(self) -> None:
        """浏览 ICC 配置文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择 ICC 配置文件", "", "ICC 配置文件 (*.icc *.icm)"
        )
        if file_path:
            self._icc_path.setText(file_path)
            self._on_config_changed()
    
    def _on_config_changed(self) -> None:
        """配置改变"""
        self._config.update({
            "quality": self._quality_slider.value(),
            "antialiasing": self._antialiasing.isChecked(),
            "font_mode": self._font_mode.currentText(),
            "color_mode": self._color_mode.currentText().lower(),
            "icc_profile": self._icc_path.text() if self._icc_path.text() else None,
            "transparency_mode": self._transparency_mode.currentText(),
        })
        self.config_changed.emit(self._config)
    
    def set_config(self, config: Dict[str, Any]) -> None:
        """设置配置"""
        self._config = config
        
        self._quality_slider.setValue(config.get("quality", 95))
        self._antialiasing.setChecked(config.get("antialiasing", True))
        
        font_mode = config.get("font_mode", "嵌入字体")
        self._font_mode.setCurrentText(font_mode)
        
        color_mode = config.get("color_mode", "rgb").upper()
        self._color_mode.setCurrentText(color_mode)
        
        icc_profile = config.get("icc_profile")
        if icc_profile:
            self._icc_path.setText(icc_profile)
        
        transparency_mode = config.get("transparency_mode", "保留透明")
        self._transparency_mode.setCurrentText(transparency_mode)
    
    def get_config(self) -> Dict[str, Any]:
        """获取配置"""
        return {
            "quality": self._quality_slider.value(),
            "antialiasing": self._antialiasing.isChecked(),
            "font_mode": self._font_mode.currentText(),
            "color_mode": self._color_mode.currentText().lower(),
            "icc_profile": self._icc_path.text() if self._icc_path.text() else None,
            "transparency_mode": self._transparency_mode.currentText(),
        }

