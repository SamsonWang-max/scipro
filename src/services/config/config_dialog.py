"""
配置对话框
Config Dialog

设置界面
"""

from typing import Optional
from pathlib import Path
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget,
    QWidget, QPushButton, QDialogButtonBox, QGroupBox,
    QLabel, QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox,
    QCheckBox, QFileDialog, QMessageBox, QListWidget,
    QListWidgetItem
)
from PyQt6.QtCore import Qt, pyqtSignal

from .config_manager import ConfigManager
from .shortcuts_manager import ShortcutsManager

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ConfigDialog(QDialog):
    """配置对话框"""
    
    # 信号
    config_applied = pyqtSignal()
    
    def __init__(self, config_manager: ConfigManager, shortcuts_manager: ShortcutsManager, parent=None):
        """
        初始化配置对话框
        
        Args:
            config_manager: 配置管理器
            shortcuts_manager: 快捷键管理器
            parent: 父窗口
        """
        super().__init__(parent)
        
        self.setWindowTitle("设置")
        self.setMinimumSize(800, 600)
        self.resize(900, 700)
        
        self._config_manager = config_manager
        self._shortcuts_manager = shortcuts_manager
        
        # 备份当前配置
        self._backup_config()
        
        self._init_ui()
        self._load_configs()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 搜索框
        search_layout = QHBoxLayout()
        search_label = QLabel("搜索:", self)
        search_layout.addWidget(search_label)
        
        self._search_edit = QLineEdit(self)
        self._search_edit.setPlaceholderText("搜索配置项...")
        self._search_edit.textChanged.connect(self._on_search)
        search_layout.addWidget(self._search_edit)
        
        layout.addLayout(search_layout)
        
        # 选项卡
        self._tabs = QTabWidget(self)
        
        # 界面标签页
        ui_tab = self._create_ui_tab()
        self._tabs.addTab(ui_tab, "界面")
        
        # 性能标签页
        performance_tab = self._create_performance_tab()
        self._tabs.addTab(performance_tab, "性能")
        
        # 路径标签页
        paths_tab = self._create_paths_tab()
        self._tabs.addTab(paths_tab, "路径")
        
        # 导出标签页
        export_tab = self._create_export_tab()
        self._tabs.addTab(export_tab, "导出")
        
        # 快捷键标签页
        shortcuts_tab = self._create_shortcuts_tab()
        self._tabs.addTab(shortcuts_tab, "快捷键")
        
        layout.addWidget(self._tabs)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        reset_btn = QPushButton("重置为默认", self)
        reset_btn.clicked.connect(self._on_reset)
        button_layout.addWidget(reset_btn)
        
        import_btn = QPushButton("导入...", self)
        import_btn.clicked.connect(self._on_import)
        button_layout.addWidget(import_btn)
        
        export_btn = QPushButton("导出...", self)
        export_btn.clicked.connect(self._on_export)
        button_layout.addWidget(export_btn)
        
        button_layout.addStretch()
        
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Apply |
            QDialogButtonBox.StandardButton.Cancel,
            self
        )
        
        apply_btn = button_box.button(QDialogButtonBox.StandardButton.Apply)
        apply_btn.clicked.connect(self._on_apply)
        
        button_box.button(QDialogButtonBox.StandardButton.Ok).clicked.connect(self._on_ok)
        button_box.button(QDialogButtonBox.StandardButton.Cancel).clicked.connect(self.reject)
        
        button_layout.addWidget(button_box)
        layout.addLayout(button_layout)
    
    def _create_ui_tab(self) -> QWidget:
        """创建界面标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 外观组
        appearance_group = QGroupBox("外观", self)
        appearance_layout = QVBoxLayout()
        
        appearance_layout.addWidget(QLabel("主题:", self))
        self._theme_combo = QComboBox(self)
        self._theme_combo.addItems(["light", "dark", "custom"])
        appearance_layout.addWidget(self._theme_combo)
        
        appearance_layout.addWidget(QLabel("语言:", self))
        self._language_combo = QComboBox(self)
        self._language_combo.addItems(["zh_CN", "en_US"])
        appearance_layout.addWidget(self._language_combo)
        
        appearance_layout.addWidget(QLabel("字体大小:", self))
        self._font_size_spin = QSpinBox(self)
        self._font_size_spin.setRange(8, 24)
        self._font_size_spin.setValue(12)
        appearance_layout.addWidget(self._font_size_spin)
        
        appearance_group.setLayout(appearance_layout)
        layout.addWidget(appearance_group)
        
        # 界面元素组
        elements_group = QGroupBox("界面元素", self)
        elements_layout = QVBoxLayout()
        
        self._toolbar_visible = QCheckBox("显示工具栏", self)
        elements_layout.addWidget(self._toolbar_visible)
        
        self._statusbar_visible = QCheckBox("显示状态栏", self)
        elements_layout.addWidget(self._statusbar_visible)
        
        elements_group.setLayout(elements_layout)
        layout.addWidget(elements_group)
        
        layout.addStretch()
        return widget
    
    def _create_performance_tab(self) -> QWidget:
        """创建性能标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 缓存组
        cache_group = QGroupBox("缓存", self)
        cache_layout = QVBoxLayout()
        
        cache_layout.addWidget(QLabel("缓存大小 (MB):", self))
        self._cache_size_spin = QSpinBox(self)
        self._cache_size_spin.setRange(64, 4096)
        self._cache_size_spin.setValue(512)
        cache_layout.addWidget(self._cache_size_spin)
        
        cache_group.setLayout(cache_layout)
        layout.addWidget(cache_group)
        
        # 撤销历史组
        undo_group = QGroupBox("撤销历史", self)
        undo_layout = QVBoxLayout()
        
        undo_layout.addWidget(QLabel("最大撤销步数:", self))
        self._max_undo_spin = QSpinBox(self)
        self._max_undo_spin.setRange(10, 200)
        self._max_undo_spin.setValue(50)
        undo_layout.addWidget(self._max_undo_spin)
        
        undo_group.setLayout(undo_layout)
        layout.addWidget(undo_group)
        
        # 自动保存组
        autosave_group = QGroupBox("自动保存", self)
        autosave_layout = QVBoxLayout()
        
        autosave_layout.addWidget(QLabel("自动保存间隔 (秒):", self))
        self._autosave_interval_spin = QSpinBox(self)
        self._autosave_interval_spin.setRange(60, 3600)
        self._autosave_interval_spin.setSingleStep(60)
        self._autosave_interval_spin.setValue(300)
        autosave_layout.addWidget(self._autosave_interval_spin)
        
        autosave_group.setLayout(autosave_layout)
        layout.addWidget(autosave_group)
        
        # GPU 加速组
        gpu_group = QGroupBox("GPU 加速", self)
        gpu_layout = QVBoxLayout()
        
        self._gpu_acceleration = QCheckBox("启用 GPU 加速", self)
        gpu_layout.addWidget(self._gpu_acceleration)
        
        gpu_group.setLayout(gpu_layout)
        layout.addWidget(gpu_group)
        
        layout.addStretch()
        return widget
    
    def _create_paths_tab(self) -> QWidget:
        """创建路径标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 项目目录
        layout.addWidget(QLabel("默认项目目录:", self))
        project_dir_layout = QHBoxLayout()
        self._project_dir_edit = QLineEdit(self)
        project_dir_layout.addWidget(self._project_dir_edit)
        
        browse_project_btn = QPushButton("浏览...", self)
        browse_project_btn.clicked.connect(
            lambda: self._browse_directory(self._project_dir_edit)
        )
        project_dir_layout.addWidget(browse_project_btn)
        layout.addLayout(project_dir_layout)
        
        # 插件目录
        layout.addWidget(QLabel("插件目录:", self))
        plugin_dir_layout = QHBoxLayout()
        self._plugin_dir_edit = QLineEdit(self)
        plugin_dir_layout.addWidget(self._plugin_dir_edit)
        
        browse_plugin_btn = QPushButton("浏览...", self)
        browse_plugin_btn.clicked.connect(
            lambda: self._browse_directory(self._plugin_dir_edit)
        )
        plugin_dir_layout.addWidget(browse_plugin_btn)
        layout.addLayout(plugin_dir_layout)
        
        # 模板目录
        layout.addWidget(QLabel("模板目录:", self))
        template_dir_layout = QHBoxLayout()
        self._template_dir_edit = QLineEdit(self)
        template_dir_layout.addWidget(self._template_dir_edit)
        
        browse_template_btn = QPushButton("浏览...", self)
        browse_template_btn.clicked.connect(
            lambda: self._browse_directory(self._template_dir_edit)
        )
        template_dir_layout.addWidget(browse_template_btn)
        layout.addLayout(template_dir_layout)
        
        layout.addStretch()
        return widget
    
    def _create_export_tab(self) -> QWidget:
        """创建导出标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 默认格式
        layout.addWidget(QLabel("默认导出格式:", self))
        self._export_format_combo = QComboBox(self)
        self._export_format_combo.addItems(["pdf", "png", "svg", "tiff"])
        layout.addWidget(self._export_format_combo)
        
        # DPI
        layout.addWidget(QLabel("默认 DPI:", self))
        self._export_dpi_spin = QSpinBox(self)
        self._export_dpi_spin.setRange(72, 1200)
        self._export_dpi_spin.setValue(300)
        layout.addWidget(self._export_dpi_spin)
        
        # 默认尺寸
        size_layout = QHBoxLayout()
        size_layout.addWidget(QLabel("宽度 (英寸):", self))
        self._export_width_spin = QDoubleSpinBox(self)
        self._export_width_spin.setRange(0.1, 100)
        self._export_width_spin.setValue(6.0)
        self._export_width_spin.setDecimals(2)
        size_layout.addWidget(self._export_width_spin)
        
        size_layout.addWidget(QLabel("高度 (英寸):", self))
        self._export_height_spin = QDoubleSpinBox(self)
        self._export_height_spin.setRange(0.1, 100)
        self._export_height_spin.setValue(4.5)
        self._export_height_spin.setDecimals(2)
        size_layout.addWidget(self._export_height_spin)
        layout.addLayout(size_layout)
        
        layout.addStretch()
        return widget
    
    def _create_shortcuts_tab(self) -> QWidget:
        """创建快捷键标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 快捷键列表
        shortcuts_label = QLabel("快捷键列表:", self)
        layout.addWidget(shortcuts_label)
        
        self._shortcuts_list = QListWidget(self)
        layout.addWidget(self._shortcuts_list)
        
        # 编辑按钮
        shortcuts_btn_layout = QHBoxLayout()
        
        edit_btn = QPushButton("编辑", self)
        edit_btn.clicked.connect(self._on_edit_shortcut)
        shortcuts_btn_layout.addWidget(edit_btn)
        
        reset_shortcut_btn = QPushButton("重置", self)
        reset_shortcut_btn.clicked.connect(self._on_reset_shortcut)
        shortcuts_btn_layout.addWidget(reset_shortcut_btn)
        
        reset_all_shortcuts_btn = QPushButton("重置全部", self)
        reset_all_shortcuts_btn.clicked.connect(self._on_reset_all_shortcuts)
        shortcuts_btn_layout.addWidget(reset_all_shortcuts_btn)
        
        shortcuts_btn_layout.addStretch()
        layout.addLayout(shortcuts_btn_layout)
        
        return widget
    
    def _load_configs(self) -> None:
        """加载配置"""
        app_config = self._config_manager.get_app_config()
        
        # 界面配置
        self._theme_combo.setCurrentText(app_config.theme)
        self._language_combo.setCurrentText(app_config.language)
        self._font_size_spin.setValue(app_config.font_size)
        self._toolbar_visible.setChecked(app_config.toolbar_visible)
        self._statusbar_visible.setChecked(app_config.statusbar_visible)
        
        # 性能配置
        self._cache_size_spin.setValue(app_config.cache_size_mb)
        self._max_undo_spin.setValue(app_config.max_undo_steps)
        self._autosave_interval_spin.setValue(app_config.auto_save_interval)
        self._gpu_acceleration.setChecked(app_config.gpu_acceleration)
        
        # 路径配置
        self._project_dir_edit.setText(app_config.default_project_dir or "")
        self._plugin_dir_edit.setText(app_config.plugin_dir or "")
        self._template_dir_edit.setText(app_config.template_dir or "")
        
        # 导出配置
        self._export_format_combo.setCurrentText(app_config.export_default_format)
        self._export_dpi_spin.setValue(app_config.export_default_dpi)
        self._export_width_spin.setValue(app_config.export_default_width)
        self._export_height_spin.setValue(app_config.export_default_height)
        
        # 加载快捷键列表
        self._load_shortcuts_list()
    
    def _load_shortcuts_list(self) -> None:
        """加载快捷键列表"""
        self._shortcuts_list.clear()
        shortcuts = self._shortcuts_manager.get_all_shortcuts()
        
        for action_name, shortcut in sorted(shortcuts.items()):
            item = QListWidgetItem(f"{action_name}: {shortcut}")
            item.setData(Qt.ItemDataRole.UserRole, action_name)
            self._shortcuts_list.addItem(item)
    
    def _save_configs(self) -> None:
        """保存配置"""
        app_config = self._config_manager.get_app_config()
        
        # 界面配置
        app_config.theme = self._theme_combo.currentText()
        app_config.language = self._language_combo.currentText()
        app_config.font_size = self._font_size_spin.value()
        app_config.toolbar_visible = self._toolbar_visible.isChecked()
        app_config.statusbar_visible = self._statusbar_visible.isChecked()
        
        # 性能配置
        app_config.cache_size_mb = self._cache_size_spin.value()
        app_config.max_undo_steps = self._max_undo_spin.value()
        app_config.auto_save_interval = self._autosave_interval_spin.value()
        app_config.gpu_acceleration = self._gpu_acceleration.isChecked()
        
        # 路径配置
        app_config.default_project_dir = self._project_dir_edit.text() or None
        app_config.plugin_dir = self._plugin_dir_edit.text() or None
        app_config.template_dir = self._template_dir_edit.text() or None
        
        # 导出配置
        app_config.export_default_format = self._export_format_combo.currentText()
        app_config.export_default_dpi = self._export_dpi_spin.value()
        app_config.export_default_width = self._export_width_spin.value()
        app_config.export_default_height = self._export_height_spin.value()
        
        # 保存
        self._config_manager.save_app_config()
    
    def _backup_config(self) -> None:
        """备份配置"""
        storage = self._config_manager.get_storage()
        storage.backup_config("app_config.json")
    
    def _browse_directory(self, line_edit: QLineEdit) -> None:
        """浏览目录"""
        current_dir = line_edit.text() or str(Path.home())
        dir_path = QFileDialog.getExistingDirectory(self, "选择目录", current_dir)
        if dir_path:
            line_edit.setText(dir_path)
    
    def _on_search(self, text: str) -> None:
        """搜索配置"""
        # TODO: 实现搜索功能
        pass
    
    def _on_apply(self) -> None:
        """应用配置"""
        self._save_configs()
        self.config_applied.emit()
        QMessageBox.information(self, "成功", "配置已应用")
    
    def _on_ok(self) -> None:
        """确定"""
        self._on_apply()
        self.accept()
    
    def _on_reset(self) -> None:
        """重置为默认"""
        reply = QMessageBox.question(
            self, "确认", "确定要重置所有配置为默认值吗？"
        )
        if reply == QMessageBox.StandardButton.Yes:
            self._config_manager.reset_to_default("app")
            self._load_configs()
    
    def _on_import(self) -> None:
        """导入配置"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "导入配置", "", "JSON 文件 (*.json);;所有文件 (*.*)"
        )
        if file_path:
            storage = self._config_manager.get_storage()
            if storage.import_config(Path(file_path), "app_config.json"):
                self._load_configs()
                QMessageBox.information(self, "成功", "配置已导入")
    
    def _on_export(self) -> None:
        """导出配置"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出配置", "", "JSON 文件 (*.json);;所有文件 (*.*)"
        )
        if file_path:
            storage = self._config_manager.get_storage()
            if storage.export_config("app_config.json", Path(file_path)):
                QMessageBox.information(self, "成功", "配置已导出")
    
    def _on_edit_shortcut(self) -> None:
        """编辑快捷键"""
        current_item = self._shortcuts_list.currentItem()
        if current_item:
            action_name = current_item.data(Qt.ItemDataRole.UserRole)
            # TODO: 实现快捷键编辑对话框
            QMessageBox.information(self, "提示", "快捷键编辑功能待实现")
    
    def _on_reset_shortcut(self) -> None:
        """重置快捷键"""
        current_item = self._shortcuts_list.currentItem()
        if current_item:
            action_name = current_item.data(Qt.ItemDataRole.UserRole)
            self._shortcuts_manager.reset_shortcut(action_name)
            self._load_shortcuts_list()
    
    def _on_reset_all_shortcuts(self) -> None:
        """重置所有快捷键"""
        reply = QMessageBox.question(
            self, "确认", "确定要重置所有快捷键为默认值吗？"
        )
        if reply == QMessageBox.StandardButton.Yes:
            self._shortcuts_manager.reset_all_shortcuts()
            self._load_shortcuts_list()

