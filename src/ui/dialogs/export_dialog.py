"""
导出对话框
Export Dialog

图表导出设置界面
"""

from pathlib import Path
from typing import Optional

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout,
    QFormLayout, QLabel, QComboBox, QSpinBox,
    QLineEdit, QPushButton, QGroupBox,
    QDialogButtonBox, QFileDialog, QCheckBox,
)
from PyQt6.QtCore import Qt


class ExportDialog(QDialog):
    """
    导出对话框
    
    提供图表导出的设置选项
    """
    
    def __init__(self, parent: Optional["QWidget"] = None):
        """初始化导出对话框"""
        super().__init__(parent)
        
        self.setWindowTitle("导出图表")
        self.setMinimumWidth(400)
        
        self._export_path: Optional[Path] = None
        
        self._init_ui()
        
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 输出路径
        path_group = QGroupBox("输出位置")
        path_layout = QHBoxLayout(path_group)
        
        self._path_edit = QLineEdit()
        self._path_edit.setPlaceholderText("选择输出路径...")
        path_layout.addWidget(self._path_edit)
        
        browse_btn = QPushButton("浏览...")
        browse_btn.clicked.connect(self._on_browse)
        path_layout.addWidget(browse_btn)
        
        layout.addWidget(path_group)
        
        # 格式设置
        format_group = QGroupBox("格式")
        form = QFormLayout(format_group)
        
        self._format_combo = QComboBox()
        self._format_combo.addItems([
            "PNG - 位图格式",
            "SVG - 矢量图形",
            "PDF - 便携文档",
            "JPEG - 压缩位图",
            "TIFF - 高质量位图",
            "EPS - 矢量格式",
        ])
        self._format_combo.currentIndexChanged.connect(self._on_format_changed)
        form.addRow("格式:", self._format_combo)
        
        layout.addWidget(format_group)
        
        # 尺寸设置
        size_group = QGroupBox("尺寸")
        form = QFormLayout(size_group)
        
        # 宽度
        width_layout = QHBoxLayout()
        self._width_spin = QSpinBox()
        self._width_spin.setRange(100, 10000)
        self._width_spin.setValue(800)
        self._width_spin.setSuffix(" px")
        width_layout.addWidget(self._width_spin)
        form.addRow("宽度:", width_layout)
        
        # 高度
        height_layout = QHBoxLayout()
        self._height_spin = QSpinBox()
        self._height_spin.setRange(100, 10000)
        self._height_spin.setValue(600)
        self._height_spin.setSuffix(" px")
        height_layout.addWidget(self._height_spin)
        form.addRow("高度:", height_layout)
        
        # 保持比例
        self._keep_ratio = QCheckBox("保持宽高比")
        self._keep_ratio.setChecked(True)
        form.addRow(self._keep_ratio)
        
        # DPI
        self._dpi_spin = QSpinBox()
        self._dpi_spin.setRange(72, 1200)
        self._dpi_spin.setValue(300)
        form.addRow("分辨率 (DPI):", self._dpi_spin)
        
        layout.addWidget(size_group)
        
        # 质量设置（仅 JPEG）
        self._quality_group = QGroupBox("质量")
        form = QFormLayout(self._quality_group)
        
        self._quality_spin = QSpinBox()
        self._quality_spin.setRange(1, 100)
        self._quality_spin.setValue(95)
        self._quality_spin.setSuffix("%")
        form.addRow("JPEG 质量:", self._quality_spin)
        
        layout.addWidget(self._quality_group)
        self._quality_group.setVisible(False)
        
        # 选项
        options_group = QGroupBox("选项")
        form = QFormLayout(options_group)
        
        self._transparent_check = QCheckBox("透明背景")
        form.addRow(self._transparent_check)
        
        self._embed_fonts_check = QCheckBox("嵌入字体")
        self._embed_fonts_check.setChecked(True)
        form.addRow(self._embed_fonts_check)
        
        layout.addWidget(options_group)
        
        # 按钮
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | 
            QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self._on_accept)
        button_box.rejected.connect(self.reject)
        
        layout.addWidget(button_box)
        
    def _on_browse(self) -> None:
        """浏览文件"""
        format_index = self._format_combo.currentIndex()
        extensions = ["png", "svg", "pdf", "jpg", "tiff", "eps"]
        ext = extensions[format_index]
        
        filter_map = {
            "png": "PNG 图像 (*.png)",
            "svg": "SVG 矢量图 (*.svg)",
            "pdf": "PDF 文档 (*.pdf)",
            "jpg": "JPEG 图像 (*.jpg *.jpeg)",
            "tiff": "TIFF 图像 (*.tiff *.tif)",
            "eps": "EPS 文件 (*.eps)",
        }
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "导出图表",
            "",
            filter_map.get(ext, "所有文件 (*.*)")
        )
        
        if file_path:
            self._path_edit.setText(file_path)
            self._export_path = Path(file_path)
            
    def _on_format_changed(self, index: int) -> None:
        """格式变化"""
        # JPEG 时显示质量选项
        self._quality_group.setVisible(index == 3)
        
        # 矢量格式禁用 DPI
        is_vector = index in [1, 2, 5]  # SVG, PDF, EPS
        self._dpi_spin.setEnabled(not is_vector)
        
    def _on_accept(self) -> None:
        """确认导出"""
        if not self._path_edit.text():
            return
            
        self._export_path = Path(self._path_edit.text())
        self.accept()
        
    @property
    def export_path(self) -> Optional[Path]:
        """获取导出路径"""
        return self._export_path
        
    @property
    def export_format(self) -> str:
        """获取导出格式"""
        formats = ["png", "svg", "pdf", "jpeg", "tiff", "eps"]
        return formats[self._format_combo.currentIndex()]
        
    @property
    def width(self) -> int:
        """获取宽度"""
        return self._width_spin.value()
        
    @property
    def height(self) -> int:
        """获取高度"""
        return self._height_spin.value()
        
    @property
    def dpi(self) -> int:
        """获取 DPI"""
        return self._dpi_spin.value()
        
    @property
    def quality(self) -> int:
        """获取质量"""
        return self._quality_spin.value()
        
    @property
    def transparent(self) -> bool:
        """获取是否透明背景"""
        return self._transparent_check.isChecked()

