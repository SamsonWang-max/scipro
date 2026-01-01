"""
合规性检查器
Compliance Checker

检查导出配置是否符合要求
"""

from typing import Dict, Any, Optional, List, Tuple
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QTextEdit, QLabel
)
from PyQt6.QtGui import QColor

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ComplianceChecker(QWidget):
    """合规性检查器"""
    
    def __init__(self, parent=None):
        """初始化合规性检查器"""
        super().__init__(parent)
        
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self._report_text = QTextEdit(self)
        self._report_text.setReadOnly(True)
        self._report_text.setMaximumHeight(200)
        self._report_text.setStyleSheet("background-color: #f9f9f9; border: 1px solid #ddd;")
        layout.addWidget(self._report_text)
    
    def check_compliance(
        self,
        config: Dict[str, Any],
        chart_data: Optional[Any] = None
    ) -> List[Tuple[str, str]]:
        """
        检查合规性
        
        Args:
            config: 导出配置
            chart_data: 图表数据
            
        Returns:
            检查结果列表 [(级别, 消息), ...]
        """
        issues = []
        warnings = []
        info = []
        
        # DPI 检查
        dpi = config.get("dpi", 300)
        if dpi < 300:
            warnings.append(f"DPI 较低 ({dpi})，建议使用 300 DPI 或更高")
        elif dpi >= 300:
            info.append(f"DPI: {dpi} ✓")
        
        # 尺寸检查
        size = config.get("size", {})
        width = size.get("width", 6.0)
        height = size.get("height", 4.5)
        
        if width < 2.0 or height < 2.0:
            warnings.append("图表尺寸较小，可能影响清晰度")
        
        info.append(f"尺寸: {width:.2f} × {height:.2f} {size.get('unit', 'inch')}")
        
        # 格式检查
        format_name = config.get("format", "png")
        if format_name == "jpeg":
            if config.get("quality", 95) < 90:
                warnings.append("JPEG 质量较低，可能导致压缩伪影")
        
        # 字体检查
        font_mode = config.get("font_mode", "嵌入字体")
        if font_mode != "嵌入字体" and format_name == "pdf":
            warnings.append("PDF 格式建议嵌入字体以确保可移植性")
        
        # 色彩模式检查
        color_mode = config.get("color_mode", "rgb")
        if format_name in ["tiff", "pdf"] and color_mode == "cmyk":
            info.append("CMYK 模式适合印刷")
        elif format_name == "png" and color_mode == "cmyk":
            warnings.append("PNG 格式不完全支持 CMYK，建议使用 TIFF 或 PDF")
        
        # 文件大小估算
        estimated_size = self._estimate_file_size(config, width, height, dpi)
        info.append(f"估计文件大小: {estimated_size}")
        
        # 生成报告
        report_lines = []
        
        if issues:
            report_lines.append("<b style='color: red;'>❌ 错误:</b>")
            for issue in issues:
                report_lines.append(f"  • {issue}")
        
        if warnings:
            report_lines.append("<b style='color: orange;'>⚠️ 警告:</b>")
            for warning in warnings:
                report_lines.append(f"  • {warning}")
        
        if info:
            report_lines.append("<b style='color: green;'>✓ 信息:</b>")
            for item in info:
                report_lines.append(f"  • {item}")
        
        if not (issues or warnings or info):
            report_lines.append("<b style='color: green;'>✓ 配置检查通过</b>")
        
        self._report_text.setHtml("<br>".join(report_lines) if report_lines else "配置检查通过")
        
        return issues + warnings
    
    def _estimate_file_size(self, config: Dict[str, Any], width: float, height: float, dpi: int) -> str:
        """估算文件大小"""
        format_name = config.get("format", "png")
        
        # 计算像素数
        pixels = (width * dpi) * (height * dpi)
        
        # 根据不同格式估算
        if format_name == "png":
            # PNG: 约 4 bytes/pixel（RGBA）
            size_bytes = pixels * 4
        elif format_name == "jpeg":
            # JPEG: 根据质量估算
            quality = config.get("quality", 95)
            bytes_per_pixel = 0.5 if quality > 90 else 0.2 if quality > 70 else 0.1
            size_bytes = pixels * bytes_per_pixel
        elif format_name == "pdf":
            # PDF: 矢量格式，估算为较小的固定值 + 基于复杂度的值
            size_bytes = 50000 + pixels * 0.05
        elif format_name == "svg":
            # SVG: 矢量格式，通常较小
            size_bytes = 20000 + pixels * 0.02
        else:
            # 其他格式：粗略估算
            size_bytes = pixels * 3
        
        # 转换为可读格式
        if size_bytes < 1024:
            return f"{size_bytes:.0f} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / (1024 * 1024):.1f} MB"

