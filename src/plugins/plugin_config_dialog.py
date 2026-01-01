"""
插件配置对话框
Plugin Config Dialog

插件管理界面
"""

from typing import Optional, Dict, Any
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QListWidget,
    QListWidgetItem, QPushButton, QLabel, QTextEdit,
    QCheckBox, QGroupBox, QTabWidget, QWidget,
    QMessageBox, QDialogButtonBox, QFileDialog
)
from PyQt6.QtCore import Qt

from .plugin_manager import PluginManager
from .base_plugin import PluginState

from src.utils.logger import get_logger

logger = get_logger(__name__)


class PluginConfigDialog(QDialog):
    """插件配置对话框"""
    
    def __init__(self, plugin_manager: PluginManager, parent=None):
        """
        初始化插件配置对话框
        
        Args:
            plugin_manager: 插件管理器
            parent: 父窗口
        """
        super().__init__(parent)
        
        self.setWindowTitle("插件管理")
        self.setMinimumSize(800, 600)
        
        self._plugin_manager = plugin_manager
        
        self._init_ui()
        self._refresh_plugin_list()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 工具栏
        toolbar_layout = QHBoxLayout()
        
        refresh_btn = QPushButton("刷新", self)
        refresh_btn.clicked.connect(self._refresh_plugin_list)
        toolbar_layout.addWidget(refresh_btn)
        
        install_btn = QPushButton("安装插件...", self)
        install_btn.clicked.connect(self._on_install_plugin)
        toolbar_layout.addWidget(install_btn)
        
        toolbar_layout.addStretch()
        
        layout.addLayout(toolbar_layout)
        
        # 主内容
        content_layout = QHBoxLayout()
        
        # 左侧：插件列表
        list_group = QGroupBox("已安装插件", self)
        list_layout = QVBoxLayout()
        
        self._plugin_list = QListWidget(self)
        self._plugin_list.setMaximumWidth(300)
        self._plugin_list.currentRowChanged.connect(self._on_plugin_selected)
        list_layout.addWidget(self._plugin_list)
        
        list_group.setLayout(list_layout)
        content_layout.addWidget(list_group)
        
        # 右侧：插件详情
        detail_tabs = QTabWidget(self)
        
        # 信息标签页
        info_tab = self._create_info_tab()
        detail_tabs.addTab(info_tab, "信息")
        
        # 配置标签页
        config_tab = self._create_config_tab()
        detail_tabs.addTab(config_tab, "配置")
        
        content_layout.addWidget(detail_tabs)
        layout.addLayout(content_layout)
        
        # 按钮
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Apply |
            QDialogButtonBox.StandardButton.Close,
            self
        )
        
        self._apply_btn = button_box.button(QDialogButtonBox.StandardButton.Apply)
        self._apply_btn.clicked.connect(self._on_apply)
        
        button_box.button(QDialogButtonBox.StandardButton.Ok).clicked.connect(self._on_ok)
        button_box.button(QDialogButtonBox.StandardButton.Close).clicked.connect(self.reject)
        
        layout.addWidget(button_box)
    
    def _create_info_tab(self) -> QWidget:
        """创建信息标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 基本信息
        info_text = QTextEdit(self)
        info_text.setReadOnly(True)
        layout.addWidget(info_text)
        self._info_text = info_text
        
        # 操作按钮
        btn_layout = QHBoxLayout()
        
        self._enable_btn = QPushButton("启用", self)
        self._enable_btn.clicked.connect(self._on_enable_plugin)
        btn_layout.addWidget(self._enable_btn)
        
        self._disable_btn = QPushButton("停用", self)
        self._disable_btn.clicked.connect(self._on_disable_plugin)
        btn_layout.addWidget(self._disable_btn)
        
        self._reload_btn = QPushButton("重新加载", self)
        self._reload_btn.clicked.connect(self._on_reload_plugin)
        btn_layout.addWidget(self._reload_btn)
        
        self._uninstall_btn = QPushButton("卸载", self)
        self._uninstall_btn.clicked.connect(self._on_uninstall_plugin)
        btn_layout.addWidget(self._uninstall_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        return widget
    
    def _create_config_tab(self) -> QWidget:
        """创建配置标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        config_text = QTextEdit(self)
        config_text.setPlaceholderText("插件配置（JSON 格式）")
        layout.addWidget(config_text)
        self._config_text = config_text
        
        return widget
    
    def _refresh_plugin_list(self) -> None:
        """刷新插件列表"""
        self._plugin_list.clear()
        
        # 发现新插件
        self._plugin_manager.discover_plugins()
        
        # 列出所有插件
        available = self._plugin_manager.get_available_plugins()
        loaded = set(self._plugin_manager.get_all_plugins())
        
        for plugin_name in sorted(available):
            item = QListWidgetItem(plugin_name)
            
            # 状态图标
            if plugin_name in loaded:
                state = self._plugin_manager.get_plugin(plugin_name).state
                if state == PluginState.ACTIVATED:
                    item.setCheckState(Qt.CheckState.Checked)
                else:
                    item.setCheckState(Qt.CheckState.Unchecked)
            
            self._plugin_list.addItem(item)
    
    def _on_plugin_selected(self, row: int) -> None:
        """插件选择"""
        item = self._plugin_list.item(row)
        if not item:
            return
        
        plugin_name = item.text()
        metadata = self._plugin_manager.get_plugin_metadata(plugin_name)
        
        if metadata:
            # 显示信息
            info_html = f"""
            <h3>{metadata.name}</h3>
            <p><b>版本:</b> {metadata.version}</p>
            <p><b>作者:</b> {metadata.author}</p>
            <p><b>描述:</b> {metadata.description}</p>
            <p><b>依赖:</b> {', '.join(metadata.dependencies) if metadata.dependencies else '无'}</p>
            <p><b>许可证:</b> {metadata.license}</p>
            """
            self._info_text.setHtml(info_html)
            
            # 加载配置
            config = self._plugin_manager.get_plugin_config(plugin_name)
            import json
            self._config_text.setPlainText(json.dumps(config, indent=2, ensure_ascii=False))
    
    def _on_enable_plugin(self) -> None:
        """启用插件"""
        current_item = self._plugin_list.currentItem()
        if current_item:
            plugin_name = current_item.text()
            if self._plugin_manager.activate_plugin(plugin_name):
                current_item.setCheckState(Qt.CheckState.Checked)
                QMessageBox.information(self, "成功", f"插件 {plugin_name} 已启用")
            else:
                QMessageBox.warning(self, "失败", f"无法启用插件 {plugin_name}")
    
    def _on_disable_plugin(self) -> None:
        """停用插件"""
        current_item = self._plugin_list.currentItem()
        if current_item:
            plugin_name = current_item.text()
            if self._plugin_manager.deactivate_plugin(plugin_name):
                current_item.setCheckState(Qt.CheckState.Unchecked)
                QMessageBox.information(self, "成功", f"插件 {plugin_name} 已停用")
    
    def _on_reload_plugin(self) -> None:
        """重新加载插件"""
        current_item = self._plugin_list.currentItem()
        if current_item:
            plugin_name = current_item.text()
            if self._plugin_manager.reload_plugin(plugin_name):
                QMessageBox.information(self, "成功", f"插件 {plugin_name} 已重新加载")
                self._refresh_plugin_list()
    
    def _on_uninstall_plugin(self) -> None:
        """卸载插件"""
        current_item = self._plugin_list.currentItem()
        if current_item:
            plugin_name = current_item.text()
            reply = QMessageBox.question(
                self, "确认卸载", f"确定要卸载插件 '{plugin_name}' 吗？"
            )
            if reply == QMessageBox.StandardButton.Yes:
                if self._plugin_manager.unload_plugin(plugin_name):
                    QMessageBox.information(self, "成功", f"插件 {plugin_name} 已卸载")
                    self._refresh_plugin_list()
    
    def _on_install_plugin(self) -> None:
        """安装插件"""
        plugin_dir = QFileDialog.getExistingDirectory(self, "选择插件目录")
        if plugin_dir:
            # TODO: 实现插件安装逻辑
            QMessageBox.information(self, "提示", "插件安装功能待实现")
    
    def _on_apply(self) -> None:
        """应用配置"""
        current_item = self._plugin_list.currentItem()
        if current_item:
            plugin_name = current_item.text()
            config_text = self._config_text.toPlainText()
            
            try:
                import json
                config = json.loads(config_text)
                self._plugin_manager.set_plugin_config(plugin_name, config)
                QMessageBox.information(self, "成功", "配置已保存")
            except json.JSONDecodeError as e:
                QMessageBox.warning(self, "错误", f"配置格式错误: {e}")
    
    def _on_ok(self) -> None:
        """确定"""
        self._on_apply()
        self.accept()

