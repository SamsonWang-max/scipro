"""
主题管理
Theme Management
"""

from typing import Dict, Optional
from PyQt6.QtCore import QSettings
from PyQt6.QtGui import QPalette, QColor


class Theme:
    """主题类"""
    
    def __init__(
        self,
        name: str,
        palette: QPalette,
        stylesheet: Optional[str] = None,
    ):
        """
        初始化主题
        
        Args:
            name: 主题名称
            palette: 调色板
            stylesheet: 自定义样式表
        """
        self.name = name
        self.palette = palette
        self.stylesheet = stylesheet or ""
    
    def apply_to_app(self, app) -> None:
        """应用到应用程序"""
        app.setPalette(self.palette)
        if self.stylesheet:
            app.setStyleSheet(self.stylesheet)


class ThemeManager:
    """主题管理器"""
    
    def __init__(self):
        """初始化"""
        self._themes: Dict[str, Theme] = {}
        self._current_theme = "light"
        self._settings = QSettings()
        
        # 加载默认主题
        self._load_default_themes()
        
        # 从设置加载主题
        saved_theme = self._settings.value("theme/current", "light")
        if saved_theme in self._themes:
            self._current_theme = saved_theme
    
    def _load_default_themes(self) -> None:
        """加载默认主题"""
        # 浅色主题
        light_palette = QPalette()
        light_palette.setColor(QPalette.ColorRole.Window, QColor(255, 255, 255))
        light_palette.setColor(QPalette.ColorRole.WindowText, QColor(0, 0, 0))
        light_palette.setColor(QPalette.ColorRole.Base, QColor(255, 255, 255))
        light_palette.setColor(QPalette.ColorRole.AlternateBase, QColor(240, 240, 240))
        light_palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(255, 255, 220))
        light_palette.setColor(QPalette.ColorRole.ToolTipText, QColor(0, 0, 0))
        light_palette.setColor(QPalette.ColorRole.Text, QColor(0, 0, 0))
        light_palette.setColor(QPalette.ColorRole.Button, QColor(240, 240, 240))
        light_palette.setColor(QPalette.ColorRole.ButtonText, QColor(0, 0, 0))
        light_palette.setColor(QPalette.ColorRole.BrightText, QColor(255, 0, 0))
        light_palette.setColor(QPalette.ColorRole.Link, QColor(0, 0, 255))
        light_palette.setColor(QPalette.ColorRole.Highlight, QColor(0, 120, 215))
        light_palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))
        
        light_stylesheet = """
            QMainWindow {
                background-color: #ffffff;
            }
            QMenuBar {
                background-color: #f0f0f0;
                border-bottom: 1px solid #d0d0d0;
            }
            QMenuBar::item {
                padding: 4px 8px;
            }
            QMenuBar::item:selected {
                background-color: #e0e0e0;
            }
            QToolBar {
                background-color: #f5f5f5;
                border: none;
                spacing: 3px;
            }
            QStatusBar {
                background-color: #f0f0f0;
                border-top: 1px solid #d0d0d0;
            }
            QDockWidget {
                titlebar-close-icon: url(:/icons/close.png);
                titlebar-normal-icon: url(:/icons/float.png);
            }
            QDockWidget::title {
                background-color: #e8e8e8;
                padding: 4px;
            }
        """
        
        self._themes["light"] = Theme("light", light_palette, light_stylesheet)
        
        # 深色主题
        dark_palette = QPalette()
        dark_palette.setColor(QPalette.ColorRole.Window, QColor(53, 53, 53))
        dark_palette.setColor(QPalette.ColorRole.WindowText, QColor(255, 255, 255))
        dark_palette.setColor(QPalette.ColorRole.Base, QColor(42, 42, 42))
        dark_palette.setColor(QPalette.ColorRole.AlternateBase, QColor(66, 66, 66))
        dark_palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(0, 0, 0))
        dark_palette.setColor(QPalette.ColorRole.ToolTipText, QColor(255, 255, 255))
        dark_palette.setColor(QPalette.ColorRole.Text, QColor(255, 255, 255))
        dark_palette.setColor(QPalette.ColorRole.Button, QColor(53, 53, 53))
        dark_palette.setColor(QPalette.ColorRole.ButtonText, QColor(255, 255, 255))
        dark_palette.setColor(QPalette.ColorRole.BrightText, QColor(255, 0, 0))
        dark_palette.setColor(QPalette.ColorRole.Link, QColor(42, 130, 218))
        dark_palette.setColor(QPalette.ColorRole.Highlight, QColor(42, 130, 218))
        dark_palette.setColor(QPalette.ColorRole.HighlightedText, QColor(0, 0, 0))
        
        dark_stylesheet = """
            QMainWindow {
                background-color: #353535;
            }
            QMenuBar {
                background-color: #2b2b2b;
                border-bottom: 1px solid #1e1e1e;
                color: #ffffff;
            }
            QMenuBar::item {
                padding: 4px 8px;
                color: #ffffff;
            }
            QMenuBar::item:selected {
                background-color: #3d3d3d;
            }
            QMenu {
                background-color: #353535;
                color: #ffffff;
                border: 1px solid #1e1e1e;
            }
            QMenu::item:selected {
                background-color: #2a82da;
            }
            QToolBar {
                background-color: #2b2b2b;
                border: none;
                spacing: 3px;
            }
            QToolButton {
                color: #ffffff;
            }
            QToolButton:hover {
                background-color: #3d3d3d;
            }
            QStatusBar {
                background-color: #2b2b2b;
                border-top: 1px solid #1e1e1e;
                color: #ffffff;
            }
            QDockWidget {
                color: #ffffff;
            }
            QDockWidget::title {
                background-color: #2b2b2b;
                padding: 4px;
                color: #ffffff;
            }
            QTabWidget::pane {
                border: 1px solid #1e1e1e;
                background-color: #353535;
            }
            QTabBar::tab {
                background-color: #2b2b2b;
                color: #ffffff;
                padding: 8px 16px;
                border: 1px solid #1e1e1e;
            }
            QTabBar::tab:selected {
                background-color: #353535;
            }
        """
        
        self._themes["dark"] = Theme("dark", dark_palette, dark_stylesheet)
    
    def get_theme(self, name: str) -> Optional[Theme]:
        """获取主题"""
        return self._themes.get(name)
    
    def set_theme(self, name: str, app) -> bool:
        """
        设置主题
        
        Args:
            name: 主题名称
            app: QApplication 实例
            
        Returns:
            是否成功
        """
        theme = self._themes.get(name)
        if theme:
            theme.apply_to_app(app)
            self._current_theme = name
            self._settings.setValue("theme/current", name)
            return True
        return False
    
    @property
    def current_theme(self) -> str:
        """当前主题"""
        return self._current_theme
    
    @property
    def available_themes(self) -> list:
        """可用主题列表"""
        return list(self._themes.keys())

