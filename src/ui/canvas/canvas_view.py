"""
画布视图
Canvas View

基于 QGraphicsView 的画布视图，支持缩放、平移等操作
"""

from typing import Optional, Callable
from PyQt6.QtWidgets import QGraphicsView, QWidget
from PyQt6.QtCore import Qt, QPointF, QRectF, pyqtSignal, QTimer, QEvent
from PyQt6.QtGui import QWheelEvent, QKeyEvent, QMouseEvent, QPainter

from .canvas_scene import CanvasScene
from src.utils.logger import get_logger

logger = get_logger(__name__)


class CanvasView(QGraphicsView):
    """画布视图"""
    
    # 信号
    zoom_changed = pyqtSignal(float)  # zoom level
    view_changed = pyqtSignal()  # view transformation changed
    
    def __init__(self, scene: Optional[CanvasScene] = None, parent: Optional[QWidget] = None):
        """
        初始化画布视图
        
        Args:
            scene: 画布场景
            parent: 父部件
        """
        super().__init__(parent)
        
        # 设置场景
        if scene:
            self.setScene(scene)
        else:
            self.setScene(CanvasScene())
        
        # 缩放设置
        self._zoom = 1.0
        self._min_zoom = 0.1
        self._max_zoom = 32.0
        self._zoom_step = 0.1
        self._zoom_factor = 1.15
        
        # 平移状态
        self._pan_start = QPointF()
        self._panning = False
        self._space_pressed = False
        
        # 渲染设置
        self.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        self.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        self.setCacheMode(QGraphicsView.CacheModeFlag.CacheBackground)
        
        # 优化设置
        self.setOptimizationFlag(QGraphicsView.OptimizationFlag.DontAdjustForAntialiasing, False)
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.SmartViewportUpdate)
        self.setDragMode(QGraphicsView.DragMode.NoDrag)
        
        # 设置视口属性
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        
        # 鼠标跟踪
        self.setMouseTracking(True)
        
        # 平滑缩放定时器
        self._smooth_zoom_timer = QTimer(self)
        self._smooth_zoom_timer.setSingleShot(True)
        self._smooth_zoom_target = None
    
    # ==================== 缩放操作 ====================
    
    def set_zoom(self, zoom: float, center: Optional[QPointF] = None) -> None:
        """
        设置缩放级别
        
        Args:
            zoom: 缩放级别（1.0 = 100%）
            center: 缩放中心点（None 表示视图中心）
        """
        zoom = max(self._min_zoom, min(self._max_zoom, zoom))
        
        if center is None:
            center = self.mapToScene(self.viewport().rect().center())
        
        # 计算缩放比例
        old_zoom = self._zoom
        scale = zoom / old_zoom if old_zoom > 0 else zoom
        
        # 应用缩放
        self.scale(scale, scale)
        self._zoom = zoom
        
        # 确保缩放中心保持在正确位置
        view_center = self.mapFromScene(center)
        center_after = self.mapToScene(view_center)
        offset = center_after - center
        self.translate(offset.x(), offset.y())
        
        self.zoom_changed.emit(self._zoom)
        self.view_changed.emit()
    
    def zoom_in(self, factor: Optional[float] = None) -> None:
        """放大"""
        factor = factor or self._zoom_factor
        new_zoom = self._zoom * factor
        self.set_zoom(new_zoom)
    
    def zoom_out(self, factor: Optional[float] = None) -> None:
        """缩小"""
        factor = factor or self._zoom_factor
        new_zoom = self._zoom / factor
        self.set_zoom(new_zoom)
    
    def zoom_to_fit(self) -> None:
        """适应窗口"""
        scene_rect = self.scene().sceneRect()
        if scene_rect.isEmpty():
            return
        
        view_rect = self.viewport().rect()
        if view_rect.isEmpty():
            return
        
        # 计算适合的缩放比例（留一些边距）
        margin = 20
        scale_x = (view_rect.width() - margin * 2) / scene_rect.width()
        scale_y = (view_rect.height() - margin * 2) / scene_rect.height()
        scale = min(scale_x, scale_y)
        
        self.set_zoom(scale)
        self.fitInView(scene_rect, Qt.AspectRatioMode.KeepAspectRatio)
    
    def zoom_to_fit_width(self) -> None:
        """适应宽度"""
        scene_rect = self.scene().sceneRect()
        if scene_rect.isEmpty():
            return
        
        view_rect = self.viewport().rect()
        if view_rect.isEmpty():
            return
        
        margin = 20
        scale = (view_rect.width() - margin * 2) / scene_rect.width()
        
        self.set_zoom(scale)
        self.centerOn(scene_rect.center())
    
    def zoom_to_actual_size(self) -> None:
        """实际大小（100%）"""
        self.set_zoom(1.0)
    
    @property
    def zoom(self) -> float:
        """当前缩放级别"""
        return self._zoom
    
    # ==================== 平移操作 ====================
    
    def start_pan(self, pos: QPointF) -> None:
        """开始平移"""
        self._pan_start = pos
        self._panning = True
        self.setCursor(Qt.CursorShape.ClosedHandCursor)
    
    def pan(self, pos: QPointF) -> None:
        """平移"""
        if not self._panning:
            return
        
        delta = pos - self._pan_start
        h_bar = self.horizontalScrollBar()
        v_bar = self.verticalScrollBar()
        
        h_bar.setValue(h_bar.value() - int(delta.x()))
        v_bar.setValue(v_bar.value() - int(delta.y()))
        
        self._pan_start = pos
    
    def stop_pan(self) -> None:
        """停止平移"""
        self._panning = False
        if not self._space_pressed:
            self.setCursor(Qt.CursorShape.ArrowCursor)
    
    # ==================== 事件处理 ====================
    
    def wheelEvent(self, event: QWheelEvent) -> None:
        """鼠标滚轮事件"""
        modifiers = event.modifiers()
        
        if modifiers & Qt.KeyboardModifier.ControlModifier:
            # Ctrl + 滚轮：缩放
            delta = event.angleDelta().y()
            zoom_in = delta > 0
            
            if zoom_in:
                self.zoom_in()
            else:
                self.zoom_out()
            
            event.accept()
        else:
            # 普通滚轮：滚动
            super().wheelEvent(event)
    
    def mousePressEvent(self, event: QMouseEvent) -> None:
        """鼠标按下事件"""
        if event.button() == Qt.MouseButton.MiddleButton:
            # 中键：平移
            self.start_pan(event.position())
            event.accept()
        elif event.button() == Qt.MouseButton.LeftButton and self._space_pressed:
            # 空格 + 左键：平移
            self.start_pan(event.position())
            event.accept()
        else:
            super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        """鼠标移动事件"""
        if self._panning:
            self.pan(event.position())
            event.accept()
        else:
            super().mouseMoveEvent(event)
    
    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        """鼠标释放事件"""
        if event.button() in (Qt.MouseButton.MiddleButton, Qt.MouseButton.LeftButton):
            if self._panning:
                self.stop_pan()
                event.accept()
                return
        
        super().mouseReleaseEvent(event)
    
    def keyPressEvent(self, event: QKeyEvent) -> None:
        """键盘按下事件"""
        key = event.key()
        
        if key == Qt.Key.Key_Space:
            self._space_pressed = True
            if not self._panning:
                self.setCursor(Qt.CursorShape.OpenHandCursor)
            event.accept()
            return
        
        # 缩放快捷键
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            if key == Qt.Key.Key_Equal or key == Qt.Key.Key_Plus:
                self.zoom_in()
                event.accept()
                return
            elif key == Qt.Key.Key_Minus:
                self.zoom_out()
                event.accept()
                return
            elif key == Qt.Key.Key_0:
                self.zoom_to_actual_size()
                event.accept()
                return
            elif key == Qt.Key.Key_9:
                self.zoom_to_fit()
                event.accept()
                return
        
        super().keyPressEvent(event)
    
    def keyReleaseEvent(self, event: QKeyEvent) -> None:
        """键盘释放事件"""
        if event.key() == Qt.Key.Key_Space:
            self._space_pressed = False
            if not self._panning:
                self.setCursor(Qt.CursorShape.ArrowCursor)
            event.accept()
            return
        
        super().keyReleaseEvent(event)
    
    def drawBackground(self, painter: QPainter, rect: QRectF) -> None:
        """绘制背景"""
        # 让场景处理背景绘制
        scene = self.scene()
        if isinstance(scene, CanvasScene):
            scene.draw_background(painter, rect)
        else:
            super().drawBackground(painter, rect)
    
    def drawForeground(self, painter: QPainter, rect: QRectF) -> None:
        """绘制前景"""
        # 让场景处理前景绘制（如参考线）
        scene = self.scene()
        if isinstance(scene, CanvasScene):
            scene.draw_foreground(painter, rect)
        else:
            super().drawForeground(painter, rect)

