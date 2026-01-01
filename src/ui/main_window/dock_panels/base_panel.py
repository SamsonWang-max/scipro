"""停靠面板基类"""
from typing import Optional
from PyQt6.QtWidgets import QWidget, QDockWidget, QVBoxLayout
from PyQt6.QtCore import Qt

from src.utils.logger import get_logger

logger = get_logger(__name__)


class BasePanel(QWidget):
    """面板基类"""
    
    def __init__(self, title: str, parent=None):
        """
        初始化面板
        
        Args:
            title: 面板标题
            parent: 父部件
        """
        super().__init__(parent)
        self._title = title
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)
        self.setLayout(layout)
    
    @property
    def title(self) -> str:
        """面板标题"""
        return self._title


class BaseDockWidget(QDockWidget):
    """停靠窗口基类"""
    
    def __init__(self, title: str, panel: BasePanel, parent=None):
        """
        初始化停靠窗口
        
        Args:
            title: 窗口标题
            panel: 面板部件
            parent: 父窗口
        """
        super().__init__(title, parent)
        self.setWidget(panel)
        self.setAllowedAreas(
            Qt.DockWidgetArea.LeftDockWidgetArea |
            Qt.DockWidgetArea.RightDockWidgetArea |
            Qt.DockWidgetArea.TopDockWidgetArea |
            Qt.DockWidgetArea.BottomDockWidgetArea
        )
        self.setFeatures(
            QDockWidget.DockWidgetFeature.DockWidgetMovable |
            QDockWidget.DockWidgetFeature.DockWidgetFloatable |
            QDockWidget.DockWidgetFeature.DockWidgetClosable
        )
        self._panel = panel
    
    @property
    def panel(self) -> BasePanel:
        """获取面板"""
        return self._panel

