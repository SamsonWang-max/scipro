"""
画布场景
Canvas Scene

基于 QGraphicsScene 的画布场景，管理页面和背景
"""

from typing import Optional, List, Tuple
from enum import Enum
from PyQt6.QtWidgets import QGraphicsScene, QGraphicsItem
from PyQt6.QtCore import Qt, QRectF, QPointF, pyqtSignal, QSizeF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush

from src.utils.logger import get_logger

logger = get_logger(__name__)


class BackgroundMode(Enum):
    """背景模式"""
    SOLID = "solid"  # 纯色
    GRID = "grid"  # 网格
    TRANSPARENT = "transparent"  # 透明（棋盘格）


class CanvasScene(QGraphicsScene):
    """画布场景"""
    
    # 信号
    page_size_changed = pyqtSignal(QSizeF)
    background_changed = pyqtSignal()
    
    def __init__(self, parent=None):
        """
        初始化画布场景
        
        Args:
            parent: 父对象
        """
        super().__init__(parent)
        
        # 页面尺寸（单位：像素）
        self._page_size = QSizeF(800, 600)
        self._dpi = 96.0
        
        # 背景设置
        self._background_mode = BackgroundMode.GRID
        self._background_color = QColor(255, 255, 255)
        self._grid_size = 20
        self._grid_color = QColor(230, 230, 230)
        
        # 参考线
        self._guidelines: List[Tuple[float, bool]] = []  # [(position, is_horizontal), ...]
        self._show_guidelines = True
        self._guideline_color = QColor(255, 0, 0, 100)
        
        # 对齐辅助线
        self._alignment_lines: List[Tuple[QPointF, QPointF]] = []  # 临时对齐线
        self._snap_enabled = True
        self._snap_distance = 5.0
        
        # 安全区域
        self._show_safe_area = False
        self._safe_area_margin = 20.0
        self._safe_area_color = QColor(255, 255, 0, 50)
        
        # 更新场景矩形
        self._update_scene_rect()
    
    # ==================== 页面尺寸 ====================
    
    def set_page_size(self, width: float, height: float) -> None:
        """
        设置页面尺寸
        
        Args:
            width: 宽度（像素）
            height: 高度（像素）
        """
        self._page_size = QSizeF(width, height)
        self._update_scene_rect()
        self.page_size_changed.emit(self._page_size)
    
    def get_page_size(self) -> QSizeF:
        """获取页面尺寸"""
        return self._page_size
    
    def set_dpi(self, dpi: float) -> None:
        """
        设置 DPI
        
        Args:
            dpi: DPI 值
        """
        self._dpi = dpi
    
    def get_dpi(self) -> float:
        """获取 DPI"""
        return self._dpi
    
    def _update_scene_rect(self) -> None:
        """更新场景矩形"""
        # 场景矩形略大于页面，便于操作边缘元素
        margin = 100
        rect = QRectF(
            -margin, -margin,
            self._page_size.width() + margin * 2,
            self._page_size.height() + margin * 2
        )
        self.setSceneRect(rect)
    
    # ==================== 背景 ====================
    
    def set_background_mode(self, mode: BackgroundMode) -> None:
        """设置背景模式"""
        self._background_mode = mode
        self.invalidate(QRectF(), QGraphicsScene.SceneLayer.BackgroundLayer)
        self.background_changed.emit()
    
    def get_background_mode(self) -> BackgroundMode:
        """获取背景模式"""
        return self._background_mode
    
    def set_background_color(self, color: QColor) -> None:
        """设置背景颜色"""
        self._background_color = color
        if self._background_mode == BackgroundMode.SOLID:
            self.invalidate(QRectF(), QGraphicsScene.SceneLayer.BackgroundLayer)
            self.background_changed.emit()
    
    def set_grid_size(self, size: int) -> None:
        """设置网格大小"""
        self._grid_size = size
        if self._background_mode == BackgroundMode.GRID:
            self.invalidate(QRectF(), QGraphicsScene.SceneLayer.BackgroundLayer)
    
    def set_grid_color(self, color: QColor) -> None:
        """设置网格颜色"""
        self._grid_color = color
        if self._background_mode == BackgroundMode.GRID:
            self.invalidate(QRectF(), QGraphicsScene.SceneLayer.BackgroundLayer)
    
    def draw_background(self, painter: QPainter, rect: QRectF) -> None:
        """绘制背景"""
        painter.fillRect(rect, self._background_color)
        
        if self._background_mode == BackgroundMode.GRID:
            self._draw_grid(painter, rect)
        elif self._background_mode == BackgroundMode.TRANSPARENT:
            self._draw_checkerboard(painter, rect)
        
        # 绘制页面边界
        self._draw_page_bounds(painter)
        
        # 绘制安全区域
        if self._show_safe_area:
            self._draw_safe_area(painter)
    
    def _draw_grid(self, painter: QPainter, rect: QRectF) -> None:
        """绘制网格"""
        pen = QPen(self._grid_color)
        pen.setWidth(1)
        painter.setPen(pen)
        
        # 只绘制页面内的网格
        page_rect = QRectF(0, 0, self._page_size.width(), self._page_size.height())
        clip_rect = rect.intersected(page_rect)
        
        # 计算起始位置
        start_x = int(clip_rect.left() / self._grid_size) * self._grid_size
        start_y = int(clip_rect.top() / self._grid_size) * self._grid_size
        
        # 绘制垂直线
        x = start_x
        while x <= clip_rect.right():
            if 0 <= x <= self._page_size.width():
                painter.drawLine(x, clip_rect.top(), x, clip_rect.bottom())
            x += self._grid_size
        
        # 绘制水平线
        y = start_y
        while y <= clip_rect.bottom():
            if 0 <= y <= self._page_size.height():
                painter.drawLine(clip_rect.left(), y, clip_rect.right(), y)
            y += self._grid_size
    
    def _draw_checkerboard(self, painter: QPainter, rect: QRectF) -> None:
        """绘制透明背景（棋盘格）"""
        size = 20
        light = QColor(240, 240, 240)
        dark = QColor(200, 200, 200)
        
        # 只绘制页面内的棋盘格
        page_rect = QRectF(0, 0, self._page_size.width(), self._page_size.height())
        clip_rect = rect.intersected(page_rect)
        
        start_x = int(clip_rect.left() / size) * size
        start_y = int(clip_rect.top() / size) * size
        
        x = start_x
        while x < clip_rect.right():
            y = start_y
            while y < clip_rect.bottom():
                if 0 <= x < self._page_size.width() and 0 <= y < self._page_size.height():
                    color = light if ((x // size) + (y // size)) % 2 == 0 else dark
                    painter.fillRect(x, y, size, size, color)
                y += size
            x += size
    
    def _draw_page_bounds(self, painter: QPainter) -> None:
        """绘制页面边界"""
        pen = QPen(QColor(150, 150, 150))
        pen.setWidth(2)
        painter.setPen(pen)
        
        rect = QRectF(0, 0, self._page_size.width(), self._page_size.height())
        painter.drawRect(rect)
    
    def _draw_safe_area(self, painter: QPainter) -> None:
        """绘制安全区域"""
        margin = self._safe_area_margin
        safe_rect = QRectF(
            margin, margin,
            self._page_size.width() - margin * 2,
            self._page_size.height() - margin * 2
        )
        
        brush = QBrush(self._safe_area_color)
        painter.fillRect(safe_rect, brush)
        
        pen = QPen(self._safe_area_color.darker(150))
        pen.setWidth(1)
        painter.setPen(pen)
        painter.drawRect(safe_rect)
    
    # ==================== 参考线 ====================
    
    def add_guideline(self, position: float, is_horizontal: bool) -> None:
        """
        添加参考线
        
        Args:
            position: 位置（像素）
            is_horizontal: 是否水平
        """
        self._guidelines.append((position, is_horizontal))
        self.invalidate(QRectF(), QGraphicsScene.SceneLayer.ForegroundLayer)
    
    def remove_guideline(self, position: float, is_horizontal: bool) -> None:
        """删除参考线"""
        try:
            self._guidelines.remove((position, is_horizontal))
            self.invalidate(QRectF(), QGraphicsScene.SceneLayer.ForegroundLayer)
        except ValueError:
            pass
    
    def clear_guidelines(self) -> None:
        """清除所有参考线"""
        self._guidelines.clear()
        self.invalidate(QRectF(), QGraphicsScene.SceneLayer.ForegroundLayer)
    
    def set_guidelines_visible(self, visible: bool) -> None:
        """设置参考线可见性"""
        self._show_guidelines = visible
        self.invalidate(QRectF(), QGraphicsScene.SceneLayer.ForegroundLayer)
    
    def draw_foreground(self, painter: QPainter, rect: QRectF) -> None:
        """绘制前景（参考线、对齐线等）"""
        if self._show_guidelines:
            self._draw_guidelines(painter, rect)
        
        if self._alignment_lines:
            self._draw_alignment_lines(painter)
    
    def _draw_guidelines(self, painter: QPainter, rect: QRectF) -> None:
        """绘制参考线"""
        pen = QPen(self._guideline_color)
        pen.setWidth(1)
        pen.setStyle(Qt.PenStyle.DashLine)
        painter.setPen(pen)
        
        page_rect = QRectF(0, 0, self._page_size.width(), self._page_size.height())
        
        for position, is_horizontal in self._guidelines:
            if is_horizontal:
                if 0 <= position <= self._page_size.height():
                    y = position
                    if rect.top() <= y <= rect.bottom():
                        painter.drawLine(
                            max(rect.left(), page_rect.left()),
                            y,
                            min(rect.right(), page_rect.right()),
                            y
                        )
            else:
                if 0 <= position <= self._page_size.width():
                    x = position
                    if rect.left() <= x <= rect.right():
                        painter.drawLine(
                            x,
                            max(rect.top(), page_rect.top()),
                            x,
                            min(rect.bottom(), page_rect.bottom())
                        )
    
    # ==================== 对齐辅助 ====================
    
    def set_snap_enabled(self, enabled: bool) -> None:
        """启用/禁用对齐"""
        self._snap_enabled = enabled
    
    def is_snap_enabled(self) -> bool:
        """是否启用对齐"""
        return self._snap_enabled
    
    def snap_point(self, point: QPointF) -> QPointF:
        """
        对齐点
        
        Args:
            point: 原始点
            
        Returns:
            对齐后的点
        """
        if not self._snap_enabled:
            return point
        
        snapped = QPointF(point)
        snap_dist = self._snap_distance
        
        # 对齐到网格
        if self._background_mode == BackgroundMode.GRID:
            grid_size = float(self._grid_size)
            snapped.setX(round(point.x() / grid_size) * grid_size)
            snapped.setY(round(point.y() / grid_size) * grid_size)
        
        # 对齐到参考线
        for position, is_horizontal in self._guidelines:
            if is_horizontal:
                if abs(point.y() - position) < snap_dist:
                    snapped.setY(position)
            else:
                if abs(point.x() - position) < snap_dist:
                    snapped.setX(position)
        
        # 对齐到其他元素（TODO: 实现）
        
        return snapped
    
    def set_alignment_lines(self, lines: List[Tuple[QPointF, QPointF]]) -> None:
        """设置临时对齐线"""
        self._alignment_lines = lines
        self.invalidate(QRectF(), QGraphicsScene.SceneLayer.ForegroundLayer)
    
    def clear_alignment_lines(self) -> None:
        """清除对齐线"""
        self._alignment_lines.clear()
        self.invalidate(QRectF(), QGraphicsScene.SceneLayer.ForegroundLayer)
    
    def _draw_alignment_lines(self, painter: QPainter) -> None:
        """绘制对齐线"""
        pen = QPen(QColor(0, 150, 255, 150))
        pen.setWidth(1)
        pen.setStyle(Qt.PenStyle.DashLine)
        painter.setPen(pen)
        
        for start, end in self._alignment_lines:
            painter.drawLine(start, end)

