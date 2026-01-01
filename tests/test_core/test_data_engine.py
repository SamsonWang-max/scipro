"""
数据引擎测试
Data Engine Tests
"""

import pytest
import numpy as np
import pandas as pd

from src.core.data_engine import DataEngine, DataInfo


class TestDataEngine:
    """数据引擎测试类"""
    
    @pytest.fixture
    def engine(self):
        """创建数据引擎实例"""
        return DataEngine()
        
    @pytest.fixture
    def sample_dataframe(self):
        """创建示例 DataFrame"""
        return pd.DataFrame({
            "x": [1, 2, 3, 4, 5],
            "y": [2, 4, 6, 8, 10],
            "z": [1.1, 2.2, 3.3, 4.4, 5.5],
        })
        
    @pytest.fixture
    def sample_array(self):
        """创建示例数组"""
        return np.array([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
        
    def test_add_dataset_dataframe(self, engine, sample_dataframe):
        """测试添加 DataFrame 数据集"""
        engine.add_dataset("test_df", sample_dataframe)
        
        assert "test_df" in engine.dataset_names
        assert engine.get_dataset("test_df") is not None
        
    def test_add_dataset_array(self, engine, sample_array):
        """测试添加数组数据集"""
        engine.add_dataset("test_arr", sample_array)
        
        assert "test_arr" in engine.dataset_names
        
    def test_get_info(self, engine, sample_dataframe):
        """测试获取数据集信息"""
        engine.add_dataset("test", sample_dataframe)
        info = engine.get_info("test")
        
        assert isinstance(info, DataInfo)
        assert info.name == "test"
        assert info.shape == (5, 3)
        assert info.columns == ["x", "y", "z"]
        
    def test_remove_dataset(self, engine, sample_dataframe):
        """测试移除数据集"""
        engine.add_dataset("test", sample_dataframe)
        engine.remove_dataset("test")
        
        assert "test" not in engine.dataset_names
        
    def test_remove_nonexistent_dataset(self, engine):
        """测试移除不存在的数据集"""
        with pytest.raises(KeyError):
            engine.remove_dataset("nonexistent")
            
    def test_unique_name_generation(self, engine, sample_dataframe):
        """测试唯一名称生成"""
        engine.add_dataset("test", sample_dataframe)
        engine.add_dataset("test", sample_dataframe)
        
        assert "test" in engine.dataset_names
        assert "test_1" in engine.dataset_names
        
    def test_transform(self, engine, sample_dataframe):
        """测试数据转换"""
        engine.add_dataset("original", sample_dataframe)
        
        result_name = engine.transform(
            "original",
            lambda df: df * 2,
            new_name="doubled"
        )
        
        assert result_name == "doubled"
        doubled = engine.get_dataset("doubled")
        assert doubled["x"].tolist() == [2, 4, 6, 8, 10]
        
    def test_clear(self, engine, sample_dataframe, sample_array):
        """测试清除所有数据集"""
        engine.add_dataset("df", sample_dataframe)
        engine.add_dataset("arr", sample_array)
        
        engine.clear()
        
        assert len(engine.dataset_names) == 0


class TestDataInfo:
    """数据信息测试类"""
    
    def test_data_info_creation(self):
        """测试数据信息创建"""
        info = DataInfo(
            name="test",
            shape=(100, 10),
            dtype="float64",
            size_bytes=8000,
            columns=["a", "b", "c"],
        )
        
        assert info.name == "test"
        assert info.shape == (100, 10)
        assert len(info.columns) == 3

