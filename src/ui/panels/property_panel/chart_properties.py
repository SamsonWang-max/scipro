"""图表属性组"""
from typing import Any
from .property_panel import PropertyPanel


def create_chart_properties(panel: PropertyPanel, obj: Any) -> None:
    """创建图表属性组"""
    
    # 基本设置
    panel.add_property_group("基本设置", {
        "chart_type": {
            "type": "combo",
            "label": "图表类型",
            "items": ["折线图", "柱状图", "散点图", "热力图", "箱线图"],
        },
        "data_source": {
            "type": "file",
            "label": "数据源",
            "filter": "CSV 文件 (*.csv);;Excel 文件 (*.xlsx);;所有文件 (*.*)",
        },
    }, obj)
    
    # X 轴
    panel.add_property_group("X 轴", {
        "x_label": {
            "type": "text",
            "label": "标签",
        },
        "x_min": {
            "type": "number",
            "label": "最小值",
        },
        "x_max": {
            "type": "number",
            "label": "最大值",
        },
        "x_ticks": {
            "type": "number",
            "label": "刻度数量",
            "int": True,
            "min": 0,
        },
        "x_log_scale": {
            "type": "check",
            "label": "对数刻度",
        },
    }, obj)
    
    # Y 轴
    panel.add_property_group("Y 轴", {
        "y_label": {
            "type": "text",
            "label": "标签",
        },
        "y_min": {
            "type": "number",
            "label": "最小值",
        },
        "y_max": {
            "type": "number",
            "label": "最大值",
        },
        "y_ticks": {
            "type": "number",
            "label": "刻度数量",
            "int": True,
            "min": 0,
        },
        "y_log_scale": {
            "type": "check",
            "label": "对数刻度",
        },
    }, obj)
    
    # 系列样式
    panel.add_property_group("系列样式", {
        "line_color": {
            "type": "color",
            "label": "线条颜色",
        },
        "line_width": {
            "type": "number",
            "label": "线宽",
            "min": 0.1,
            "max": 10,
            "decimals": 1,
        },
        "line_style": {
            "type": "combo",
            "label": "线型",
            "items": ["实线", "虚线", "点线", "点划线"],
        },
        "marker": {
            "type": "combo",
            "label": "标记",
            "items": ["无", "圆", "方形", "三角形"],
        },
        "marker_size": {
            "type": "number",
            "label": "标记大小",
            "min": 1,
            "max": 20,
            "int": True,
        },
    }, obj)
    
    # 图例
    panel.add_property_group("图例", {
        "show_legend": {
            "type": "check",
            "label": "显示图例",
        },
        "legend_position": {
            "type": "combo",
            "label": "位置",
            "items": ["右上", "右下", "左上", "左下", "外"],
        },
    }, obj)
    
    # 网格
    panel.add_property_group("网格", {
        "show_grid": {
            "type": "check",
            "label": "显示网格",
        },
        "grid_style": {
            "type": "combo",
            "label": "样式",
            "items": ["实线", "虚线", "点线"],
        },
        "grid_color": {
            "type": "color",
            "label": "颜色",
        },
    }, obj)
    
    # 标题
    panel.add_property_group("标题", {
        "title": {
            "type": "text",
            "label": "标题",
        },
        "title_font": {
            "type": "font",
            "label": "字体",
        },
        "title_color": {
            "type": "color",
            "label": "颜色",
        },
    }, obj)

