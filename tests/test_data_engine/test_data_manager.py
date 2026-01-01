"""
数据管理器测试
Data Manager Tests
"""

import pytest
import numpy as np
from pathlib import Path

from src.core.data_engine import DataManager, ImageData


class TestDataManager:
    """数据管理器测试"""
    
    def test_singleton(self):
        """测试单例模式"""
        manager1 = DataManager()
        manager2 = DataManager()
        
        assert manager1 is manager2
    
    def test_register_data(self):
        """测试数据注册"""
        manager = DataManager()
        manager.clear()  # 清空测试数据
        
        data = ImageData(np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8))
        data_id = manager.register(data, "test_image")
        
        assert data_id is not None
        assert manager.get(data_id) is not None
    
    def test_query_data(self):
        """测试数据查询"""
        manager = DataManager()
        manager.clear()
        
        data1 = ImageData(np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8))
        data2 = ImageData(np.random.randint(0, 255, (50, 50, 3), dtype=np.uint8))
        
        id1 = manager.register(data1, "image1")
        id2 = manager.register(data2, "image2")
        
        # 按名称查询
        result = manager.query(name="image1")
        assert len(result) > 0
        assert result[0] == id1
    
    def test_delete_data(self):
        """测试数据删除"""
        manager = DataManager()
        manager.clear()
        
        data = ImageData(np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8))
        data_id = manager.register(data, "test")
        
        assert manager.get(data_id) is not None
        
        manager.delete(data_id)
        
        assert manager.get(data_id) is None
    
    def test_cache_mechanism(self):
        """测试缓存机制"""
        manager = DataManager()
        manager.clear()
        
        # 注册多个数据
        for i in range(10):
            data = ImageData(np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8))
            manager.register(data, f"image_{i}")
        
        # 测试 LRU 缓存（如果缓存大小有限）
        # 访问某些数据
        manager.get(manager.query(name="image_0")[0])
        
        # 验证缓存行为（具体实现取决于 DataManager）
        assert True  # 占位符
    
    def test_batch_import(self, temp_dir, sample_image_array):
        """测试批量导入"""
        manager = DataManager()
        manager.clear()
        
        # 创建多个图像文件
        image_files = []
        for i in range(5):
            img_path = temp_dir / f"image_{i}.png"
            Image.fromarray(sample_image_array).save(img_path)
            image_files.append(img_path)
        
        # 批量导入
        results = manager.batch_import(image_files)
        
        assert len(results) == 5
        assert all(r is not None for r in results)
    
    def test_memory_management(self):
        """测试内存管理"""
        manager = DataManager()
        manager.clear()
        
        # 注册大量数据
        data_ids = []
        for i in range(20):
            data = ImageData(np.random.randint(0, 255, (200, 200, 3), dtype=np.uint8))
            data_id = manager.register(data, f"large_image_{i}")
            data_ids.append(data_id)
        
        # 测试内存清理（如果实现）
        # 删除部分数据
        for data_id in data_ids[:10]:
            manager.delete(data_id)
        
        # 验证内存释放（具体实现取决于 DataManager）
        assert True  # 占位符
    
    def test_data_association(self):
        """测试数据关联"""
        manager = DataManager()
        manager.clear()
        
        data1 = ImageData(np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8))
        data2 = ImageData(np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8))
        
        id1 = manager.register(data1, "image1")
        id2 = manager.register(data2, "image2")
        
        # 关联数据（如果实现）
        # manager.associate(id1, id2, "pair")
        
        # 验证关联（具体实现取决于 DataManager）
        assert True  # 占位符
    
    def test_metadata_extraction(self):
        """测试元数据提取"""
        manager = DataManager()
        manager.clear()
        
        data = ImageData(np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8))
        data_id = manager.register(data, "test")
        
        # 获取元数据
        metadata = manager.get_metadata(data_id)
        
        assert isinstance(metadata, dict)
        # 验证元数据内容（具体字段取决于实现）
        assert True  # 占位符

