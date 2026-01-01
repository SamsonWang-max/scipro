"""布局属性组"""
from typing import Any, List
from .property_panel import PropertyPanel


def create_layout_properties(panel: PropertyPanel, obj: Any) -> None:
    """创建布局属性组"""
    
    # 位置和尺寸
    panel.add_property_group("位置和尺寸", {
        "x": {
            "type": "number",
            "label": "X 坐标",
            "decimals": 2,
        },
        "y": {
            "type": "number",
            "label": "Y 坐标",
            "decimals": 2,
        },
        "width": {
            "type": "number",
            "label": "宽度",
            "min": 1,
            "decimals": 2,
        },
        "height": {
            "type": "number",
            "label": "高度",
            "min": 1,
            "decimals": 2,
        },
    }, obj)
    
    # 边距
    panel.add_property_group("边距", {
        "margin_top": {
            "type": "number",
            "label": "上边距",
            "min": 0,
            "decimals": 2,
        },
        "margin_right": {
            "type": "number",
            "label": "右边距",
            "min": 0,
            "decimals": 2,
        },
        "margin_bottom": {
            "type": "number",
            "label": "下边距",
            "min": 0,
            "decimals": 2,
        },
        "margin_left": {
            "type": "number",
            "label": "左边距",
            "min": 0,
            "decimals": 2,
        },
    }, obj)
    
    # 对齐
    panel.add_property_group("对齐", {
        "horizontal_align": {
            "type": "combo",
            "label": "水平对齐",
            "items": ["左", "中", "右"],
        },
        "vertical_align": {
            "type": "combo",
            "label": "垂直对齐",
            "items": ["顶", "中", "底"],
        },
    }, obj)
    
    # 变换
    panel.add_property_group("变换", {
        "rotation": {
            "type": "number",
            "label": "旋转角度",
            "min": -360,
            "max": 360,
            "decimals": 1,
        },
        "scale_x": {
            "type": "number",
            "label": "横向缩放",
            "min": 0.1,
            "max": 10,
            "decimals": 2,
        },
        "scale_y": {
            "type": "number",
            "label": "纵向缩放",
            "min": 0.1,
            "max": 10,
            "decimals": 2,
        },
    }, obj)


def create_common_layout_properties(panel: PropertyPanel, objects: List[Any]) -> None:
    """创建共同布局属性（多选时）"""
    
    # 只显示位置和尺寸（所有对象共有）
    panel.add_property_group("位置和尺寸（批量）", {
        "x": {
            "type": "number",
            "label": "X 坐标",
            "decimals": 2,
        },
        "y": {
            "type": "number",
            "label": "Y 坐标",
            "decimals": 2,
        },
        "width": {
            "type": "number",
            "label": "宽度",
            "min": 1,
            "decimals": 2,
        },
        "height": {
            "type": "number",
            "label": "高度",
            "min": 1,
            "decimals": 2,
        },
    }, objects[0] if objects else None)

