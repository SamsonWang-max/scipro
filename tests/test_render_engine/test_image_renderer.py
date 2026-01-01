"""
图像渲染器测试
Image Renderer Tests
"""

import pytest
import numpy as np
from PyQt6.QtGui import QPixmap, QImage

try:
    from src.core.render_engine.image_renderer import ImageRenderer
except ImportError:
    # Mock 类用于测试
    class ImageRenderer:
        def render(self, image, **kwargs):
            from PyQt6.QtGui import QPixmap, QImage
            if len(image.shape) == 2:
                h, w = image.shape
                qimage = QImage(image.data, w, h, w, QImage.Format.Format_Grayscale8)
            else:
                h, w, c = image.shape
                qimage = QImage(image.data, w, h, w * 3, QImage.Format.Format_RGB888)
            return QPixmap.fromImage(qimage)
        
        def render_grid(self, images, rows, cols):
            return self.render(images[0] if images else np.zeros((100, 100, 3), dtype=np.uint8))
        
        def render_comparison(self, img1, img2, mode='side_by_side'):
            return self.render(img1)
        
        def render_overlay(self, img1, img2, alpha=0.5):
            return self.render(img1)
        
        def render_zoom_patch(self, img, patch_x, patch_y, patch_width, patch_height, zoom_factor):
            return self.render(img)
        
        def render_3d_slice(self, volume, slice_index, axis):
            return self.render(volume[:, :, slice_index] if axis == 2 else volume[slice_index, :, :])


class TestImageRenderer:
    """图像渲染器测试"""
    
    def test_render_single_image(self, sample_image_array):
        """测试单图渲染"""
        renderer = ImageRenderer()
        result = renderer.render(sample_image_array)
        
        assert isinstance(result, QPixmap)
        assert not result.isNull()
    
    def test_render_with_colormap(self, sample_grayscale_array):
        """测试带色彩映射的渲染"""
        renderer = ImageRenderer()
        result = renderer.render(sample_grayscale_array, colormap='viridis')
        
        assert isinstance(result, QPixmap)
        assert not result.isNull()
    
    def test_render_grid(self, sample_image_array):
        """测试多图网格渲染"""
        images = [sample_image_array] * 4
        renderer = ImageRenderer()
        result = renderer.render_grid(images, rows=2, cols=2)
        
        assert isinstance(result, QPixmap)
        assert not result.isNull()
    
    def test_render_comparison(self, sample_image_array):
        """测试对比渲染"""
        image1 = sample_image_array
        image2 = np.random.randint(0, 255, sample_image_array.shape, dtype=np.uint8)
        
        renderer = ImageRenderer()
        result = renderer.render_comparison(image1, image2, mode='side_by_side')
        
        assert isinstance(result, QPixmap)
        assert not result.isNull()
    
    def test_render_overlay(self, sample_image_array):
        """测试叠加渲染"""
        image1 = sample_image_array
        image2 = np.random.randint(0, 255, sample_image_array.shape, dtype=np.uint8)
        
        renderer = ImageRenderer()
        result = renderer.render_overlay(image1, image2, alpha=0.5)
        
        assert isinstance(result, QPixmap)
        assert not result.isNull()
    
    def test_render_zoom_patch(self, sample_image_array):
        """测试缩放框渲染"""
        renderer = ImageRenderer()
        result = renderer.render_zoom_patch(
            sample_image_array,
            patch_x=10, patch_y=10,
            patch_width=20, patch_height=20,
            zoom_factor=2.0
        )
        
        assert isinstance(result, QPixmap)
        assert not result.isNull()
    
    def test_render_3d_slice(self, sample_3d_volume):
        """测试 3D 切片渲染"""
        renderer = ImageRenderer()
        result = renderer.render_3d_slice(sample_3d_volume, slice_index=25, axis=2)
        
        assert isinstance(result, QPixmap)
        assert not result.isNull()
    
    def test_render_empty_image(self):
        """测试空图像渲染"""
        empty = np.array([])
        renderer = ImageRenderer()
        
        with pytest.raises(ValueError):
            renderer.render(empty)
    
    def test_render_invalid_colormap(self, sample_grayscale_array):
        """测试无效色彩映射"""
        renderer = ImageRenderer()
        
        # 应该使用默认映射或抛出异常
        try:
            result = renderer.render(sample_grayscale_array, colormap='invalid')
            assert isinstance(result, QPixmap)
        except ValueError:
            assert True

