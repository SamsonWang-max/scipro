"""
缩放框组件
Zoom Patch Component

支持多个缩放区域、连接线、同步等功能
"""

from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass
from PyQt6.QtGui import QPixmap, QPainter, QPen, QColor, QBrush
from PyQt6.QtCore import Qt, QPointF

from src.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class ZoomPatch:
    """缩放框"""
    source_image_id: int  # 源图像索引
    source_x: float  # 源图像中的 X 坐标（相对坐标 0-1）
    source_y: float  # 源图像中的 Y 坐标
    source_width: float  # 源区域宽度（相对）
    source_height: float  # 源区域高度（相对）
    
    target_x: float  # 目标位置 X（绝对坐标）
    target_y: float  # 目标位置 Y
    target_width: float  # 目标宽度
    target_height: float  # 目标高度
    
    zoom_factor: float = 2.0  # 缩放倍数
    
    # 样式配置
    border_color: QColor = QColor(255, 0, 0)
    border_width: float = 2.0
    show_connection: bool = True
    connection_color: QColor = QColor(100, 100, 100)
    
    def get_source_rect(self, image_width: float, image_height: float) -> Tuple[float, float, float, float]:
        """获取源区域矩形（绝对坐标）"""
        x = self.source_x * image_width
        y = self.source_y * image_height
        w = self.source_width * image_width
        h = self.source_height * image_height
        return (x, y, w, h)
    
    def render_patch(
        self,
        source_image: QPixmap,
        painter: QPainter
    ) -> None:
        """渲染缩放框"""
        # 获取源区域
        img_width = source_image.width()
        img_height = source_image.height()
        src_x, src_y, src_w, src_h = self.get_source_rect(img_width, img_height)
        
        # 提取源区域
        source_rect = source_image.copy(
            int(src_x), int(src_y), int(src_w), int(src_h)
        )
        
        # 缩放
        scaled_patch = source_rect.scaled(
            int(self.target_width), int(self.target_height),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        
        # 绘制缩放框
        painter.drawPixmap(
            int(self.target_x), int(self.target_y),
            scaled_patch
        )
        
        # 绘制边框
        pen = QPen(self.border_color, self.border_width)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(
            int(self.target_x), int(self.target_y),
            int(self.target_width), int(self.target_height)
        )
    
    def render_connection(
        self,
        source_image_pos: Tuple[float, float, float, float],
        painter: QPainter
    ) -> None:
        """绘制连接线"""
        if not self.show_connection:
            return
        
        # 源区域中心
        src_x, src_y, src_w, src_h = source_image_pos
        source_center_x = src_x + (self.source_x + self.source_width / 2) * src_w
        source_center_y = src_y + (self.source_y + self.source_height / 2) * src_h
        
        # 目标区域中心
        target_center_x = self.target_x + self.target_width / 2
        target_center_y = self.target_y + self.target_height / 2
        
        # 绘制连接线
        pen = QPen(self.connection_color, 1.0, Qt.PenStyle.DashLine)
        painter.setPen(pen)
        painter.drawLine(
            QPointF(source_center_x, source_center_y),
            QPointF(target_center_x, target_center_y)
        )


class ZoomPatchManager:
    """缩放框管理器"""
    
    def __init__(self):
        """初始化管理器"""
        self._patches: List[ZoomPatch] = []
        self._sync_groups: Dict[int, List[int]] = {}  # {group_id: [patch_indices]}
    
    def add_patch(self, patch: ZoomPatch, sync_group: Optional[int] = None) -> int:
        """
        添加缩放框
        
        Args:
            patch: 缩放框
            sync_group: 同步组 ID（同一组的缩放框会同步位置）
            
        Returns:
            缩放框索引
        """
        idx = len(self._patches)
        self._patches.append(patch)
        
        if sync_group is not None:
            if sync_group not in self._sync_groups:
                self._sync_groups[sync_group] = []
            self._sync_groups[sync_group].append(idx)
        
        return idx
    
    def remove_patch(self, index: int) -> bool:
        """删除缩放框"""
        if 0 <= index < len(self._patches):
            self._patches.pop(index)
            # 从同步组中移除
            for group_patches in self._sync_groups.values():
                if index in group_patches:
                    group_patches.remove(index)
                    # 调整后续索引
                    for i in range(len(group_patches)):
                        if group_patches[i] > index:
                            group_patches[i] -= 1
            return True
        return False
    
    def update_patch_position(self, index: int, source_x: float, source_y: float) -> None:
        """更新缩放框位置（并同步同组其他缩放框）"""
        if not (0 <= index < len(self._patches)):
            return
        
        patch = self._patches[index]
        patch.source_x = source_x
        patch.source_y = source_y
        
        # 同步同组其他缩放框
        for group_id, patch_indices in self._sync_groups.items():
            if index in patch_indices:
                for other_idx in patch_indices:
                    if other_idx != index:
                        other_patch = self._patches[other_idx]
                        other_patch.source_x = source_x
                        other_patch.source_y = source_y
    
    def get_patches(self) -> List[ZoomPatch]:
        """获取所有缩放框"""
        return self._patches.copy()
    
    def render_all(
        self,
        images: List[QPixmap],
        image_positions: List[Tuple[float, float, float, float]],
        painter: QPainter
    ) -> None:
        """渲染所有缩放框"""
        for patch in self._patches:
            # 渲染连接线
            if patch.source_image_id < len(image_positions):
                patch.render_connection(
                    image_positions[patch.source_image_id],
                    painter
                )
        
        # 渲染缩放框（后绘制，确保在最上层）
        for patch in self._patches:
            if patch.source_image_id < len(images):
                patch.render_patch(
                    images[patch.source_image_id],
                    painter
                )

