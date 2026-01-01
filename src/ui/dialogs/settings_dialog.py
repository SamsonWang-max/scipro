"""
设置对话框
Settings Dialog

应用程序设置界面
"""

from typing import Optional

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout,
    QTabWidget, QWidget, QFormLayout,
    QLabel, QComboBox, QCheckBox, QSpinBox,
    QPushButton, QGroupBox, QDialogButtonBox,
)
from PyQt6.QtCore import Qt

from src.utils.config import ConfigManager


class SettingsDialog(QDialog):
    """
    设置对话框
    
    提供应用程序设置的图形界面
    """
    
    def __init__(
        self, 
        config_manager: ConfigManager,
        parent: Optional[QWidget] = None
    ):
        """
        初始化设置对话框
        
        Args:
            config_manager: 配置管理器
            parent: 父窗口
        """
        super().__init__(parent)
        
        self._config_manager = config_manager
        
        self.setWindowTitle("设置")
        self.setMinimumSize(500, 400)
        
        self._init_ui()
        self._load_settings()
        
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 标签页
        tab_widget = QTabWidget()
        
        # 常规设置
        general_tab = self._create_general_tab()
        tab_widget.addTab(general_tab, "常规")
        
        # 编辑器设置
        editor_tab = self._create_editor_tab()
        tab_widget.addTab(editor_tab, "编辑器")
        
        # 导出设置
        export_tab = self._create_export_tab()
        tab_widget.addTab(export_tab, "导出")
        
        layout.addWidget(tab_widget)
        
        # 按钮
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | 
            QDialogButtonBox.StandardButton.Cancel |
            QDialogButtonBox.StandardButton.Apply
        )
        button_box.accepted.connect(self._on_accept)
        button_box.rejected.connect(self.reject)
        button_box.button(QDialogButtonBox.StandardButton.Apply).clicked.connect(self._on_apply)
        
        layout.addWidget(button_box)
        
    def _create_general_tab(self) -> QWidget:
        """创建常规设置标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 外观设置
        appearance_group = QGroupBox("外观")
        form = QFormLayout(appearance_group)
        
        self._theme_combo = QComboBox()
        self._theme_combo.addItems(["浅色", "深色", "系统"])
        form.addRow("主题:", self._theme_combo)
        
        self._language_combo = QComboBox()
        self._language_combo.addItems(["简体中文", "English"])
        form.addRow("语言:", self._language_combo)
        
        layout.addWidget(appearance_group)
        
        # 启动设置
        startup_group = QGroupBox("启动")
        form = QFormLayout(startup_group)
        
        self._restore_check = QCheckBox("恢复上次的窗口位置和大小")
        form.addRow(self._restore_check)
        
        self._recent_spin = QSpinBox()
        self._recent_spin.setRange(0, 30)
        form.addRow("最近文件数量:", self._recent_spin)
        
        layout.addWidget(startup_group)
        
        layout.addStretch()
        return widget
        
    def _create_editor_tab(self) -> QWidget:
        """创建编辑器设置标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 自动保存
        autosave_group = QGroupBox("自动保存")
        form = QFormLayout(autosave_group)
        
        self._autosave_check = QCheckBox("启用自动保存")
        form.addRow(self._autosave_check)
        
        self._autosave_interval = QSpinBox()
        self._autosave_interval.setRange(30, 3600)
        self._autosave_interval.setSuffix(" 秒")
        form.addRow("保存间隔:", self._autosave_interval)
        
        layout.addWidget(autosave_group)
        
        # 编辑选项
        edit_group = QGroupBox("编辑")
        form = QFormLayout(edit_group)
        
        self._undo_limit = QSpinBox()
        self._undo_limit.setRange(10, 1000)
        form.addRow("撤销步数限制:", self._undo_limit)
        
        self._grid_check = QCheckBox("显示网格")
        form.addRow(self._grid_check)
        
        self._snap_check = QCheckBox("对齐到网格")
        form.addRow(self._snap_check)
        
        self._grid_size = QSpinBox()
        self._grid_size.setRange(5, 100)
        self._grid_size.setSuffix(" 像素")
        form.addRow("网格大小:", self._grid_size)
        
        layout.addWidget(edit_group)
        
        layout.addStretch()
        return widget
        
    def _create_export_tab(self) -> QWidget:
        """创建导出设置标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 默认设置
        default_group = QGroupBox("默认值")
        form = QFormLayout(default_group)
        
        self._format_combo = QComboBox()
        self._format_combo.addItems(["PNG", "SVG", "PDF", "JPEG"])
        form.addRow("默认格式:", self._format_combo)
        
        self._dpi_spin = QSpinBox()
        self._dpi_spin.setRange(72, 1200)
        form.addRow("默认 DPI:", self._dpi_spin)
        
        self._quality_spin = QSpinBox()
        self._quality_spin.setRange(1, 100)
        self._quality_spin.setSuffix("%")
        form.addRow("JPEG 质量:", self._quality_spin)
        
        layout.addWidget(default_group)
        
        layout.addStretch()
        return widget
        
    def _load_settings(self) -> None:
        """从配置加载设置"""
        config = self._config_manager.config
        
        # 常规
        theme_map = {"dark": 1, "light": 0, "system": 2}
        self._theme_combo.setCurrentIndex(theme_map.get(config.theme, 0))
        
        lang_map = {"zh_CN": 0, "en_US": 1}
        self._language_combo.setCurrentIndex(lang_map.get(config.language, 0))
        
        self._recent_spin.setValue(config.max_recent_files)
        
        # 编辑器
        self._autosave_check.setChecked(config.editor.auto_save)
        self._autosave_interval.setValue(config.editor.auto_save_interval)
        self._undo_limit.setValue(config.editor.undo_limit)
        self._grid_check.setChecked(config.editor.grid_visible)
        self._snap_check.setChecked(config.editor.snap_to_grid)
        self._grid_size.setValue(config.editor.grid_size)
        
        # 导出
        format_map = {"png": 0, "svg": 1, "pdf": 2, "jpeg": 3}
        self._format_combo.setCurrentIndex(format_map.get(config.export.default_format.lower(), 0))
        self._dpi_spin.setValue(config.export.default_dpi)
        self._quality_spin.setValue(config.export.default_quality)
        
    def _save_settings(self) -> None:
        """保存设置到配置"""
        config = self._config_manager.config
        
        # 常规
        theme_list = ["light", "dark", "system"]
        config.theme = theme_list[self._theme_combo.currentIndex()]
        
        lang_list = ["zh_CN", "en_US"]
        config.language = lang_list[self._language_combo.currentIndex()]
        
        config.max_recent_files = self._recent_spin.value()
        
        # 编辑器
        config.editor.auto_save = self._autosave_check.isChecked()
        config.editor.auto_save_interval = self._autosave_interval.value()
        config.editor.undo_limit = self._undo_limit.value()
        config.editor.grid_visible = self._grid_check.isChecked()
        config.editor.snap_to_grid = self._snap_check.isChecked()
        config.editor.grid_size = self._grid_size.value()
        
        # 导出
        format_list = ["png", "svg", "pdf", "jpeg"]
        config.export.default_format = format_list[self._format_combo.currentIndex()]
        config.export.default_dpi = self._dpi_spin.value()
        config.export.default_quality = self._quality_spin.value()
        
    def _on_apply(self) -> None:
        """应用设置"""
        self._save_settings()
        self._config_manager.save()
        
    def _on_accept(self) -> None:
        """确定"""
        self._on_apply()
        self.accept()

