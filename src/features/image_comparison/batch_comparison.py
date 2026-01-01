"""
批量对比生成
Batch Comparison Generator

自动生成多样本对比图像
"""

from typing import List, Dict, Any, Optional
from pathlib import Path
from PyQt6.QtGui import QPixmap

from .comparison_config import ComparisonConfig, ComparisonMode
from .comparison_layouts import (
    SideBySideLayout, StackedLayout, GridLayout,
    OverlayLayout, TabbedLayout
)

from src.utils.logger import get_logger

logger = get_logger(__name__)


class BatchComparisonGenerator:
    """批量对比生成器"""
    
    def __init__(self, config: ComparisonConfig):
        """
        初始化批量生成器
        
        Args:
            config: 对比配置
        """
        self._config = config
        self._layout = self._create_layout(config.mode)
    
    def _create_layout(self, mode: ComparisonMode):
        """创建布局对象"""
        layout_config = self._config.layout_config
        
        if mode == ComparisonMode.SIDE_BY_SIDE:
            return SideBySideLayout(
                width=layout_config.get("width", 1920),
                height=layout_config.get("height", 1080),
                dpi=layout_config.get("dpi", 300),
                spacing=layout_config.get("spacing", 20),
                show_labels=self._config.show_labels
            )
        elif mode == ComparisonMode.STACKED:
            return StackedLayout(
                width=layout_config.get("width", 1920),
                height=layout_config.get("height", 1080),
                dpi=layout_config.get("dpi", 300),
                spacing=layout_config.get("spacing", 20),
                show_labels=self._config.show_labels
            )
        elif mode == ComparisonMode.GRID:
            return GridLayout(
                rows=self._config.grid_rows,
                cols=self._config.grid_cols,
                width=layout_config.get("width", 1920),
                height=layout_config.get("height", 1080),
                dpi=layout_config.get("dpi", 300),
                spacing=layout_config.get("spacing", 20),
                show_labels=self._config.show_labels
            )
        elif mode == ComparisonMode.OVERLAY:
            return OverlayLayout(
                width=layout_config.get("width", 1920),
                height=layout_config.get("height", 1080),
                dpi=layout_config.get("dpi", 300),
                alpha=layout_config.get("alpha", 0.5)
            )
        elif mode == ComparisonMode.TABBED:
            return TabbedLayout(
                width=layout_config.get("width", 1920),
                height=layout_config.get("height", 1080),
                dpi=layout_config.get("dpi", 300)
            )
        else:
            return SideBySideLayout()
    
    def generate(
        self,
        data_groups: List[Dict[str, List[Any]]],
        output_dir: Path,
        naming_pattern: str = "comparison_{index:03d}",
        format: str = "png"
    ) -> List[Path]:
        """
        批量生成对比图像
        
        Args:
            data_groups: 数据组列表，每组包含多个数据源的图像
            output_dir: 输出目录
            naming_pattern: 命名模式
            format: 输出格式
            
        Returns:
            生成的文件路径列表
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        output_paths = []
        
        for idx, data_group in enumerate(data_groups):
            try:
                # 加载图像
                images = self._load_images(data_group)
                
                if not images:
                    logger.warning(f"数据组 {idx} 没有图像，跳过")
                    continue
                
                # 渲染对比图像
                result = self._layout.render(
                    images,
                    labels=self._config.labels if self._config.show_labels else None
                )
                
                # 保存
                filename = f"{naming_pattern.format(index=idx)}.{format}"
                output_path = output_dir / filename
                
                success = result.save(str(output_path), format.upper())
                if success:
                    output_paths.append(output_path)
                    logger.info(f"已生成: {output_path}")
                else:
                    logger.error(f"保存失败: {output_path}")
            
            except Exception as e:
                logger.error(f"生成对比图像失败 (组 {idx}): {e}")
                continue
        
        return output_paths
    
    def _load_images(self, data_group: Dict[str, List[Any]]) -> List[QPixmap]:
        """加载图像"""
        images = []
        
        for mapping in self._config.image_mappings:
            data_source = mapping.data_source
            image_index = mapping.image_index
            
            if data_source not in data_group:
                logger.warning(f"数据源不存在: {data_source}")
                continue
            
            data_list = data_group[data_source]
            
            if image_index >= len(data_list):
                logger.warning(f"图像索引超出范围: {data_source}[{image_index}]")
                continue
            
            data_item = data_list[image_index]
            
            # 转换为 QPixmap
            pixmap = self._to_pixmap(data_item)
            if pixmap:
                images.append(pixmap)
        
        return images
    
    def _to_pixmap(self, data_item: Any) -> Optional[QPixmap]:
        """转换为 QPixmap"""
        if isinstance(data_item, QPixmap):
            return data_item
        elif isinstance(data_item, str):
            # 文件路径
            return QPixmap(data_item)
        elif hasattr(data_item, 'save'):
            # PIL Image
            from PIL.ImageQt import ImageQt
            return QPixmap.fromImage(ImageQt(data_item))
        else:
            logger.warning(f"无法转换数据类型: {type(data_item)}")
            return None

