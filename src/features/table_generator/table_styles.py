"""
表格样式系统
Table Style System

管理单元格样式和预设样式
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum

from .table_model import CellStyle, Alignment

from src.utils.logger import get_logger

logger = get_logger(__name__)


class PresetStyle(Enum):
    """预设样式"""
    JOURNAL = "journal"  # 期刊标准（三线表）
    COLORFUL = "colorful"  # 彩色主题
    MINIMAL = "minimal"  # 极简样式
    ZEBRA = "zebra"  # 斑马纹
    CUSTOM = "custom"  # 自定义


@dataclass
class StyleTemplate:
    """样式模板"""
    name: str
    header_style: CellStyle
    body_style: CellStyle
    footer_style: Optional[CellStyle] = None
    zebra_row_style: Optional[CellStyle] = None


class TableStyleManager:
    """表格样式管理器"""
    
    def __init__(self):
        """初始化样式管理器"""
        self._templates: Dict[str, StyleTemplate] = {}
        self._load_preset_styles()
    
    def _load_preset_styles(self) -> None:
        """加载预设样式"""
        # 期刊标准样式（三线表）
        journal_template = StyleTemplate(
            name="Journal Standard",
            header_style=CellStyle(
                font_bold=True,
                border_bottom=True,
                border_top=False,
                border_left=False,
                border_right=False,
                border_width=1.5,
                alignment_horizontal=Alignment.CENTER,
            ),
            body_style=CellStyle(
                border_top=False,
                border_bottom=False,
                border_left=False,
                border_right=False,
            ),
            footer_style=CellStyle(
                border_top=True,
                border_bottom=False,
                border_left=False,
                border_right=False,
                border_width=1.5,
            )
        )
        self._templates[PresetStyle.JOURNAL.value] = journal_template
        
        # 彩色主题样式
        colorful_template = StyleTemplate(
            name="Colorful Theme",
            header_style=CellStyle(
                font_bold=True,
                background_color="#4A90E2",
                font_color="#FFFFFF",
                alignment_horizontal=Alignment.CENTER,
                border_color="#2E5C8A",
                border_width=2.0,
            ),
            body_style=CellStyle(
                background_color="#F5F5F5",
                border_color="#CCCCCC",
            ),
            zebra_row_style=CellStyle(
                background_color="#FFFFFF",
            )
        )
        self._templates[PresetStyle.COLORFUL.value] = colorful_template
        
        # 极简样式
        minimal_template = StyleTemplate(
            name="Minimal",
            header_style=CellStyle(
                font_bold=True,
                border_bottom=True,
                border_top=False,
                border_left=False,
                border_right=False,
                border_width=1.0,
            ),
            body_style=CellStyle(
                border_top=False,
                border_bottom=False,
                border_left=False,
                border_right=False,
                padding_left=8.0,
                padding_right=8.0,
            )
        )
        self._templates[PresetStyle.MINIMAL.value] = minimal_template
        
        # 斑马纹样式
        zebra_template = StyleTemplate(
            name="Zebra",
            header_style=CellStyle(
                font_bold=True,
                background_color="#E0E0E0",
                border_color="#000000",
            ),
            body_style=CellStyle(
                background_color="#FFFFFF",
                border_color="#CCCCCC",
            ),
            zebra_row_style=CellStyle(
                background_color="#F5F5F5",
            )
        )
        self._templates[PresetStyle.ZEBRA.value] = zebra_template
    
    def apply_preset_style(self, table, preset: PresetStyle) -> None:
        """
        应用预设样式到表格
        
        Args:
            table: 表格对象
            preset: 预设样式
        """
        template = self._templates.get(preset.value)
        if not template:
            logger.warning(f"预设样式不存在: {preset}")
            return
        
        header_row_count = table.get_header_row_count()
        
        # 应用表头样式
        for row_idx in range(header_row_count):
            row = table.rows[row_idx] if row_idx < len(table.rows) else None
            if row:
                for cell in row.cells:
                    if not cell.style:
                        cell.style = CellStyle()
                    self._merge_styles(cell.style, template.header_style)
        
        # 应用表体样式
        for row_idx in range(header_row_count, len(table.rows)):
            row = table.rows[row_idx]
            is_zebra = (row_idx - header_row_count) % 2 == 1
            
            for cell in row.cells:
                if not cell.style:
                    cell.style = CellStyle()
                
                if is_zebra and template.zebra_row_style:
                    self._merge_styles(cell.style, template.zebra_row_style)
                else:
                    self._merge_styles(cell.style, template.body_style)
        
        # 应用表尾样式（如果有）
        if template.footer_style and len(table.rows) > header_row_count:
            footer_row = table.rows[-1]
            for cell in footer_row.cells:
                if not cell.style:
                    cell.style = CellStyle()
                self._merge_styles(cell.style, template.footer_style)
    
    def create_template(self, name: str, template: StyleTemplate) -> None:
        """创建自定义模板"""
        self._templates[name] = template
    
    def get_template(self, name: str) -> Optional[StyleTemplate]:
        """获取模板"""
        return self._templates.get(name)
    
    def list_templates(self) -> List[str]:
        """列出所有模板名称"""
        return list(self._templates.keys())
    
    def _merge_styles(self, target: CellStyle, source: CellStyle) -> None:
        """合并样式"""
        if source.font_family != "Arial":
            target.font_family = source.font_family
        if source.font_size != 10:
            target.font_size = source.font_size
        if source.font_color != "#000000":
            target.font_color = source.font_color
        if source.font_bold:
            target.font_bold = source.font_bold
        if source.font_italic:
            target.font_italic = source.font_italic
        
        if source.background_color != "#FFFFFF":
            target.background_color = source.background_color
        
        target.border_top = source.border_top
        target.border_bottom = source.border_bottom
        target.border_left = source.border_left
        target.border_right = source.border_right
        if source.border_color != "#000000":
            target.border_color = source.border_color
        if source.border_width != 1.0:
            target.border_width = source.border_width
        
        target.alignment_horizontal = source.alignment_horizontal
        target.alignment_vertical = source.alignment_vertical
        
        if source.padding_top != 4.0:
            target.padding_top = source.padding_top
        if source.padding_bottom != 4.0:
            target.padding_bottom = source.padding_bottom
        if source.padding_left != 4.0:
            target.padding_left = source.padding_left
        if source.padding_right != 4.0:
            target.padding_right = source.padding_right

