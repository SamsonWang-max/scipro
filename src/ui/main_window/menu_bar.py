"""
菜单栏
Menu Bar

实现应用程序菜单栏
"""

from typing import Optional, List
from PyQt6.QtWidgets import QMenuBar, QMenu
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QKeySequence, QIcon, QAction

from src.utils.logger import get_logger

logger = get_logger(__name__)


class MenuBar(QMenuBar):
    """菜单栏"""
    
    # 信号
    new_file = pyqtSignal()
    open_file = pyqtSignal()
    save_file = pyqtSignal()
    save_as_file = pyqtSignal()
    export_requested = pyqtSignal(str)  # format
    recent_file_selected = pyqtSignal(str)  # file path
    quit_requested = pyqtSignal()
    
    undo = pyqtSignal()
    redo = pyqtSignal()
    cut = pyqtSignal()
    copy = pyqtSignal()
    paste = pyqtSignal()
    delete = pyqtSignal()
    select_all = pyqtSignal()
    
    zoom_in = pyqtSignal()
    zoom_out = pyqtSignal()
    zoom_fit = pyqtSignal()
    zoom_100 = pyqtSignal()
    panel_toggled = pyqtSignal(str)  # panel name
    fullscreen_toggled = pyqtSignal()
    
    insert_image = pyqtSignal()
    insert_chart = pyqtSignal()
    insert_text = pyqtSignal()
    insert_shape = pyqtSignal()
    insert_arrow = pyqtSignal()
    
    format_style = pyqtSignal()
    format_theme = pyqtSignal()
    format_align = pyqtSignal()
    format_arrange = pyqtSignal()
    
    batch_process = pyqtSignal()
    run_script = pyqtSignal()
    settings = pyqtSignal()
    
    documentation = pyqtSignal()
    shortcuts_help = pyqtSignal()
    about = pyqtSignal()
    
    def __init__(self, parent=None):
        """初始化菜单栏"""
        super().__init__(parent)
        self._recent_files: List[str] = []
        self._max_recent_files = 10
        
        self._init_menus()
    
    def _init_menus(self) -> None:
        """初始化所有菜单"""
        # 文件菜单
        self._file_menu = self._create_file_menu()
        self.addMenu(self._file_menu)
        
        # 编辑菜单
        self._edit_menu = self._create_edit_menu()
        self.addMenu(self._edit_menu)
        
        # 视图菜单
        self._view_menu = self._create_view_menu()
        self.addMenu(self._view_menu)
        
        # 插入菜单
        self._insert_menu = self._create_insert_menu()
        self.addMenu(self._insert_menu)
        
        # 格式菜单
        self._format_menu = self._create_format_menu()
        self.addMenu(self._format_menu)
        
        # 工具菜单
        self._tools_menu = self._create_tools_menu()
        self.addMenu(self._tools_menu)
        
        # 帮助菜单
        self._help_menu = self._create_help_menu()
        self.addMenu(self._help_menu)
    
    def _create_file_menu(self) -> QMenu:
        """创建文件菜单"""
        menu = QMenu("文件(&F)", self)
        
        # 新建
        action = menu.addAction("新建(&N)", self.new_file.emit)
        action.setShortcut(QKeySequence.StandardKey.New)
        action.setIcon(QIcon.fromTheme("document-new"))
        
        # 打开
        action = menu.addAction("打开(&O)...", self.open_file.emit)
        action.setShortcut(QKeySequence.StandardKey.Open)
        action.setIcon(QIcon.fromTheme("document-open"))
        
        menu.addSeparator()
        
        # 保存
        action = menu.addAction("保存(&S)", self.save_file.emit)
        action.setShortcut(QKeySequence.StandardKey.Save)
        action.setIcon(QIcon.fromTheme("document-save"))
        
        # 另存为
        action = menu.addAction("另存为(&A)...", self.save_as_file.emit)
        action.setShortcut(QKeySequence("Ctrl+Shift+S"))
        action.setIcon(QIcon.fromTheme("document-save-as"))
        
        menu.addSeparator()
        
        # 导出
        export_menu = menu.addMenu("导出(&E)")
        export_menu.addAction("PNG...", lambda: self.export_requested.emit("png"))
        export_menu.addAction("SVG...", lambda: self.export_requested.emit("svg"))
        export_menu.addAction("PDF...", lambda: self.export_requested.emit("pdf"))
        export_menu.addAction("TIFF...", lambda: self.export_requested.emit("tiff"))
        
        menu.addSeparator()
        
        # 最近文件
        self._recent_files_menu = menu.addMenu("最近文件(&R)")
        self._update_recent_files_menu()
        
        menu.addSeparator()
        
        # 退出
        action = menu.addAction("退出(&X)", self.quit_requested.emit)
        action.setShortcut(QKeySequence.StandardKey.Quit)
        
        return menu
    
    def _create_edit_menu(self) -> QMenu:
        """创建编辑菜单"""
        menu = QMenu("编辑(&E)", self)
        
        # 撤销
        action = menu.addAction("撤销(&U)", self.undo.emit)
        action.setShortcut(QKeySequence.StandardKey.Undo)
        
        # 重做
        action = menu.addAction("重做(&R)", self.redo.emit)
        action.setShortcut(QKeySequence.StandardKey.Redo)
        
        menu.addSeparator()
        
        # 剪切
        action = menu.addAction("剪切(&T)", self.cut.emit)
        action.setShortcut(QKeySequence.StandardKey.Cut)
        
        # 复制
        action = menu.addAction("复制(&C)", self.copy.emit)
        action.setShortcut(QKeySequence.StandardKey.Copy)
        
        # 粘贴
        action = menu.addAction("粘贴(&P)", self.paste.emit)
        action.setShortcut(QKeySequence.StandardKey.Paste)
        
        menu.addSeparator()
        
        # 删除
        action = menu.addAction("删除(&D)", self.delete.emit)
        action.setShortcut(QKeySequence.StandardKey.Delete)
        
        menu.addSeparator()
        
        # 全选
        action = menu.addAction("全选(&A)", self.select_all.emit)
        action.setShortcut(QKeySequence.StandardKey.SelectAll)
        
        return menu
    
    def _create_view_menu(self) -> QMenu:
        """创建视图菜单"""
        menu = QMenu("视图(&V)", self)
        
        # 缩放
        zoom_menu = menu.addMenu("缩放(&Z)")
        action = zoom_menu.addAction("放大(&I)", self.zoom_in.emit)
        action.setShortcut(QKeySequence.StandardKey.ZoomIn)
        action = zoom_menu.addAction("缩小(&O)", self.zoom_out.emit)
        action.setShortcut(QKeySequence.StandardKey.ZoomOut)
        zoom_menu.addSeparator()
        action = zoom_menu.addAction("适应窗口(&F)", self.zoom_fit.emit)
        action.setShortcut(QKeySequence("Ctrl+0"))
        action = zoom_menu.addAction("100%(&1)", self.zoom_100.emit)
        action.setShortcut(QKeySequence("Ctrl+1"))
        
        menu.addSeparator()
        
        # 面板
        self._panels_menu = menu.addMenu("面板(&P)")
        # 面板项会在主窗口中动态添加
        
        menu.addSeparator()
        
        # 全屏
        action = menu.addAction("全屏(&F)", self.fullscreen_toggled.emit)
        action.setShortcut(QKeySequence("F11"))
        action.setCheckable(True)
        
        return menu
    
    def _create_insert_menu(self) -> QMenu:
        """创建插入菜单"""
        menu = QMenu("插入(&I)", self)
        
        action = menu.addAction("图像(&I)...", self.insert_image.emit)
        action.setShortcut(QKeySequence("Ctrl+I"))
        action = menu.addAction("图表(&C)...", self.insert_chart.emit)
        action.setShortcut(QKeySequence("Ctrl+H"))
        menu.addSeparator()
        action = menu.addAction("文本(&T)...", self.insert_text.emit)
        action.setShortcut(QKeySequence("Ctrl+T"))
        menu.addSeparator()
        menu.addAction("形状(&S)...", self.insert_shape.emit)
        menu.addAction("箭头(&A)...", self.insert_arrow.emit)
        
        return menu
    
    def _create_format_menu(self) -> QMenu:
        """创建格式菜单"""
        menu = QMenu("格式(&O)", self)
        
        menu.addAction("样式(&S)...", self.format_style.emit)
        menu.addAction("主题(&T)...", self.format_theme.emit)
        menu.addSeparator()
        menu.addAction("对齐(&A)...", self.format_align.emit)
        menu.addAction("排列(&R)...", self.format_arrange.emit)
        
        return menu
    
    def _create_tools_menu(self) -> QMenu:
        """创建工具菜单"""
        menu = QMenu("工具(&T)", self)
        
        menu.addAction("批处理(&B)...", self.batch_process.emit)
        menu.addAction("运行脚本(&S)...", self.run_script.emit)
        menu.addSeparator()
        action = menu.addAction("设置(&S)...", self.settings.emit)
        action.setShortcut(QKeySequence("Ctrl+,"))
        
        return menu
    
    def _create_help_menu(self) -> QMenu:
        """创建帮助菜单"""
        menu = QMenu("帮助(&H)", self)
        
        action = menu.addAction("文档(&D)...", self.documentation.emit)
        action.setShortcut(QKeySequence.StandardKey.HelpContents)
        menu.addAction("快捷键(&K)...", self.shortcuts_help.emit)
        menu.addSeparator()
        menu.addAction("关于(&A)...", self.about.emit)
        
        return menu
    
    def add_recent_file(self, file_path: str) -> None:
        """添加最近文件"""
        if file_path in self._recent_files:
            self._recent_files.remove(file_path)
        
        self._recent_files.insert(0, file_path)
        
        if len(self._recent_files) > self._max_recent_files:
            self._recent_files = self._recent_files[:self._max_recent_files]
        
        self._update_recent_files_menu()
    
    def _update_recent_files_menu(self) -> None:
        """更新最近文件菜单"""
        self._recent_files_menu.clear()
        
        if not self._recent_files:
            action = self._recent_files_menu.addAction("（无）")
            action.setEnabled(False)
        else:
            for file_path in self._recent_files:
                from pathlib import Path
                name = Path(file_path).name
                action = self._recent_files_menu.addAction(name)
                action.setData(file_path)
                action.triggered.connect(lambda checked, fp=file_path: self.recent_file_selected.emit(fp))
    
    def add_panel_toggle_action(self, panel_name: str, dock_widget) -> None:
        """添加面板切换动作"""
        action = self._panels_menu.addAction(panel_name)
        action.setCheckable(True)
        action.setChecked(dock_widget.isVisible())
        dock_widget.visibilityChanged.connect(action.setChecked)
        action.triggered.connect(dock_widget.setVisible)

