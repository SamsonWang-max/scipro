"""
UI API
UI API

提供对 UI 组件的访问
"""

from typing import Optional, Any, Callable
from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QIcon, QAction


class UIAPI:
    """UI API"""
    
    def __init__(self, main_window: Optional[Any] = None):
        """
        初始化 UI API
        
        Args:
            main_window: 主窗口实例
        """
        self._main_window = main_window
    
    def get_main_window(self) -> Optional[Any]:
        """获取主窗口"""
        return self._main_window
    
    def add_menu_action(
        self,
        menu_path: str,
        action_name: str,
        callback: Callable,
        shortcut: Optional[str] = None,
        icon: Optional[QIcon] = None
    ) -> Optional[QAction]:
        """
        添加菜单项
        
        Args:
            menu_path: 菜单路径（如 "工具/插件"）
            action_name: 动作名称
            callback: 回调函数
            shortcut: 快捷键
            icon: 图标
            
        Returns:
            QAction 对象
        """
        # TODO: 实现菜单项添加
        return None
    
    def add_toolbar_action(
        self,
        toolbar_name: str,
        action_name: str,
        callback: Callable,
        tooltip: Optional[str] = None,
        icon: Optional[QIcon] = None
    ) -> Optional[QAction]:
        """
        添加工具栏按钮
        
        Args:
            toolbar_name: 工具栏名称
            action_name: 动作名称
            callback: 回调函数
            tooltip: 工具提示
            icon: 图标
            
        Returns:
            QAction 对象
        """
        # TODO: 实现工具栏按钮添加
        return None
    
    def create_dock_widget(self, title: str, widget: QWidget) -> Optional[Any]:
        """
        创建停靠窗口
        
        Args:
            title: 标题
            widget: 部件
            
        Returns:
            QDockWidget
        """
        # TODO: 实现停靠窗口创建
        return None
    
    def show_dialog(self, dialog: QWidget) -> int:
        """
        显示对话框
        
        Args:
            dialog: 对话框
            
        Returns:
            对话框结果
        """
        if dialog:
            return dialog.exec()
        return 0

