"""画布标签页组件"""
from typing import Optional, List
from PyQt6.QtWidgets import QTabWidget, QWidget, QVBoxLayout, QHBoxLayout
from PyQt6.QtCore import Qt, pyqtSignal

from .canvas_view import CanvasView
from .rulers import HorizontalRuler, VerticalRuler
from .grid import GridOverlay

from src.utils.logger import get_logger

logger = get_logger(__name__)


class CanvasTabWidget(QTabWidget):
    """画布标签页组件"""
    
    # 信号
    canvas_added = pyqtSignal(QWidget)  # canvas widget
    canvas_closed = pyqtSignal(int)  # index
    current_canvas_changed = pyqtSignal(QWidget)  # canvas widget
    
    def __init__(self, parent=None):
        """初始化标签页组件"""
        super().__init__(parent)
        self.setTabsClosable(True)
        self.setMovable(True)
        self.setDocumentMode(True)
        
        self.tabCloseRequested.connect(self._on_tab_close)
        self.currentChanged.connect(self._on_tab_changed)
        
        self._canvases: List[QWidget] = []
    
    def add_canvas(self, canvas_widget: QWidget, name: str = "未命名") -> int:
        """
        添加画布
        
        Args:
            canvas_widget: 画布部件
            name: 标签名称
            
        Returns:
            标签索引
        """
        # 创建容器，包含标尺和画布视图
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # 顶部：水平标尺 + 空角
        top_layout = QHBoxLayout()
        top_layout.setContentsMargins(0, 0, 0, 0)
        top_layout.setSpacing(0)
        
        corner = QWidget()  # 左上角
        corner.setFixedSize(20, 20)
        top_layout.addWidget(corner)
        
        horizontal_ruler = HorizontalRuler()
        horizontal_ruler.setFixedHeight(20)
        top_layout.addWidget(horizontal_ruler)
        
        layout.addLayout(top_layout)
        
        # 中间：垂直标尺 + 画布视图
        middle_layout = QHBoxLayout()
        middle_layout.setContentsMargins(0, 0, 0, 0)
        middle_layout.setSpacing(0)
        
        vertical_ruler = VerticalRuler()
        vertical_ruler.setFixedWidth(20)
        middle_layout.addWidget(vertical_ruler)
        
        # 创建画布视图（包含网格）
        view_container = QWidget()
        view_layout = QVBoxLayout(view_container)
        view_layout.setContentsMargins(0, 0, 0, 0)
        view_layout.setSpacing(0)
        
        canvas_view = CanvasView(canvas_widget)
        grid_overlay = GridOverlay(canvas_view.viewport())
        grid_overlay.resize(canvas_view.viewport().size())
        
        view_layout.addWidget(canvas_view)
        
        middle_layout.addWidget(view_container)
        layout.addLayout(middle_layout)
        
        # 添加到标签页
        index = self.addTab(container, name)
        self._canvases.append(canvas_widget)
        
        # 连接信号
        canvas_view.zoom_changed.connect(lambda z: horizontal_ruler.set_zoom(z))
        canvas_view.zoom_changed.connect(lambda z: vertical_ruler.set_zoom(z))
        
        self.canvas_added.emit(canvas_widget)
        return index
    
    def get_canvas(self, index: int) -> Optional[QWidget]:
        """获取画布"""
        if 0 <= index < len(self._canvases):
            return self._canvases[index]
        return None
    
    def get_current_canvas(self) -> Optional[QWidget]:
        """获取当前画布"""
        return self.get_canvas(self.currentIndex())
    
    def _on_tab_close(self, index: int) -> None:
        """标签关闭"""
        if self.count() > 1:
            widget = self.widget(index)
            if widget:
                widget.deleteLater()
            if 0 <= index < len(self._canvases):
                self._canvases.pop(index)
            self.removeTab(index)
            self.canvas_closed.emit(index)
        else:
            # 至少保留一个标签页
            logger.warning("至少需要保留一个画布标签页")
    
    def _on_tab_changed(self, index: int) -> None:
        """标签切换"""
        canvas = self.get_canvas(index)
        if canvas:
            self.current_canvas_changed.emit(canvas)

