"""
pytest 配置文件
Pytest Configuration

提供测试 fixtures 和工具函数
"""

import pytest
import numpy as np
from pathlib import Path
import tempfile
import shutil
from PIL import Image
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt

from src.utils.logger import get_logger

logger = get_logger(__name__)


@pytest.fixture(scope="session")
def temp_dir():
    """临时目录 fixture"""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    shutil.rmtree(temp_path, ignore_errors=True)


@pytest.fixture
def sample_image_array():
    """生成示例图像数组"""
    # 生成 100x100 的 RGB 图像
    img = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
    return img


@pytest.fixture
def sample_grayscale_array():
    """生成示例灰度图像数组"""
    img = np.random.randint(0, 255, (100, 100), dtype=np.uint8)
    return img


@pytest.fixture
def sample_pil_image(sample_image_array):
    """生成示例 PIL Image"""
    return Image.fromarray(sample_image_array)


@pytest.fixture
def sample_qpixmap(sample_image_array):
    """生成示例 QPixmap"""
    from PyQt6.QtGui import QImage
    height, width, channels = sample_image_array.shape
    qimage = QImage(sample_image_array.data, width, height, width * 3, QImage.Format.Format_RGB888)
    return QPixmap.fromImage(qimage)


@pytest.fixture
def sample_dataframe():
    """生成示例 DataFrame"""
    import pandas as pd
    return pd.DataFrame({
        'x': np.random.randn(100),
        'y': np.random.randn(100),
        'label': np.random.choice(['A', 'B', 'C'], 100)
    })


@pytest.fixture
def sample_table_data():
    """生成示例表格数据"""
    return {
        'methods': ['Method A', 'Method B', 'Method C'],
        'metrics': ['Accuracy', 'Precision', 'Recall'],
        'values': np.random.rand(3, 3)
    }


@pytest.fixture
def mock_data_source():
    """Mock 数据源"""
    class MockDataSource:
        def __init__(self, data):
            self.data = data
        
        def get_data(self):
            return self.data
    
    return MockDataSource


@pytest.fixture
def sample_image_file(temp_dir, sample_pil_image):
    """创建示例图像文件"""
    image_path = temp_dir / "test_image.png"
    sample_pil_image.save(image_path)
    return image_path


@pytest.fixture
def sample_csv_file(temp_dir):
    """创建示例 CSV 文件"""
    import pandas as pd
    csv_path = temp_dir / "test_data.csv"
    df = pd.DataFrame({
        'col1': [1, 2, 3],
        'col2': [4, 5, 6],
        'col3': ['a', 'b', 'c']
    })
    df.to_csv(csv_path, index=False)
    return csv_path


@pytest.fixture
def sample_json_file(temp_dir):
    """创建示例 JSON 文件"""
    import json
    json_path = temp_dir / "test_data.json"
    data = {
        'key1': 'value1',
        'key2': [1, 2, 3],
        'key3': {'nested': 'data'}
    }
    with open(json_path, 'w') as f:
        json.dump(data, f)
    return json_path


@pytest.fixture
def sample_hdf5_file(temp_dir):
    """创建示例 HDF5 文件"""
    try:
        import h5py
        h5_path = temp_dir / "test_data.h5"
        with h5py.File(h5_path, 'w') as f:
            f.create_dataset('data', data=np.random.randn(100, 50))
        return h5_path
    except ImportError:
        pytest.skip("h5py not available")


@pytest.fixture
def sample_numpy_file(temp_dir):
    """创建示例 NumPy 文件"""
    npy_path = temp_dir / "test_data.npy"
    data = np.random.randn(100, 50)
    np.save(npy_path, data)
    return npy_path


@pytest.fixture
def sample_3d_volume():
    """生成示例 3D 体数据"""
    return np.random.randint(0, 255, (50, 50, 50), dtype=np.uint8)


@pytest.fixture
def sample_time_series():
    """生成示例时间序列数据"""
    t = np.linspace(0, 10, 100)
    y = np.sin(t) + np.random.randn(100) * 0.1
    return {'time': t, 'value': y}


@pytest.fixture
def sample_classification_data():
    """生成示例分类数据"""
    y_true = np.random.choice([0, 1], 100)
    y_pred = np.random.choice([0, 1], 100)
    y_score = np.random.rand(100)
    return {
        'y_true': y_true,
        'y_pred': y_pred,
        'y_score': y_score
    }


@pytest.fixture
def sample_regression_data():
    """生成示例回归数据"""
    y_true = np.random.randn(100)
    y_pred = y_true + np.random.randn(100) * 0.1
    return {
        'y_true': y_true,
        'y_pred': y_pred
    }


@pytest.fixture
def sample_segmentation_data():
    """生成示例分割数据"""
    mask_true = np.random.randint(0, 3, (100, 100), dtype=np.uint8)
    mask_pred = np.random.randint(0, 3, (100, 100), dtype=np.uint8)
    return {
        'mask_true': mask_true,
        'mask_pred': mask_pred
    }


@pytest.fixture(autouse=True)
def setup_logging():
    """设置测试日志"""
    import logging
    logging.basicConfig(level=logging.WARNING)  # 测试时只显示警告和错误
    yield
    # 清理（如果需要）


@pytest.fixture
def mock_file_system(temp_dir):
    """Mock 文件系统"""
    class MockFileSystem:
        def __init__(self, base_path):
            self.base_path = Path(base_path)
        
        def create_file(self, path, content=None):
            file_path = self.base_path / path
            file_path.parent.mkdir(parents=True, exist_ok=True)
            if content:
                file_path.write_text(content)
            else:
                file_path.touch()
            return file_path
        
        def create_dir(self, path):
            dir_path = self.base_path / path
            dir_path.mkdir(parents=True, exist_ok=True)
            return dir_path
    
    return MockFileSystem(temp_dir)
