"""
标注叠加渲染器
Annotation Overlay Renderer

渲染分割掩码、边界框、关键点、热力图等标注
"""

from typing import List, Dict, Any, Optional, Tuple
from enum import Enum
from PyQt6.QtGui import QPixmap, QPainter, QPen, QBrush, QColor, QFont
from PyQt6.QtCore import Qt, QRectF, QPointF
import numpy as np

from src.utils.logger import get_logger

logger = get_logger(__name__)


class OverlayType(Enum):
    """叠加类型"""
    MASK = "mask"
    BBOX = "bbox"
    KEYPOINTS = "keypoints"
    HEATMAP = "heatmap"


class OverlayRenderer:
    """标注叠加渲染器"""
    
    def __init__(self):
        """初始化渲染器"""
        self._default_mask_colors = [
            QColor(255, 0, 0, 128),   # 红色
            QColor(0, 255, 0, 128),   # 绿色
            QColor(0, 0, 255, 128),   # 蓝色
            QColor(255, 255, 0, 128), # 黄色
            QColor(255, 0, 255, 128), # 品红
            QColor(0, 255, 255, 128), # 青色
        ]
    
    def render_mask_overlay(
        self,
        base_image: QPixmap,
        mask: np.ndarray,
        config: Dict[str, Any]
    ) -> QPixmap:
        """
        渲染分割掩码叠加
        
        Args:
            base_image: 基础图像
            mask: 掩码数组（H, W）或（H, W, C）多类别
            config: 配置
                - colors: 颜色列表
                - alpha: 透明度（0-255）
                - edge_highlight: 是否高亮边缘
                - show_legend: 是否显示图例
        """
        result = base_image.copy()
        painter = QPainter(result)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 获取颜色
        colors = config.get("colors", self._default_mask_colors)
        alpha = config.get("alpha", 128)
        edge_highlight = config.get("edge_highlight", False)
        
        # 处理单类别或多类别掩码
        if len(mask.shape) == 2:
            # 单类别
            self._render_single_mask(painter, mask, colors[0], alpha, edge_highlight)
        else:
            # 多类别
            num_classes = mask.shape[2] if len(mask.shape) == 3 else 1
            for i in range(num_classes):
                class_mask = mask[:, :, i] if len(mask.shape) == 3 else mask
                color = colors[i % len(colors)]
                self._render_single_mask(painter, class_mask, color, alpha, edge_highlight)
        
        # 绘制图例
        if config.get("show_legend", False):
            self._render_mask_legend(painter, mask, colors, result.width(), result.height())
        
        painter.end()
        return result
    
    def _render_single_mask(
        self,
        painter: QPainter,
        mask: np.ndarray,
        color: QColor,
        alpha: int,
        edge_highlight: bool
    ) -> None:
        """渲染单个掩码"""
        h, w = mask.shape
        color.setAlpha(alpha)
        
        # 绘制掩码区域
        brush = QBrush(color)
        for y in range(h):
            for x in range(w):
                if mask[y, x] > 0:
                    painter.fillRect(x, y, 1, 1, brush)
        
        # 高亮边缘
        if edge_highlight:
            pen = QPen(QColor(255, 255, 255), 2)
            painter.setPen(pen)
            # 简化：绘制边界矩形
            # 实际可以使用边缘检测算法
    
    def _render_mask_legend(
        self,
        painter: QPainter,
        mask: np.ndarray,
        colors: List[QColor],
        image_width: int,
        image_height: int
    ) -> None:
        """渲染掩码图例"""
        # 简化实现：在图例区域绘制颜色块和标签
        legend_x = image_width - 150
        legend_y = 20
        legend_item_height = 25
        
        painter.setPen(QColor(0, 0, 0))
        font = QFont("Arial", 10)
        painter.setFont(font)
        
        # TODO: 根据掩码类别绘制图例项
        for i, color in enumerate(colors[:5]):  # 最多显示5个
            y = legend_y + i * legend_item_height
            painter.fillRect(legend_x, y, 20, 20, QBrush(color))
            painter.drawText(legend_x + 25, y + 15, f"Class {i+1}")
    
    def render_bbox_overlay(
        self,
        base_image: QPixmap,
        bboxes: List[Dict[str, Any]],
        config: Dict[str, Any]
    ) -> QPixmap:
        """
        渲染边界框叠加
        
        Args:
            base_image: 基础图像
            bboxes: 边界框列表，每个包含 x, y, width, height, class, confidence
            config: 配置
                - colors: 类别颜色映射
                - show_label: 是否显示标签
                - show_confidence: 是否显示置信度
                - line_width: 线宽
        """
        result = base_image.copy()
        painter = QPainter(result)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        colors = config.get("colors", {})
        show_label = config.get("show_label", True)
        show_confidence = config.get("show_confidence", True)
        line_width = config.get("line_width", 2)
        
        for bbox in bboxes:
            x = bbox.get("x", 0)
            y = bbox.get("y", 0)
            w = bbox.get("width", 0)
            h = bbox.get("height", 0)
            cls = bbox.get("class", 0)
            confidence = bbox.get("confidence", 1.0)
            
            # 获取颜色
            color = colors.get(cls, QColor(255, 0, 0))
            pen = QPen(color, line_width)
            painter.setPen(pen)
            
            # 绘制边界框
            painter.drawRect(QRectF(x, y, w, h))
            
            # 绘制标签
            if show_label or show_confidence:
                label_parts = []
                if show_label:
                    label_parts.append(f"Class {cls}")
                if show_confidence:
                    label_parts.append(f"{confidence:.2f}")
                
                label_text = " ".join(label_parts)
                font = QFont("Arial", 10)
                painter.setFont(font)
                text_rect = painter.fontMetrics().boundingRect(label_text)
                
                # 标签背景
                painter.fillRect(x, y - text_rect.height(), text_rect.width(), text_rect.height(), QBrush(color))
                painter.setPen(QColor(255, 255, 255))
                painter.drawText(x, y - 5, label_text)
        
        painter.end()
        return result
    
    def render_keypoints_overlay(
        self,
        base_image: QPixmap,
        keypoints: List[Dict[str, Any]],
        config: Dict[str, Any]
    ) -> QPixmap:
        """
        渲染关键点叠加
        
        Args:
            base_image: 基础图像
            keypoints: 关键点列表，每个包含 points, connections, colors
            config: 配置
                - point_size: 点大小
                - connection_width: 连接线宽度
        """
        result = base_image.copy()
        painter = QPainter(result)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        point_size = config.get("point_size", 5)
        connection_width = config.get("connection_width", 2)
        
        for kp_data in keypoints:
            points = kp_data.get("points", [])  # [(x, y), ...]
            connections = kp_data.get("connections", [])  # [(idx1, idx2), ...]
            colors = kp_data.get("colors", [QColor(255, 0, 0)])  # 每点的颜色
            
            # 绘制连接线
            pen = QPen(QColor(100, 100, 100), connection_width)
            painter.setPen(pen)
            for idx1, idx2 in connections:
                if idx1 < len(points) and idx2 < len(points):
                    p1 = QPointF(*points[idx1])
                    p2 = QPointF(*points[idx2])
                    painter.drawLine(p1, p2)
            
            # 绘制关键点
            for i, (x, y) in enumerate(points):
                color = colors[i % len(colors)]
                brush = QBrush(color)
                painter.setBrush(brush)
                painter.setPen(QPen(color, 1))
                painter.drawEllipse(QPointF(x, y), point_size, point_size)
        
        painter.end()
        return result
    
    def render_heatmap_overlay(
        self,
        base_image: QPixmap,
        heatmap: np.ndarray,
        config: Dict[str, Any]
    ) -> QPixmap:
        """
        渲染热力图叠加
        
        Args:
            base_image: 基础图像
            heatmap: 热力图数组（H, W）
            config: 配置
                - colormap: colormap 名称
                - alpha: 透明度（0-1）
                - min_value: 最小值
                - max_value: 最大值
        """
        result = base_image.copy()
        painter = QPainter(result)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        colormap_name = config.get("colormap", "jet")
        alpha = config.get("alpha", 0.5)
        min_val = config.get("min_value", None)
        max_val = config.get("max_value", None)
        
        # 归一化
        if min_val is None:
            min_val = heatmap.min()
        if max_val is None:
            max_val = heatmap.max()
        
        normalized = (heatmap - min_val) / (max_val - min_val + 1e-6)
        normalized = np.clip(normalized, 0, 1)
        
        # 应用 colormap（简化实现）
        h, w = heatmap.shape
        painter.setOpacity(alpha)
        
        # 绘制热力图
        for y in range(h):
            for x in range(w):
                val = normalized[y, x]
                color = self._colormap_value(val, colormap_name)
                painter.fillRect(x, y, 1, 1, QBrush(color))
        
        painter.setOpacity(1.0)
        painter.end()
        
        return result
    
    def _colormap_value(self, value: float, colormap: str) -> QColor:
        """根据值获取颜色（简化实现）"""
        # 简化：使用简单的颜色映射
        # 实际可以使用更复杂的 colormap
        
        if colormap == "jet":
            if value < 0.25:
                # 蓝色到青色
                r = 0
                g = int(value * 4 * 255)
                b = 255
            elif value < 0.5:
                # 青色到绿色
                r = 0
                g = 255
                b = int((1 - (value - 0.25) * 4) * 255)
            elif value < 0.75:
                # 绿色到黄色
                r = int((value - 0.5) * 4 * 255)
                g = 255
                b = 0
            else:
                # 黄色到红色
                r = 255
                g = int((1 - (value - 0.75) * 4) * 255)
                b = 0
        else:
            # 默认：灰度
            r = g = b = int(value * 255)
        
        return QColor(r, g, b, 128)

