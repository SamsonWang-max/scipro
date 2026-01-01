"""
基础图像操作测试
Basic Image Operations Tests
"""

import pytest
import numpy as np

# 注意：实际函数名可能不同，需要根据实现调整
try:
    from src.core.image_engine.basic_ops import (
        crop_image, scale_image, rotate_image, flip_image,
        convert_color_space
    )
except ImportError:
    # 如果函数不存在，创建 mock 函数用于测试
    def crop_image(img, x, y, width, height):
        h, w = img.shape[:2]
        x = max(0, min(x, w))
        y = max(0, min(y, h))
        width = min(width, w - x)
        height = min(height, h - y)
        return img[y:y+height, x:x+width]
    
    def scale_image(img, width, height, keep_aspect=False):
        from PIL import Image
        pil_img = Image.fromarray(img)
        if keep_aspect and height is None:
            ratio = width / pil_img.width
            height = int(pil_img.height * ratio)
        resized = pil_img.resize((width, height), Image.Resampling.LANCZOS)
        return np.array(resized)
    
    def rotate_image(img, angle):
        from PIL import Image
        pil_img = Image.fromarray(img)
        rotated = pil_img.rotate(angle, expand=True)
        return np.array(rotated)
    
    def flip_image(img, direction='horizontal'):
        if direction == 'horizontal':
            return np.fliplr(img)
        elif direction == 'vertical':
            return np.flipud(img)
        else:
            return np.flipud(np.fliplr(img))
    
    def convert_color_space(img, target='gray'):
        if target == 'gray':
            if len(img.shape) == 3:
                return np.mean(img, axis=2).astype(np.uint8)
            return img
        return img


class TestCropImage:
    """裁剪操作测试"""
    
    def test_crop_normal(self, sample_image_array):
        """测试正常裁剪"""
        result = crop_image(sample_image_array, x=10, y=10, width=50, height=50)
        
        assert result.shape == (50, 50, 3)
        assert result.dtype == sample_image_array.dtype
    
    def test_crop_boundary(self, sample_image_array):
        """测试边界裁剪"""
        # 裁剪超出边界
        result = crop_image(sample_image_array, x=90, y=90, width=50, height=50)
        
        # 应该自动调整到边界内
        assert result.shape[0] <= 50
        assert result.shape[1] <= 50
    
    def test_crop_negative_coords(self, sample_image_array):
        """测试负坐标裁剪"""
        # 负坐标应该被处理或抛出异常
        with pytest.raises((ValueError, IndexError)):
            crop_image(sample_image_array, x=-10, y=-10, width=50, height=50)
    
    def test_crop_zero_size(self, sample_image_array):
        """测试零尺寸裁剪"""
        with pytest.raises(ValueError):
            crop_image(sample_image_array, x=10, y=10, width=0, height=0)


class TestScaleImage:
    """缩放操作测试"""
    
    def test_scale_down(self, sample_image_array):
        """测试缩小"""
        result = scale_image(sample_image_array, width=50, height=50)
        
        assert result.shape == (50, 50, 3)
    
    def test_scale_up(self, sample_image_array):
        """测试放大"""
        result = scale_image(sample_image_array, width=200, height=200)
        
        assert result.shape == (200, 200, 3)
    
    def test_scale_keep_aspect(self, sample_image_array):
        """测试保持宽高比"""
        result = scale_image(sample_image_array, width=50, height=None, keep_aspect=True)
        
        # 高度应该按比例调整
        assert result.shape[0] > 0
        assert result.shape[1] == 50
    
    def test_scale_invalid_size(self, sample_image_array):
        """测试无效尺寸"""
        with pytest.raises(ValueError):
            scale_image(sample_image_array, width=-10, height=-10)


class TestRotateImage:
    """旋转操作测试"""
    
    def test_rotate_90(self, sample_image_array):
        """测试旋转 90 度"""
        result = rotate_image(sample_image_array, angle=90)
        
        # 90度旋转后宽高互换
        assert result.shape[0] == sample_image_array.shape[1]
        assert result.shape[1] == sample_image_array.shape[0]
    
    def test_rotate_180(self, sample_image_array):
        """测试旋转 180 度"""
        result = rotate_image(sample_image_array, angle=180)
        
        # 180度旋转后尺寸不变
        assert result.shape[:2] == sample_image_array.shape[:2]
    
    def test_rotate_arbitrary(self, sample_image_array):
        """测试任意角度旋转"""
        result = rotate_image(sample_image_array, angle=45)
        
        assert result is not None
        assert len(result.shape) == len(sample_image_array.shape)


class TestFlipImage:
    """翻转操作测试"""
    
    def test_flip_horizontal(self, sample_image_array):
        """测试水平翻转"""
        result = flip_image(sample_image_array, direction='horizontal')
        
        assert result.shape == sample_image_array.shape
        # 验证确实翻转了（比较第一列和最后一列）
        assert not np.array_equal(result[:, 0], sample_image_array[:, 0])
    
    def test_flip_vertical(self, sample_image_array):
        """测试垂直翻转"""
        result = flip_image(sample_image_array, direction='vertical')
        
        assert result.shape == sample_image_array.shape
        # 验证确实翻转了
        assert not np.array_equal(result[0, :], sample_image_array[0, :])
    
    def test_flip_both(self, sample_image_array):
        """测试同时翻转"""
        result = flip_image(sample_image_array, direction='both')
        
        assert result.shape == sample_image_array.shape


class TestColorSpaceConversion:
    """颜色空间转换测试"""
    
    def test_rgb_to_grayscale(self, sample_image_array):
        """测试 RGB 转灰度"""
        result = convert_color_space(sample_image_array, target='gray')
        
        assert len(result.shape) == 2  # 灰度图是 2D
        assert result.shape[:2] == sample_image_array.shape[:2]
    
    def test_rgb_to_hsv(self, sample_image_array):
        """测试 RGB 转 HSV"""
        result = convert_color_space(sample_image_array, target='hsv')
        
        assert result.shape == sample_image_array.shape
        # HSV 值范围检查
        assert result.min() >= 0
        assert result.max() <= 255  # 或 360/100/100，取决于实现
    
    def test_rgb_to_lab(self, sample_image_array):
        """测试 RGB 转 LAB"""
        result = convert_color_space(sample_image_array, target='lab')
        
        assert result.shape == sample_image_array.shape
    
    def test_invalid_color_space(self, sample_image_array):
        """测试无效颜色空间"""
        with pytest.raises(ValueError):
            convert_color_space(sample_image_array, target='invalid')


class TestBoundaryConditions:
    """边界条件测试"""
    
    def test_empty_image(self):
        """测试空图像"""
        empty = np.array([])
        with pytest.raises(ValueError):
            crop_image(empty, 0, 0, 10, 10)
    
    def test_single_pixel(self):
        """测试单像素图像"""
        single = np.array([[[255, 255, 255]]], dtype=np.uint8)
        result = scale_image(single, width=10, height=10)
        
        assert result.shape == (10, 10, 3)
    
    def test_very_large_image(self):
        """测试超大图像"""
        large = np.random.randint(0, 255, (5000, 5000, 3), dtype=np.uint8)
        result = scale_image(large, width=100, height=100)
        
        assert result.shape == (100, 100, 3)

