"""
主窗口
Main Window

应用程序的主窗口界面
"""

from pathlib import Path
from typing import Optional

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QMenuBar, QMenu, QToolBar, QStatusBar,
    QDockWidget, QTabWidget, QSplitter,
    QFileDialog, QMessageBox, QLabel,
)
from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtGui import QAction, QIcon, QKeySequence

from src.utils.logger import get_logger, LoggerMixin
from src.utils.config import ConfigManager
from src.plugins.plugin_manager import PluginManager
from src.core import DataEngine, RenderEngine, ComputeEngine

from .components.canvas_widget import CanvasWidget
from .components.data_panel import DataPanel
from .components.property_panel import PropertyPanel
from .components.toolbar import MainToolBar

logger = get_logger(__name__)


class MainWindow(QMainWindow, LoggerMixin):
    """
    应用程序主窗口
    
    实现主界面布局、菜单栏、工具栏和状态栏
    """
    
    # 信号定义
    file_opened = pyqtSignal(str)  # 文件打开信号
    file_saved = pyqtSignal(str)   # 文件保存信号
    
    def __init__(
        self, 
        config_manager: ConfigManager,
        plugin_manager: PluginManager,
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
        
        # 初始化核心引擎
        self._data_engine = DataEngine()
        self._render_engine = RenderEngine()
        self._compute_engine = ComputeEngine()
        
        # 当前项目路径
        self._current_file: Optional[Path] = None
        self._is_modified = False
        
        # 初始化 UI
        self._init_ui()
        self._init_menus()
        self._init_toolbars()
        self._init_docks()
        self._init_statusbar()
        self._init_connections()
        
        # 恢复窗口状态
        self._restore_state()
        
        self.logger.info("主窗口初始化完成")
        
    def _init_ui(self) -> None:
        """初始化基本 UI"""
        self.setWindowTitle("SciVis Pro - 专业科研绘图软件")
        self.setMinimumSize(1200, 800)
        
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 创建分割器
        self._splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(self._splitter)
        
        # 创建画布区域（中央）
        self._canvas_tabs = QTabWidget()
        self._canvas_tabs.setTabsClosable(True)
        self._canvas_tabs.setMovable(True)
        self._canvas_tabs.tabCloseRequested.connect(self._on_tab_close)
        
        self._splitter.addWidget(self._canvas_tabs)
        
        # 添加默认画布
        self._add_new_canvas("未命名")
        
    def _init_menus(self) -> None:
        """初始化菜单栏"""
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu("文件(&F)")
        
        new_action = QAction("新建(&N)", self)
        new_action.setShortcut(QKeySequence.StandardKey.New)
        new_action.triggered.connect(self._on_new_file)
        file_menu.addAction(new_action)
        
        open_action = QAction("打开(&O)...", self)
        open_action.setShortcut(QKeySequence.StandardKey.Open)
        open_action.triggered.connect(self._on_open_file)
        file_menu.addAction(open_action)
        
        file_menu.addSeparator()
        
        save_action = QAction("保存(&S)", self)
        save_action.setShortcut(QKeySequence.StandardKey.Save)
        save_action.triggered.connect(self._on_save_file)
        file_menu.addAction(save_action)
        
        save_as_action = QAction("另存为(&A)...", self)
        save_as_action.setShortcut(QKeySequence("Ctrl+Shift+S"))
        save_as_action.triggered.connect(self._on_save_as)
        file_menu.addAction(save_as_action)
        
        file_menu.addSeparator()
        
        # 导入子菜单
        import_menu = file_menu.addMenu("导入(&I)")
        import_data_action = QAction("导入数据...", self)
        import_data_action.triggered.connect(self._on_import_data)
        import_menu.addAction(import_data_action)
        
        import_image_action = QAction("导入图像...", self)
        import_image_action.triggered.connect(self._on_import_image)
        import_menu.addAction(import_image_action)
        
        # 导出子菜单
        export_menu = file_menu.addMenu("导出(&E)")
        export_png_action = QAction("导出为 PNG...", self)
        export_png_action.triggered.connect(lambda: self._on_export("png"))
        export_menu.addAction(export_png_action)
        
        export_svg_action = QAction("导出为 SVG...", self)
        export_svg_action.triggered.connect(lambda: self._on_export("svg"))
        export_menu.addAction(export_svg_action)
        
        export_pdf_action = QAction("导出为 PDF...", self)
        export_pdf_action.triggered.connect(lambda: self._on_export("pdf"))
        export_menu.addAction(export_pdf_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("退出(&X)", self)
        exit_action.setShortcut(QKeySequence.StandardKey.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 编辑菜单
        edit_menu = menubar.addMenu("编辑(&E)")
        
        undo_action = QAction("撤销(&U)", self)
        undo_action.setShortcut(QKeySequence.StandardKey.Undo)
        edit_menu.addAction(undo_action)
        
        redo_action = QAction("重做(&R)", self)
        redo_action.setShortcut(QKeySequence.StandardKey.Redo)
        edit_menu.addAction(redo_action)
        
        edit_menu.addSeparator()
        
        cut_action = QAction("剪切(&T)", self)
        cut_action.setShortcut(QKeySequence.StandardKey.Cut)
        edit_menu.addAction(cut_action)
        
        copy_action = QAction("复制(&C)", self)
        copy_action.setShortcut(QKeySequence.StandardKey.Copy)
        edit_menu.addAction(copy_action)
        
        paste_action = QAction("粘贴(&P)", self)
        paste_action.setShortcut(QKeySequence.StandardKey.Paste)
        edit_menu.addAction(paste_action)
        
        # 视图菜单
        view_menu = menubar.addMenu("视图(&V)")
        self._view_menu = view_menu
        
        # 图表菜单
        chart_menu = menubar.addMenu("图表(&C)")
        
        line_chart_action = QAction("折线图", self)
        chart_menu.addAction(line_chart_action)
        
        scatter_chart_action = QAction("散点图", self)
        chart_menu.addAction(scatter_chart_action)
        
        bar_chart_action = QAction("柱状图", self)
        chart_menu.addAction(bar_chart_action)
        
        chart_menu.addSeparator()
        
        heatmap_action = QAction("热力图", self)
        chart_menu.addAction(heatmap_action)
        
        contour_action = QAction("等高线图", self)
        chart_menu.addAction(contour_action)
        
        # 工具菜单
        tools_menu = menubar.addMenu("工具(&T)")
        
        settings_action = QAction("设置(&S)...", self)
        tools_menu.addAction(settings_action)
        
        # 插件菜单
        plugins_menu = menubar.addMenu("插件(&P)")
        
        manage_plugins_action = QAction("管理插件...", self)
        plugins_menu.addAction(manage_plugins_action)
        
        # 帮助菜单
        help_menu = menubar.addMenu("帮助(&H)")
        
        docs_action = QAction("文档(&D)", self)
        docs_action.setShortcut(QKeySequence.StandardKey.HelpContents)
        help_menu.addAction(docs_action)
        
        help_menu.addSeparator()
        
        about_action = QAction("关于(&A)", self)
        about_action.triggered.connect(self._on_about)
        help_menu.addAction(about_action)
        
    def _init_toolbars(self) -> None:
        """初始化工具栏"""
        # 主工具栏
        self._main_toolbar = MainToolBar(self)
        self.addToolBar(self._main_toolbar)
        
    def _init_docks(self) -> None:
        """初始化停靠窗口"""
        # 数据面板（左侧）
        self._data_dock = QDockWidget("数据", self)
        self._data_dock.setAllowedAreas(
            Qt.DockWidgetArea.LeftDockWidgetArea | 
            Qt.DockWidgetArea.RightDockWidgetArea
        )
        self._data_panel = DataPanel(self._data_engine)
        self._data_dock.setWidget(self._data_panel)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self._data_dock)
        
        # 属性面板（右侧）
        self._property_dock = QDockWidget("属性", self)
        self._property_dock.setAllowedAreas(
            Qt.DockWidgetArea.LeftDockWidgetArea | 
            Qt.DockWidgetArea.RightDockWidgetArea
        )
        self._property_panel = PropertyPanel()
        self._property_dock.setWidget(self._property_panel)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self._property_dock)
        
        # 添加到视图菜单
        self._view_menu.addAction(self._data_dock.toggleViewAction())
        self._view_menu.addAction(self._property_dock.toggleViewAction())
        
    def _init_statusbar(self) -> None:
        """初始化状态栏"""
        self._statusbar = QStatusBar()
        self.setStatusBar(self._statusbar)
        
        # 状态标签
        self._status_label = QLabel("就绪")
        self._statusbar.addWidget(self._status_label)
        
        # 坐标标签
        self._coord_label = QLabel("")
        self._statusbar.addPermanentWidget(self._coord_label)
        
        # 缩放标签
        self._zoom_label = QLabel("100%")
        self._statusbar.addPermanentWidget(self._zoom_label)
        
    def _init_connections(self) -> None:
        """初始化信号连接"""
        pass
        
    def _restore_state(self) -> None:
        """恢复窗口状态"""
        config = self._config_manager.config
        
        # 恢复窗口大小和位置
        self.resize(config.window.width, config.window.height)
        
        if config.window.x is not None and config.window.y is not None:
            self.move(config.window.x, config.window.y)
            
        if config.window.maximized:
            self.showMaximized()
            
    def _save_state(self) -> None:
        """保存窗口状态"""
        config = self._config_manager.config
        
        if not self.isMaximized():
            config.window.width = self.width()
            config.window.height = self.height()
            config.window.x = self.x()
            config.window.y = self.y()
            
        config.window.maximized = self.isMaximized()
        
    def _add_new_canvas(self, name: str) -> CanvasWidget:
        """添加新画布"""
        canvas = CanvasWidget(self._render_engine)
        self._canvas_tabs.addTab(canvas, name)
        self._canvas_tabs.setCurrentWidget(canvas)
        return canvas
        
    def _on_tab_close(self, index: int) -> None:
        """关闭标签页"""
        if self._canvas_tabs.count() > 1:
            self._canvas_tabs.removeTab(index)
            
    # 文件操作
    
    def _on_new_file(self) -> None:
        """新建文件"""
        self._add_new_canvas("未命名")
        self.logger.info("创建新文件")
        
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
            self.file_opened.emit(file_path)
            self._update_title()
            self.logger.info(f"打开文件: {file_path}")
            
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
        self._set_status(f"已保存: {file_path.name}")
        self.logger.info(f"保存文件: {file_path}")
        
    def _on_import_data(self) -> None:
        """导入数据"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "导入数据",
            "",
            "CSV 文件 (*.csv);;Excel 文件 (*.xlsx *.xls);;HDF5 文件 (*.h5 *.hdf5);;所有文件 (*.*)"
        )
        
        if file_path:
            try:
                name = self._data_engine.load_file(file_path)
                self._data_panel.refresh()
                self._set_status(f"已导入数据: {name}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"导入失败: {e}")
                self.logger.error(f"导入数据失败: {e}")
                
    def _on_import_image(self) -> None:
        """导入图像"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "导入图像",
            "",
            "图像文件 (*.png *.jpg *.jpeg *.tiff *.bmp);;所有文件 (*.*)"
        )
        
        if file_path:
            self._set_status(f"已导入图像: {Path(file_path).name}")
            
    def _on_export(self, format: str) -> None:
        """导出图表"""
        filter_map = {
            "png": "PNG 图像 (*.png)",
            "svg": "SVG 矢量图 (*.svg)",
            "pdf": "PDF 文档 (*.pdf)",
        }
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "导出图表",
            "",
            filter_map.get(format, "所有文件 (*.*)")
        )
        
        if file_path:
            self._set_status(f"已导出: {Path(file_path).name}")
            
    def _on_about(self) -> None:
        """关于对话框"""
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
        
    def _set_status(self, message: str, timeout: int = 5000) -> None:
        """设置状态栏消息"""
        self._statusbar.showMessage(message, timeout)
        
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
                
        self._save_state()
        self.logger.info("主窗口关闭")
        event.accept()

