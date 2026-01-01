"""
导出对话框
Export Dialog

主导出对话框框架
"""

from typing import Optional, Dict, Any, List
from pathlib import Path
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QSplitter,
    QPushButton, QDialogButtonBox, QFileDialog,
    QTabWidget, QLabel, QProgressBar, QTextEdit
)
from PyQt6.QtCore import Qt, pyqtSignal, QThread

from .format_panel import FormatPanel
from .size_panel import SizePanel
from .quality_panel import QualityPanel
from .preset_panel import PresetPanel
from .advanced_panel import AdvancedPanel
from .compliance_checker import ComplianceChecker

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ExportDialog(QDialog):
    """导出对话框"""
    
    # 信号
    export_finished = pyqtSignal(str)  # file path
    export_failed = pyqtSignal(str)  # error message
    
    def __init__(self, chart_data: Optional[Any] = None, parent=None):
        """
        初始化导出对话框
        
        Args:
            chart_data: 要导出的图表数据
            parent: 父窗口
        """
        super().__init__(parent)
        
        self.setWindowTitle("导出图表")
        self.setMinimumSize(900, 700)
        self.resize(1100, 800)
        
        self._chart_data = chart_data
        self._export_config: Dict[str, Any] = {}
        self._output_path: Optional[Path] = None
        
        # 初始化 UI
        self._init_ui()
        self._init_connections()
        
        # 初始检查
        self._run_compliance_check()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        
        # 主分割器
        splitter = QSplitter(Qt.Orientation.Horizontal, self)
        layout.addWidget(splitter)
        
        # 左侧：配置面板
        config_tabs = QTabWidget(self)
        
        # 格式选择
        self._format_panel = FormatPanel(self)
        config_tabs.addTab(self._format_panel, "格式")
        
        # 尺寸配置
        self._size_panel = SizePanel(self)
        config_tabs.addTab(self._size_panel, "尺寸")
        
        # 质量配置
        self._quality_panel = QualityPanel(self)
        config_tabs.addTab(self._quality_panel, "质量")
        
        # 期刊预设
        self._preset_panel = PresetPanel(self)
        config_tabs.addTab(self._preset_panel, "预设")
        
        # 高级选项
        self._advanced_panel = AdvancedPanel(self)
        config_tabs.addTab(self._advanced_panel, "高级")
        
        splitter.addWidget(config_tabs)
        
        # 右侧：预览和检查
        from PyQt6.QtWidgets import QWidget
        right_container = QWidget()
        right_layout = QVBoxLayout(right_container)
        right_layout.setContentsMargins(0, 0, 0, 0)
        
        # 预览区域
        preview_label = QLabel("导出预览:", self)
        right_layout.addWidget(preview_label)
        
        self._preview_label = QLabel(self)
        self._preview_label.setMinimumSize(400, 300)
        self._preview_label.setStyleSheet("background-color: #f0f0f0; border: 1px solid #ccc;")
        self._preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._preview_label.setText("预览区域")
        right_layout.addWidget(self._preview_label)
        
        # 合规性检查
        compliance_label = QLabel("合规性检查:", self)
        right_layout.addWidget(compliance_label)
        
        self._compliance_checker = ComplianceChecker(self)
        right_layout.addWidget(self._compliance_checker)
        
        right_layout.addStretch()
        
        splitter.addWidget(right_container)
        
        splitter.setSizes([500, 600])
        
        # 输出路径
        path_layout = QHBoxLayout()
        path_layout.addWidget(QLabel("输出路径:", self))
        
        self._path_edit = QLabel(self)
        self._path_edit.setStyleSheet("border: 1px solid #ccc; padding: 5px;")
        path_layout.addWidget(self._path_edit, stretch=1)
        
        self._browse_btn = QPushButton("浏览...", self)
        self._browse_btn.clicked.connect(self._on_browse_path)
        path_layout.addWidget(self._browse_btn)
        
        layout.addLayout(path_layout)
        
        # 进度条
        self._progress_bar = QProgressBar(self)
        self._progress_bar.setVisible(False)
        layout.addWidget(self._progress_bar)
        
        # 按钮
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Cancel,
            self
        )
        
        self._export_btn = button_box.button(QDialogButtonBox.StandardButton.Ok)
        self._export_btn.setText("导出")
        self._cancel_btn = button_box.button(QDialogButtonBox.StandardButton.Cancel)
        
        layout.addWidget(button_box)
    
    def _init_connections(self) -> None:
        """初始化信号连接"""
        # 面板配置改变
        self._format_panel.config_changed.connect(self._on_config_changed)
        self._size_panel.config_changed.connect(self._on_config_changed)
        self._quality_panel.config_changed.connect(self._on_config_changed)
        self._advanced_panel.config_changed.connect(self._on_config_changed)
        
        # 预设应用
        self._preset_panel.preset_applied.connect(self._on_preset_applied)
        
        # 按钮
        self._export_btn.clicked.connect(self._on_export)
        self._cancel_btn.clicked.connect(self.reject)
        
        # 初始路径
        self._update_output_path()
    
    def _on_config_changed(self, config_update: Dict[str, Any]) -> None:
        """配置改变"""
        self._export_config.update(config_update)
        self._update_output_path()
        self._run_compliance_check()
    
    def _on_preset_applied(self, preset_config: Dict[str, Any]) -> None:
        """预设应用"""
        self._export_config.update(preset_config)
        
        # 更新各个面板
        self._format_panel.set_config(self._export_config)
        self._size_panel.set_config(self._export_config)
        self._quality_panel.set_config(self._export_config)
        self._advanced_panel.set_config(self._export_config)
        
        self._update_output_path()
        self._run_compliance_check()
    
    def _update_output_path(self) -> None:
        """更新输出路径"""
        format_name = self._export_config.get("format", "png")
        default_name = f"chart.{format_name.lower()}"
        self._path_edit.setText(default_name)
    
    def _on_browse_path(self) -> None:
        """浏览路径"""
        format_name = self._export_config.get("format", "png")
        
        # 文件过滤器
        filters = {
            "pdf": "PDF 文件 (*.pdf)",
            "svg": "SVG 文件 (*.svg)",
            "eps": "EPS 文件 (*.eps)",
            "png": "PNG 文件 (*.png)",
            "tiff": "TIFF 文件 (*.tiff *.tif)",
            "jpeg": "JPEG 文件 (*.jpg *.jpeg)",
            "webp": "WebP 文件 (*.webp)",
        }
        
        filter_text = filters.get(format_name, "所有文件 (*.*)")
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存文件", self._path_edit.text(), filter_text
        )
        
        if file_path:
            self._path_edit.setText(file_path)
            self._output_path = Path(file_path)
    
    def _run_compliance_check(self) -> None:
        """运行合规性检查"""
        if self._compliance_checker:
            self._compliance_checker.check_compliance(self._export_config, self._chart_data)
    
    def _on_export(self) -> None:
        """导出"""
        if not self._output_path:
            self._output_path = Path(self._path_edit.text())
        
        if not self._output_path.parent.exists():
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "错误", "输出目录不存在")
            return
        
        # 收集所有配置
        self._export_config.update(self._format_panel.get_config())
        self._export_config.update(self._size_panel.get_config())
        self._export_config.update(self._quality_panel.get_config())
        self._export_config.update(self._advanced_panel.get_config())
        
        # 显示进度
        self._progress_bar.setVisible(True)
        self._progress_bar.setRange(0, 0)  # 不确定进度
        self._export_btn.setEnabled(False)
        
        # 异步导出
        self._export_worker = ExportWorker(self._chart_data, self._export_config, self._output_path)
        self._export_worker.progress_updated.connect(self._on_export_progress)
        self._export_worker.finished.connect(self._on_export_finished)
        self._export_worker.error_occurred.connect(self._on_export_error)
        self._export_worker.start()
    
    def _on_export_progress(self, progress: int, message: str) -> None:
        """导出进度"""
        self._progress_bar.setValue(progress)
        self._progress_bar.setFormat(message)
    
    def _on_export_finished(self) -> None:
        """导出完成"""
        self._progress_bar.setVisible(False)
        self._export_btn.setEnabled(True)
        self.export_finished.emit(str(self._output_path))
        self.accept()
    
    def _on_export_error(self, error: str) -> None:
        """导出错误"""
        self._progress_bar.setVisible(False)
        self._export_btn.setEnabled(True)
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.critical(self, "导出失败", f"导出时发生错误:\n{error}")
        self.export_failed.emit(error)


class ExportWorker(QThread):
    """导出工作线程"""
    
    progress_updated = pyqtSignal(int, str)  # progress, message
    finished = pyqtSignal()
    error_occurred = pyqtSignal(str)  # error message
    
    def __init__(self, chart_data: Any, config: Dict[str, Any], output_path: Path):
        """初始化导出工作线程"""
        super().__init__()
        self._chart_data = chart_data
        self._config = config
        self._output_path = output_path
    
    def run(self) -> None:
        """运行导出"""
        try:
            self.progress_updated.emit(10, "准备导出...")
            
            format_name = self._config.get("format", "png")
            
            if format_name in ["pdf", "svg", "eps"]:
                self._export_vector()
            elif format_name in ["png", "tiff", "jpeg", "webp"]:
                self._export_raster()
            else:
                self._export_special()
            
            self.progress_updated.emit(100, "导出完成")
            self.finished.emit()
            
        except Exception as e:
            logger.error(f"导出失败: {e}")
            self.error_occurred.emit(str(e))
    
    def _export_vector(self) -> None:
        """导出矢量图"""
        # TODO: 使用渲染引擎导出
        pass
    
    def _export_raster(self) -> None:
        """导出位图"""
        # TODO: 使用渲染引擎导出
        pass
    
    def _export_special(self) -> None:
        """导出特殊格式"""
        # TODO: 实现特殊格式导出
        pass

