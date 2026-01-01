"""文本属性组"""
from typing import Any
from .property_panel import PropertyPanel


def create_text_properties(panel: PropertyPanel, obj: Any) -> None:
    """创建文本属性组"""
    
    # 文本内容
    panel.add_property_group("文本内容", {
        "text": {
            "type": "text",
            "label": "文本",
            "multiline": True,
        },
        "use_latex": {
            "type": "check",
            "label": "LaTeX 模式",
        },
    }, obj)
    
    # 字体
    panel.add_property_group("字体", {
        "font": {
            "type": "font",
            "label": "字体",
        },
        "font_size": {
            "type": "number",
            "label": "字号",
            "int": True,
            "min": 6,
            "max": 144,
        },
        "font_color": {
            "type": "color",
            "label": "颜色",
        },
    }, obj)
    
    # 样式
    panel.add_property_group("样式", {
        "bold": {
            "type": "check",
            "label": "加粗",
        },
        "italic": {
            "type": "check",
            "label": "斜体",
        },
        "underline": {
            "type": "check",
            "label": "下划线",
        },
    }, obj)
    
    # 对齐
    panel.add_property_group("对齐", {
        "alignment": {
            "type": "combo",
            "label": "对齐方式",
            "items": ["左对齐", "居中", "右对齐", "两端对齐"],
        },
        "vertical_alignment": {
            "type": "combo",
            "label": "垂直对齐",
            "items": ["顶部", "居中", "底部"],
        },
    }, obj)
    
    # 间距
    panel.add_property_group("间距", {
        "line_spacing": {
            "type": "number",
            "label": "行距",
            "min": 0.5,
            "max": 3.0,
            "decimals": 1,
        },
        "letter_spacing": {
            "type": "number",
            "label": "字距",
            "min": -5,
            "max": 10,
            "decimals": 1,
        },
    }, obj)
    
    # 背景
    panel.add_property_group("背景", {
        "background_color": {
            "type": "color",
            "label": "背景色",
            "alpha": True,
        },
        "background_visible": {
            "type": "check",
            "label": "显示背景",
        },
    }, obj)

