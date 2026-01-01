"""图像属性组"""
from typing import Any
from .property_panel import PropertyPanel


def create_image_properties(panel: PropertyPanel, obj: Any) -> None:
    """创建图像属性组"""
    
    # 基本信息
    panel.add_property_group("基本信息", {
        "width": {
            "type": "number",
            "label": "宽度",
            "int": True,
            "min": 1,
            "units": ["px", "pt", "inch", "cm"],
        },
        "height": {
            "type": "number",
            "label": "高度",
            "int": True,
            "min": 1,
            "units": ["px", "pt", "inch", "cm"],
        },
        "channels": {
            "type": "number",
            "label": "通道数",
            "int": True,
            "min": 1,
            "max": 4,
        },
        "bit_depth": {
            "type": "combo",
            "label": "位深度",
            "items": ["8bit", "16bit", "32bit float"],
        },
    }, obj)
    
    # 变换
    panel.add_property_group("变换", {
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
        "rotation": {
            "type": "number",
            "label": "旋转角度",
            "min": -360,
            "max": 360,
            "decimals": 1,
        },
        "flip_horizontal": {
            "type": "check",
            "label": "水平翻转",
        },
        "flip_vertical": {
            "type": "check",
            "label": "垂直翻转",
        },
    }, obj)
    
    # 显示
    panel.add_property_group("显示", {
        "colormap": {
            "type": "combo",
            "label": "色彩映射",
            "items": ["灰度", "热力图", "彩虹", "自定义"],
        },
        "opacity": {
            "type": "slider",
            "label": "透明度",
            "min": 0,
            "max": 100,
        },
        "blend_mode": {
            "type": "combo",
            "label": "混合模式",
            "items": ["正常", "叠加", "正片叠底", "滤色"],
        },
    }, obj)
    
    # 增强
    panel.add_property_group("增强", {
        "brightness": {
            "type": "slider",
            "label": "亮度",
            "min": -100,
            "max": 100,
        },
        "contrast": {
            "type": "slider",
            "label": "对比度",
            "min": -100,
            "max": 100,
        },
        "saturation": {
            "type": "slider",
            "label": "饱和度",
            "min": -100,
            "max": 100,
        },
    }, obj)
    
    # 边框
    panel.add_property_group("边框", {
        "border_width": {
            "type": "number",
            "label": "线宽",
            "min": 0,
            "decimals": 1,
        },
        "border_color": {
            "type": "color",
            "label": "颜色",
        },
        "border_style": {
            "type": "combo",
            "label": "样式",
            "items": ["实线", "虚线", "点线"],
        },
    }, obj)

