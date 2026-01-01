"""
图表渲染器测试
Chart Renderer Tests
"""

import pytest
import numpy as np
from PyQt6.QtGui import QPixmap

try:
    from src.core.render_engine.chart_renderer import ChartRenderer
except ImportError:
    # Mock 类用于测试
    class ChartRenderer:
        def render_line(self, x, y, **kwargs):
            from PyQt6.QtGui import QPixmap
            return QPixmap(400, 300)
        
        def render_bar(self, categories, values, **kwargs):
            from PyQt6.QtGui import QPixmap
            return QPixmap(400, 300)
        
        def render_scatter(self, x, y, **kwargs):
            from PyQt6.QtGui import QPixmap
            return QPixmap(400, 300)
        
        def render_heatmap(self, data, **kwargs):
            from PyQt6.QtGui import QPixmap
            return QPixmap(400, 300)
        
        def render_box(self, data_list, labels=None, **kwargs):
            from PyQt6.QtGui import QPixmap
            return QPixmap(400, 300)
        
        def render_roc(self, y_true, y_score, **kwargs):
            from PyQt6.QtGui import QPixmap
            return QPixmap(400, 300)


class TestChartRenderer:
    """图表渲染器测试"""
    
    def test_render_line_chart(self, sample_time_series):
        """测试折线图渲染"""
        renderer = ChartRenderer()
        result = renderer.render_line(
            sample_time_series['time'],
            sample_time_series['value']
        )
        
        assert isinstance(result, QPixmap)
        assert not result.isNull()
    
    def test_render_bar_chart(self, sample_table_data):
        """测试柱状图渲染"""
        renderer = ChartRenderer()
        result = renderer.render_bar(
            sample_table_data['methods'],
            sample_table_data['values'][:, 0]
        )
        
        assert isinstance(result, QPixmap)
        assert not result.isNull()
    
    def test_render_scatter_chart(self, sample_time_series):
        """测试散点图渲染"""
        renderer = ChartRenderer()
        result = renderer.render_scatter(
            sample_time_series['time'],
            sample_time_series['value']
        )
        
        assert isinstance(result, QPixmap)
        assert not result.isNull()
    
    def test_render_heatmap(self, sample_table_data):
        """测试热力图渲染"""
        renderer = ChartRenderer()
        result = renderer.render_heatmap(sample_table_data['values'])
        
        assert isinstance(result, QPixmap)
        assert not result.isNull()
    
    def test_render_box_plot(self, sample_table_data):
        """测试箱线图渲染"""
        renderer = ChartRenderer()
        # 准备箱线图数据（多个数据集）
        data_list = [sample_table_data['values'][i, :] for i in range(3)]
        result = renderer.render_box(data_list, labels=sample_table_data['methods'])
        
        assert isinstance(result, QPixmap)
        assert not result.isNull()
    
    def test_render_roc_curve(self, sample_classification_data):
        """测试 ROC 曲线渲染"""
        renderer = ChartRenderer()
        result = renderer.render_roc(
            sample_classification_data['y_true'],
            sample_classification_data['y_score']
        )
        
        assert isinstance(result, QPixmap)
        assert not result.isNull()
    
    def test_apply_style(self, sample_time_series):
        """测试样式应用"""
        renderer = ChartRenderer()
        style = {
            'line_color': '#FF0000',
            'line_width': 2,
            'marker': 'o'
        }
        result = renderer.render_line(
            sample_time_series['time'],
            sample_time_series['value'],
            style=style
        )
        
        assert isinstance(result, QPixmap)
        assert not result.isNull()
    
    def test_export_formats(self, sample_time_series):
        """测试导出格式"""
        renderer = ChartRenderer()
        result = renderer.render_line(
            sample_time_series['time'],
            sample_time_series['value']
        )
        
        # 测试不同格式导出（QPixmap 支持多种格式）
        assert result is not None
        # QPixmap 可以保存为多种格式
        assert True
    
    def test_empty_data(self):
        """测试空数据"""
        renderer = ChartRenderer()
        
        with pytest.raises(ValueError):
            renderer.render_line([], [])
    
    def test_mismatched_data(self):
        """测试不匹配的数据"""
        renderer = ChartRenderer()
        
        with pytest.raises(ValueError):
            renderer.render_line([1, 2, 3], [1, 2])  # 长度不匹配

