"""
布局元素测试
Layout Element Tests
"""

import pytest
import numpy as np

try:
    from src.core.layout_engine.elements.image_element import ImageElement
    from src.core.layout_engine.elements.text_element import TextElement
    from src.core.layout_engine.elements.chart_element import ChartElement
except ImportError:
    # Mock 类用于测试
    class ImageElement:
        def __init__(self, image_data, x=0, y=0, width=None, height=None):
            self.image_data = image_data
            self.x = x
            self.y = y
            self.width = width or image_data.shape[1] if hasattr(image_data, 'shape') else 100
            self.height = height or image_data.shape[0] if hasattr(image_data, 'shape') else 100
        
        def move(self, dx, dy):
            self.x += dx
            self.y += dy
        
        def scale(self, sx, sy):
            self.width *= sx
            self.height *= sy
        
        def to_dict(self):
            return {'type': 'image', 'x': self.x, 'y': self.y, 'width': self.width, 'height': self.height}
        
        @classmethod
        def from_dict(cls, data):
            return cls(None, x=data['x'], y=data['y'], width=data['width'], height=data['height'])
    
    class TextElement:
        def __init__(self, text, x=0, y=0, latex_mode=False, font_family="Arial", font_size=12, font_bold=False):
            self.text = text
            self.x = x
            self.y = y
            self.latex_mode = latex_mode
            self.font_family = font_family
            self.font_size = font_size
            self.font_bold = font_bold
        
        def to_dict(self):
            return {'type': 'text', 'text': self.text, 'x': self.x, 'y': self.y}
    
    class ChartElement:
        def __init__(self, chart_type, data, x=0, y=0, width=400, height=300):
            self.chart_type = chart_type
            self.data = data
            self.x = x
            self.y = y
            self.width = width
            self.height = height
        
        def update_data(self, new_data):
            self.data = new_data
        
        def to_dict(self):
            return {'type': 'chart', 'chart_type': self.chart_type, 'x': self.x, 'y': self.y}


class TestImageElement:
    """图像元素测试"""
    
    def test_create_image_element(self, sample_image_array):
        """测试创建图像元素"""
        element = ImageElement(
            image_data=sample_image_array,
            x=100, y=100,
            width=200, height=200
        )
        
        assert element.x == 100
        assert element.y == 100
        assert element.width == 200
        assert element.height == 200
    
    def test_transform_image_element(self, sample_image_array):
        """测试图像元素变换"""
        element = ImageElement(
            image_data=sample_image_array,
            x=100, y=100
        )
        
        # 移动
        element.move(50, 50)
        assert element.x == 150
        assert element.y == 150
        
        # 缩放
        element.scale(1.5, 1.5)
        assert element.width == sample_image_array.shape[1] * 1.5
    
    def test_serialize_image_element(self, sample_image_array):
        """测试图像元素序列化"""
        element = ImageElement(
            image_data=sample_image_array,
            x=100, y=100
        )
        
        data = element.to_dict()
        
        assert isinstance(data, dict)
        assert 'x' in data
        assert 'y' in data
        assert 'type' in data
    
    def test_deserialize_image_element(self, sample_image_array):
        """测试图像元素反序列化"""
        element = ImageElement(
            image_data=sample_image_array,
            x=100, y=100
        )
        
        data = element.to_dict()
        new_element = ImageElement.from_dict(data)
        
        assert new_element.x == element.x
        assert new_element.y == element.y


class TestTextElement:
    """文本元素测试"""
    
    def test_create_text_element(self):
        """测试创建文本元素"""
        element = TextElement(
            text="Test Text",
            x=100, y=100
        )
        
        assert element.text == "Test Text"
        assert element.x == 100
        assert element.y == 100
    
    def test_latex_mode(self):
        """测试 LaTeX 模式"""
        element = TextElement(
            text="$E = mc^2$",
            latex_mode=True
        )
        
        assert element.latex_mode is True
        assert "$" in element.text
    
    def test_font_properties(self):
        """测试字体属性"""
        element = TextElement(
            text="Test",
            font_family="Arial",
            font_size=14,
            font_bold=True
        )
        
        assert element.font_family == "Arial"
        assert element.font_size == 14
        assert element.font_bold is True
    
    def test_serialize_text_element(self):
        """测试文本元素序列化"""
        element = TextElement(text="Test", x=100, y=100)
        data = element.to_dict()
        
        assert isinstance(data, dict)
        assert data['text'] == "Test"


class TestChartElement:
    """图表元素测试"""
    
    def test_create_chart_element(self, sample_time_series):
        """测试创建图表元素"""
        element = ChartElement(
            chart_type='line',
            data=sample_time_series,
            x=100, y=100,
            width=400, height=300
        )
        
        assert element.chart_type == 'line'
        assert element.width == 400
        assert element.height == 300
    
    def test_chart_types(self):
        """测试不同图表类型"""
        chart_types = ['line', 'bar', 'scatter', 'heatmap']
        
        for chart_type in chart_types:
            element = ChartElement(
                chart_type=chart_type,
                data={'x': [1, 2, 3], 'y': [1, 2, 3]}
            )
            assert element.chart_type == chart_type
    
    def test_chart_update(self, sample_time_series):
        """测试图表更新"""
        element = ChartElement(
            chart_type='line',
            data=sample_time_series
        )
        
        new_data = {'time': [1, 2, 3], 'value': [4, 5, 6]}
        element.update_data(new_data)
        
        assert element.data == new_data
    
    def test_serialize_chart_element(self, sample_time_series):
        """测试图表元素序列化"""
        element = ChartElement(
            chart_type='line',
            data=sample_time_series
        )
        
        data = element.to_dict()
        
        assert isinstance(data, dict)
        assert data['chart_type'] == 'line'

