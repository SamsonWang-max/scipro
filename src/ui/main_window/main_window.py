"""
主窗口
Main Window

应用程序的主窗口，整合所有组件
"""

from pathlib import Path
from typing import Optional

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QMessageBox, QFileDialog, QApplication
)
from PyQt6.QtCore import Qt, pyqtSignal, QSettings
from PyQt6.QtGui import QIcon

from src.utils.logger import get_logger, LoggerMixin
from src.utils.config import ConfigManager
from src.plugins.plugin_manager import PluginManager

from .menu_bar import MenuBar
from .toolbar import Toolbar, FormatToolbar, DrawToolbar
from .status_bar import StatusBar
from .dock_panels import (
    ProjectPanel, PropertyPanel, LayerPanel,
    TemplatePanel, StylePanel, HistoryPanel
)
from .dock_panels.base_panel import BaseDockWidget
from .canvas_area import CanvasTabWidget
from .utils import WindowStateManager
from .theme import ThemeManager
from .shortcuts import ShortcutManager

logger = get_logger(__name__)


class MainWindow(QMainWindow, LoggerMixin):
    """主窗口"""
    
    # 信号
    file_opened = pyqtSignal(str)
    file_saved = pyqtSignal(str)
    
    def __init__(
        self,
        config_manager: Optional[ConfigManager] = None,
        plugin_manager: Optional[PluginManager] = None,
        parent: Optional[QWidget] = None
    ):
        """
        初始化主窗口
        
        Args:
            config_manager: 配置管理器
            plugin_manager: 插件管理器
            parent: 父窗口
        """
        super().__init__(parent)
        
        self._config_manager = config_manager
        self._plugin_manager = plugin_manager
        
        # 当前文件
        self._current_file: Optional[Path] = None
        self._is_modified = False
        
        # 管理器
        self._window_state_manager = WindowStateManager()
        self._theme_manager = ThemeManager()
        self._shortcut_manager = ShortcutManager(self)
        
        # 初始化 UI
        self._init_ui()
        self._init_menu_bar()
        self._init_toolbars()
        self._init_status_bar()
        self._init_dock_panels()
        self._init_canvas_area()
        self._init_connections()
        
        # 应用主题
        app = QApplication.instance()
        if app:
            self._theme_manager.set_theme("light", app)  # 或从配置加载
        
        # 恢复窗口状态
        self._window_state_manager.restore_window_state(self)
        
        # 添加默认画布
        if self._canvas_tabs.count() == 0:
            from src.ui.components.canvas_widget import CanvasWidget
            from src.core.render_engine import RenderEngine
            render_engine = RenderEngine()  # TODO: 从配置获取
            canvas = CanvasWidget(render_engine)
            self._canvas_tabs.add_canvas(canvas, "未命名")
        
        self.logger.info("主窗口初始化完成")
    
    def _init_ui(self) -> None:
        """初始化基本 UI"""
        self.setWindowTitle("SciVis Pro - 专业科研绘图软件")
        self.setMinimumSize(1200, 800)
        
        # 高 DPI 支持
        self.setAttribute(Qt.WidgetAttribute.WA_AcceptTouchEvents, False)
    
    def _init_menu_bar(self) -> None:
        """初始化菜单栏"""
        self._menu_bar = MenuBar(self)
        self.setMenuBar(self._menu_bar)
    
    def _init_toolbars(self) -> None:
        """初始化工具栏"""
        from PyQt6.QtGui import QKeySequence
        
        # 主工具栏
        self._main_toolbar = Toolbar("主工具栏", self)
        self._main_toolbar.add_action("new", "新建", shortcut=QKeySequence.StandardKey.New)
        self._main_toolbar.add_action("open", "打开", shortcut=QKeySequence.StandardKey.Open)
        self._main_toolbar.add_action("save", "保存", shortcut=QKeySequence.StandardKey.Save)
        self._main_toolbar.add_separator()
        self._main_toolbar.add_action("undo", "撤销", shortcut=QKeySequence.StandardKey.Undo)
        self._main_toolbar.add_action("redo", "重做", shortcut=QKeySequence.StandardKey.Redo)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, self._main_toolbar)
        
        # 格式工具栏
        self._format_toolbar = FormatToolbar(self)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, self._format_toolbar)
        
        # 绘图工具栏
        self._draw_toolbar = DrawToolbar(self)
        self.addToolBar(Qt.ToolBarArea.LeftToolBarArea, self._draw_toolbar)
    
    def _init_status_bar(self) -> None:
        """初始化状态栏"""
        self._status_bar = StatusBar(self)
        self.setStatusBar(self._status_bar)
    
    def _init_dock_panels(self) -> None:
        """初始化停靠面板"""
        # 项目面板
        project_panel = ProjectPanel(self)
        self._project_dock = BaseDockWidget("项目", project_panel, self)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self._project_dock)
        self._menu_bar.add_panel_toggle_action("项目面板", self._project_dock)
        
        # 属性面板
        property_panel = PropertyPanel(self)
        self._property_dock = BaseDockWidget("属性", property_panel, self)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self._property_dock)
        self._menu_bar.add_panel_toggle_action("属性面板", self._property_dock)
        
        # 图层面板
        layer_panel = LayerPanel(self)
        self._layer_dock = BaseDockWidget("图层", layer_panel, self)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self._layer_dock)
        self._menu_bar.add_panel_toggle_action("图层面板", self._layer_dock)
        
        # 模板面板
        template_panel = TemplatePanel(self)
        self._template_dock = BaseDockWidget("模板", template_panel, self)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self._template_dock)
        self._menu_bar.add_panel_toggle_action("模板面板", self._template_dock)
        
        # 样式面板
        style_panel = StylePanel(self)
        self._style_dock = BaseDockWidget("样式", style_panel, self)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self._style_dock)
        self._menu_bar.add_panel_toggle_action("样式面板", self._style_dock)
        
        # 历史面板
        history_panel = HistoryPanel(self)
        self._history_dock = BaseDockWidget("历史", history_panel, self)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self._history_dock)
        self._menu_bar.add_panel_toggle_action("历史面板", self._history_dock)
        
        # 默认隐藏一些面板
        self._template_dock.setVisible(False)
        self._history_dock.setVisible(False)
    
    def _init_canvas_area(self) -> None:
        """初始化画布区域"""
        self._canvas_tabs = CanvasTabWidget(self)
        self.setCentralWidget(self._canvas_tabs)
    
    def _init_connections(self) -> None:
        """初始化信号连接"""
        # 菜单栏信号
        self._menu_bar.new_file.connect(self._on_new_file)
        self._menu_bar.open_file.connect(self._on_open_file)
        self._menu_bar.save_file.connect(self._on_save_file)
        self._menu_bar.save_as_file.connect(self._on_save_as)
        self._menu_bar.export_requested.connect(self._on_export)
        self._menu_bar.quit_requested.connect(self.close)
        
        self._menu_bar.undo.connect(self._on_undo)
        self._menu_bar.redo.connect(self._on_redo)
        
        self._menu_bar.zoom_in.connect(self._on_zoom_in)
        self._menu_bar.zoom_out.connect(self._on_zoom_out)
        self._menu_bar.zoom_fit.connect(self._on_zoom_fit)
        self._menu_bar.zoom_100.connect(self._on_zoom_100)
        self._menu_bar.fullscreen_toggled.connect(self._on_fullscreen)
        
        self._menu_bar.insert_image.connect(self._on_insert_image)
        self._menu_bar.insert_chart.connect(self._on_insert_chart)
        self._menu_bar.insert_text.connect(self._on_insert_text)
        
        self._menu_bar.settings.connect(self._on_settings)
        self._menu_bar.about.connect(self._on_about)
        
        # 工具栏信号
        self._main_toolbar.action_triggered.connect(self._on_toolbar_action)
        self._draw_toolbar.tool_selected.connect(self._on_tool_selected)
        
        # 画布信号
        self._canvas_tabs.current_canvas_changed.connect(self._on_canvas_changed)
        
        # 快捷键
        self._shortcut_manager.register_shortcut("file.new", self._on_new_file)
        self._shortcut_manager.register_shortcut("file.open", self._on_open_file)
        self._shortcut_manager.register_shortcut("file.save", self._on_save_file)
    
    # ==================== 文件操作 ====================
    
    def _on_new_file(self) -> None:
        """新建文件"""
        from src.ui.components.canvas_widget import CanvasWidget
        from src.core.render_engine import RenderEngine
        render_engine = RenderEngine()  # TODO: 从配置获取
        canvas = CanvasWidget(render_engine)
        self._canvas_tabs.add_canvas(canvas, "未命名")
        self._status_bar.set_message("新建文件")
    
    def _on_open_file(self) -> None:
        """打开文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "打开文件",
            "",
            "SciVis 项目 (*.svp);;所有文件 (*.*)"
        )
        
        if file_path:
            self._current_file = Path(file_path)
            self._menu_bar.add_recent_file(file_path)
            self.file_opened.emit(file_path)
            self._update_title()
            self._status_bar.set_message(f"已打开: {Path(file_path).name}")
    
    def _on_save_file(self) -> None:
        """保存文件"""
        if self._current_file:
            self._save_to_file(self._current_file)
        else:
            self._on_save_as()
    
    def _on_save_as(self) -> None:
        """另存为"""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "保存文件",
            "",
            "SciVis 项目 (*.svp);;所有文件 (*.*)"
        )
        
        if file_path:
            self._current_file = Path(file_path)
            self._save_to_file(self._current_file)
    
    def _save_to_file(self, file_path: Path) -> None:
        """保存到文件"""
        # TODO: 实现保存逻辑
        self._is_modified = False
        self.file_saved.emit(str(file_path))
        self._update_title()
        self._status_bar.set_message(f"已保存: {file_path.name}")
    
    def _on_export(self, format: str) -> None:
        """导出"""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "导出",
            "",
            f"{format.upper()} 文件 (*.{format})"
        )
        
        if file_path:
            # TODO: 实现导出逻辑
            self._status_bar.set_message(f"已导出: {Path(file_path).name}")
    
    # ==================== 编辑操作 ====================
    
    def _on_undo(self) -> None:
        """撤销"""
        # TODO: 实现撤销逻辑
        pass
    
    def _on_redo(self) -> None:
        """重做"""
        # TODO: 实现重做逻辑
        pass
    
    # ==================== 视图操作 ====================
    
    def _on_zoom_in(self) -> None:
        """放大"""
        canvas = self._canvas_tabs.get_current_canvas()
        if canvas:
            # TODO: 实现缩放
            pass
    
    def _on_zoom_out(self) -> None:
        """缩小"""
        canvas = self._canvas_tabs.get_current_canvas()
        if canvas:
            # TODO: 实现缩放
            pass
    
    def _on_zoom_fit(self) -> None:
        """适应窗口"""
        canvas = self._canvas_tabs.get_current_canvas()
        if canvas:
            # TODO: 实现适应窗口
            pass
    
    def _on_zoom_100(self) -> None:
        """100% 缩放"""
        canvas = self._canvas_tabs.get_current_canvas()
        if canvas:
            # TODO: 实现缩放
            pass
    
    def _on_fullscreen(self) -> None:
        """全屏"""
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()
    
    # ==================== 插入操作 ====================
    
    def _on_insert_image(self) -> None:
        """插入图像"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "插入图像",
            "",
            "图像文件 (*.png *.jpg *.jpeg *.tiff *.bmp);;所有文件 (*.*)"
        )
        
        if file_path:
            # TODO: 实现插入图像逻辑
            self._status_bar.set_message(f"已插入图像: {Path(file_path).name}")
    
    def _on_insert_chart(self) -> None:
        """插入图表"""
        # TODO: 打开图表选择对话框
        pass
    
    def _on_insert_text(self) -> None:
        """插入文本"""
        # TODO: 实现插入文本逻辑
        pass
    
    # ==================== 工具栏操作 ====================
    
    def _on_toolbar_action(self, action_name: str) -> None:
        """工具栏动作"""
        if action_name == "new":
            self._on_new_file()
        elif action_name == "open":
            self._on_open_file()
        elif action_name == "save":
            self._on_save_file()
        elif action_name == "undo":
            self._on_undo()
        elif action_name == "redo":
            self._on_redo()
    
    def _on_tool_selected(self, tool_name: str) -> None:
        """工具选择"""
        self._status_bar.set_tool(tool_name)
    
    def _on_canvas_changed(self, canvas: QWidget) -> None:
        """画布切换"""
        pass
    
    # ==================== 其他操作 ====================
    
    def _on_settings(self) -> None:
        """设置"""
        # TODO: 打开设置对话框
        pass
    
    def _on_about(self) -> None:
        """关于"""
        QMessageBox.about(
            self,
            "关于 SciVis Pro",
            "<h2>SciVis Pro</h2>"
            "<p>版本 1.0.0</p>"
            "<p>专业科研绘图软件</p>"
            "<p>© 2024 SciVis Team</p>"
        )
    
    def _update_title(self) -> None:
        """更新窗口标题"""
        title = "SciVis Pro"
        
        if self._current_file:
            title = f"{self._current_file.name} - {title}"
        
        if self._is_modified:
            title = f"* {title}"
        
        self.setWindowTitle(title)
    
    def closeEvent(self, event) -> None:
        """关闭事件"""
        if self._is_modified:
            reply = QMessageBox.question(
                self,
                "确认退出",
                "有未保存的更改，确定要退出吗？",
                QMessageBox.StandardButton.Save |
                QMessageBox.StandardButton.Discard |
                QMessageBox.StandardButton.Cancel
            )
            
            if reply == QMessageBox.StandardButton.Save:
                self._on_save_file()
            elif reply == QMessageBox.StandardButton.Cancel:
                event.ignore()
                return
        
        # 保存窗口状态
        self._window_state_manager.save_window_state(self)
        
        self.logger.info("主窗口关闭")
        event.accept()

