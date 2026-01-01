"""
对比配置器
Comparison Configurator

配置对比模式、图像映射、标注等
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from enum import Enum

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ComparisonMode(Enum):
    """对比模式"""
    SIDE_BY_SIDE = "side_by_side"
    STACKED = "stacked"
    GRID = "grid"
    TABBED = "tabbed"
    OVERLAY = "overlay"


@dataclass
class ImageMapping:
    """图像映射"""
    data_source: str  # 数据源标识
    image_index: int  # 图像索引
    label: str = ""  # 标签
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AnnotationConfig:
    """标注配置"""
    annotation_type: str  # "mask", "bbox", "keypoints", "heatmap"
    source_index: int  # 源图像索引
    config: Dict[str, Any] = field(default_factory=dict)
    visible: bool = True


@dataclass
class ComparisonConfig:
    """对比配置"""
    mode: ComparisonMode = ComparisonMode.SIDE_BY_SIDE
    
    # 图像映射
    image_mappings: List[ImageMapping] = field(default_factory=list)
    
    # 标注配置
    annotations: List[AnnotationConfig] = field(default_factory=list)
    
    # 标签配置
    labels: List[str] = field(default_factory=list)
    show_labels: bool = True
    
    # 布局配置
    layout_config: Dict[str, Any] = field(default_factory=dict)
    
    # 样式配置
    style_config: Dict[str, Any] = field(default_factory=dict)
    
    # 网格布局专用
    grid_rows: int = 2
    grid_cols: int = 3
    
    def add_image_mapping(self, data_source: str, image_index: int, label: str = "") -> None:
        """添加图像映射"""
        mapping = ImageMapping(
            data_source=data_source,
            image_index=image_index,
            label=label
        )
        self.image_mappings.append(mapping)
        if label:
            self.labels.append(label)
    
    def add_annotation(
        self,
        annotation_type: str,
        source_index: int,
        config: Dict[str, Any] = None
    ) -> None:
        """添加标注"""
        annotation = AnnotationConfig(
            annotation_type=annotation_type,
            source_index=source_index,
            config=config or {},
            visible=True
        )
        self.annotations.append(annotation)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "mode": self.mode.value,
            "image_mappings": [
                {
                    "data_source": m.data_source,
                    "image_index": m.image_index,
                    "label": m.label,
                    "metadata": m.metadata,
                }
                for m in self.image_mappings
            ],
            "annotations": [
                {
                    "annotation_type": a.annotation_type,
                    "source_index": a.source_index,
                    "config": a.config,
                    "visible": a.visible,
                }
                for a in self.annotations
            ],
            "labels": self.labels,
            "show_labels": self.show_labels,
            "layout_config": self.layout_config,
            "style_config": self.style_config,
            "grid_rows": self.grid_rows,
            "grid_cols": self.grid_cols,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ComparisonConfig':
        """从字典创建"""
        config = cls()
        config.mode = ComparisonMode(data.get("mode", "side_by_side"))
        
        for mapping_data in data.get("image_mappings", []):
            mapping = ImageMapping(
                data_source=mapping_data["data_source"],
                image_index=mapping_data["image_index"],
                label=mapping_data.get("label", ""),
                metadata=mapping_data.get("metadata", {}),
            )
            config.image_mappings.append(mapping)
        
        for ann_data in data.get("annotations", []):
            annotation = AnnotationConfig(
                annotation_type=ann_data["annotation_type"],
                source_index=ann_data["source_index"],
                config=ann_data.get("config", {}),
                visible=ann_data.get("visible", True),
            )
            config.annotations.append(annotation)
        
        config.labels = data.get("labels", [])
        config.show_labels = data.get("show_labels", True)
        config.layout_config = data.get("layout_config", {})
        config.style_config = data.get("style_config", {})
        config.grid_rows = data.get("grid_rows", 2)
        config.grid_cols = data.get("grid_cols", 3)
        
        return config

