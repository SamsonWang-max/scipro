"""工具基类"""
from typing import Optional
from abc import ABC, abstractmethod
from PyQt6.QtWidgets import QGraphicsView
from PyQt6.QtCore import Qt, QPointF, pyqtSignal
from PyQt6.QtGui import QKeyEvent, QMouseEvent, QWheelEvent

from src.utils.logger import get_logger

logger = get_logger(__name__)


class BaseTool(ABC):
    """工具基类"""
    
    # 信号
    finished = pyqtSignal()
    cancelled = pyqtSignal()
    
    def __init__(self, view: QGraphicsView):
        """
        初始化工具
        
        Args:
            view: 画布视图
        """
        self._view = view
        self._active = False
    
    @property
    def name(self) -> str:
        """工具名称"""
        return self.__class__.__name__
    
    def activate(self) -> None:
        """激活工具"""
        self._active = True
        self.on_activate()
    
    def deactivate(self) -> None:
        """停用工具"""
        self._active = False
        self.on_deactivate()
    
    @abstractmethod
    def on_activate(self) -> None:
        """工具激活时调用"""
        pass
    
    @abstractmethod
    def on_deactivate(self) -> None:
        """工具停用时调用"""
        pass
    
    def mouse_press(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """
        鼠标按下事件
        
        Args:
            event: 鼠标事件
            scene_pos: 场景坐标
            
        Returns:
            是否处理了事件
        """
        return False
    
    def mouse_move(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标移动事件"""
        return False
    
    def mouse_release(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标释放事件"""
        return False
    
    def mouse_double_click(self, event: QMouseEvent, scene_pos: QPointF) -> bool:
        """鼠标双击事件"""
        return False
    
    def wheel(self, event: QWheelEvent, scene_pos: QPointF) -> bool:
        """滚轮事件"""
        return False
    
    def key_press(self, event: QKeyEvent) -> bool:
        """键盘按下事件"""
        if event.key() == Qt.Key.Key_Escape:
            self.cancel()
            return True
        return False
    
    def key_release(self, event: QKeyEvent) -> bool:
        """键盘释放事件"""
        return False
    
    def cancel(self) -> None:
        """取消操作"""
        self.cancelled.emit()

