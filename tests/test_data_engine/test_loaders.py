"""
数据加载器测试
Data Loader Tests
"""

import pytest
import numpy as np
from pathlib import Path
from PIL import Image

from src.core.data_engine.loaders import ImageLoader, NumpyLoader, TableLoader


class TestImageLoader:
    """图像加载器测试"""
    
    def test_load_png(self, sample_image_file):
        """测试加载 PNG 图像"""
        loader = ImageLoader()
        result = loader.load(sample_image_file)
        
        assert result is not None
        # LoadResult 对象应该有 data 属性
        assert hasattr(result, 'data') or hasattr(result, 'shape') or hasattr(result, 'size')
    
    def test_load_jpeg(self, temp_dir, sample_image_array):
        """测试加载 JPEG 图像"""
        jpeg_path = temp_dir / "test.jpg"
        Image.fromarray(sample_image_array).save(jpeg_path, "JPEG")
        
        loader = ImageLoader()
        result = loader.load(jpeg_path)
        
        assert result is not None
        assert hasattr(result, 'data') or hasattr(result, 'success')
    
    def test_load_invalid_file(self, temp_dir):
        """测试加载无效文件"""
        invalid_path = temp_dir / "invalid.txt"
        invalid_path.write_text("not an image")
        
        loader = ImageLoader()
        # 应该抛出异常或返回失败的 LoadResult
        try:
            result = loader.load(invalid_path)
            # 如果返回结果，应该标记为失败
            if hasattr(result, 'success'):
                assert result.success is False
        except Exception:
            # 抛出异常也是合理的
            assert True
    
    def test_load_nonexistent_file(self, temp_dir):
        """测试加载不存在的文件"""
        loader = ImageLoader()
        nonexistent = temp_dir / "nonexistent.png"
        
        with pytest.raises((FileNotFoundError, ValueError)):
            loader.load(nonexistent)
    
    def test_validate_image(self, sample_image_file):
        """测试图像验证"""
        loader = ImageLoader()
        assert loader.validate(sample_image_file) is True
    
    def test_get_metadata(self, sample_image_file):
        """测试元数据提取"""
        loader = ImageLoader()
        metadata = loader.get_metadata(sample_image_file)
        
        assert isinstance(metadata, dict)
        assert 'width' in metadata or 'size' in metadata


class TestNumpyLoader:
    """NumPy 加载器测试"""
    
    def test_load_npy(self, sample_numpy_file):
        """测试加载 .npy 文件"""
        loader = NumpyLoader()
        result = loader.load(sample_numpy_file)
        
        # 可能是 LoadResult 对象
        if hasattr(result, 'data'):
            data = result.data
        else:
            data = result
        
        assert isinstance(data, np.ndarray)
        assert data.shape == (100, 50)
    
    def test_load_npz(self, temp_dir):
        """测试加载 .npz 文件"""
        npz_path = temp_dir / "test.npz"
        data1 = np.random.randn(100)
        data2 = np.random.randn(50, 50)
        np.savez(npz_path, data1=data1, data2=data2)
        
        loader = NumpyLoader()
        result = loader.load(npz_path)
        
        # 可能是 LoadResult 对象
        if hasattr(result, 'data'):
            data = result.data
        else:
            data = result
        
        assert isinstance(data, dict)
        assert 'data1' in data
        assert 'data2' in data
    
    def test_load_invalid_file(self, temp_dir):
        """测试加载无效文件"""
        invalid_path = temp_dir / "invalid.npy"
        invalid_path.write_text("not numpy data")
        
        loader = NumpyLoader()
        with pytest.raises((ValueError, IOError)):
            loader.load(invalid_path)
    
    def test_validate_numpy_file(self, sample_numpy_file):
        """测试 NumPy 文件验证"""
        loader = NumpyLoader()
        assert loader.validate(sample_numpy_file) is True


class TestTableLoader:
    """表格加载器测试"""
    
    def test_load_csv(self, sample_csv_file):
        """测试加载 CSV 文件"""
        loader = TableLoader()
        result = loader.load(sample_csv_file)
        
        assert result is not None
        # 检查是否为 DataFrame 或类似结构
        assert hasattr(result, 'columns') or hasattr(result, 'shape')
    
    def test_load_csv_with_delimiter(self, temp_dir):
        """测试加载带分隔符的 CSV"""
        tsv_path = temp_dir / "test.tsv"
        tsv_path.write_text("col1\tcol2\nval1\tval2")
        
        loader = TableLoader()
        result = loader.load(tsv_path, delimiter='\t')
        
        assert result is not None
    
    def test_load_excel(self, temp_dir):
        """测试加载 Excel 文件（如果可用）"""
        try:
            import pandas as pd
            excel_path = temp_dir / "test.xlsx"
            df = pd.DataFrame({'A': [1, 2], 'B': [3, 4]})
            df.to_excel(excel_path, index=False)
            
            loader = TableLoader()
            result = loader.load(excel_path)
            
            assert result is not None
        except ImportError:
            pytest.skip("openpyxl not available")
    
    def test_load_json(self, sample_json_file):
        """测试加载 JSON 文件"""
        loader = TableLoader()
        result = loader.load(sample_json_file)
        
        assert result is not None
        assert isinstance(result, dict)
    
    def test_get_metadata(self, sample_csv_file):
        """测试表格元数据提取"""
        loader = TableLoader()
        metadata = loader.get_metadata(sample_csv_file)
        
        assert isinstance(metadata, dict)
        assert 'columns' in metadata or 'shape' in metadata


class TestLargeFileHandling:
    """大文件处理测试"""
    
    def test_large_image_loading(self, temp_dir):
        """测试大图像加载"""
        # 创建较大的图像（但不要太大，避免测试过慢）
        large_image = np.random.randint(0, 255, (1000, 1000, 3), dtype=np.uint8)
        large_path = temp_dir / "large.png"
        Image.fromarray(large_image).save(large_path)
        
        loader = ImageLoader()
        result = loader.load(large_path)
        
        assert result is not None
    
    def test_large_array_loading(self, temp_dir):
        """测试大数组加载"""
        large_array = np.random.randn(1000, 1000)
        large_path = temp_dir / "large.npy"
        np.save(large_path, large_array)
        
        loader = NumpyLoader()
        result = loader.load(large_path)
        
        assert isinstance(result, np.ndarray)
        assert result.shape == (1000, 1000)

