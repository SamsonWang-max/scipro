"""
辅助函数模块
Helper functions module

提供各种通用的辅助函数
"""

import os
import hashlib
import platform
from pathlib import Path
from typing import Any, Optional, Union, List, Tuple
from datetime import datetime


def get_app_data_dir() -> Path:
    """
    获取应用程序数据目录
    
    Returns:
        应用数据目录路径
    """
    system = platform.system()
    
    if system == "Windows":
        base = Path(os.environ.get("APPDATA", ""))
    elif system == "Darwin":  # macOS
        base = Path.home() / "Library" / "Application Support"
    else:  # Linux
        base = Path.home() / ".local" / "share"
        
    app_dir = base / "SciVisPro"
    app_dir.mkdir(parents=True, exist_ok=True)
    
    return app_dir


def get_temp_dir() -> Path:
    """
    获取临时文件目录
    
    Returns:
        临时目录路径
    """
    temp_dir = get_app_data_dir() / "temp"
    temp_dir.mkdir(parents=True, exist_ok=True)
    return temp_dir


def get_cache_dir() -> Path:
    """
    获取缓存目录
    
    Returns:
        缓存目录路径
    """
    cache_dir = get_app_data_dir() / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir


def format_file_size(size_bytes: int) -> str:
    """
    格式化文件大小
    
    Args:
        size_bytes: 字节数
        
    Returns:
        格式化后的字符串
    """
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 ** 2:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 ** 3:
        return f"{size_bytes / 1024 ** 2:.1f} MB"
    else:
        return f"{size_bytes / 1024 ** 3:.2f} GB"


def format_datetime(dt: datetime, format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    格式化日期时间
    
    Args:
        dt: datetime 对象
        format_str: 格式字符串
        
    Returns:
        格式化后的字符串
    """
    return dt.strftime(format_str)


def generate_unique_id(prefix: str = "") -> str:
    """
    生成唯一标识符
    
    Args:
        prefix: 前缀
        
    Returns:
        唯一标识符
    """
    import uuid
    unique_id = str(uuid.uuid4()).replace("-", "")[:12]
    return f"{prefix}_{unique_id}" if prefix else unique_id


def calculate_file_hash(file_path: Union[str, Path], algorithm: str = "md5") -> str:
    """
    计算文件哈希值
    
    Args:
        file_path: 文件路径
        algorithm: 哈希算法 (md5, sha1, sha256)
        
    Returns:
        哈希值字符串
    """
    hasher = hashlib.new(algorithm)
    
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            hasher.update(chunk)
            
    return hasher.hexdigest()


def ensure_dir(path: Union[str, Path]) -> Path:
    """
    确保目录存在，不存在则创建
    
    Args:
        path: 目录路径
        
    Returns:
        目录路径对象
    """
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def safe_filename(filename: str, replacement: str = "_") -> str:
    """
    将文件名转换为安全的文件名
    
    Args:
        filename: 原始文件名
        replacement: 替换非法字符的字符
        
    Returns:
        安全的文件名
    """
    illegal_chars = '<>:"/\\|?*'
    for char in illegal_chars:
        filename = filename.replace(char, replacement)
    return filename.strip()


def clamp(value: float, min_val: float, max_val: float) -> float:
    """
    将值限制在指定范围内
    
    Args:
        value: 输入值
        min_val: 最小值
        max_val: 最大值
        
    Returns:
        限制后的值
    """
    return max(min_val, min(max_val, value))


def lerp(a: float, b: float, t: float) -> float:
    """
    线性插值
    
    Args:
        a: 起始值
        b: 结束值
        t: 插值参数 (0-1)
        
    Returns:
        插值结果
    """
    return a + (b - a) * t


def normalize(value: float, min_val: float, max_val: float) -> float:
    """
    归一化值到 0-1 范围
    
    Args:
        value: 输入值
        min_val: 最小值
        max_val: 最大值
        
    Returns:
        归一化后的值
    """
    if max_val == min_val:
        return 0.5
    return (value - min_val) / (max_val - min_val)


def get_file_extension(file_path: Union[str, Path]) -> str:
    """
    获取文件扩展名（小写，不含点号）
    
    Args:
        file_path: 文件路径
        
    Returns:
        扩展名字符串
    """
    return Path(file_path).suffix.lower().lstrip(".")


def is_image_file(file_path: Union[str, Path]) -> bool:
    """
    检查是否为图像文件
    
    Args:
        file_path: 文件路径
        
    Returns:
        是否为图像文件
    """
    image_extensions = {"png", "jpg", "jpeg", "gif", "bmp", "tiff", "tif", "webp", "svg"}
    return get_file_extension(file_path) in image_extensions


def is_data_file(file_path: Union[str, Path]) -> bool:
    """
    检查是否为数据文件
    
    Args:
        file_path: 文件路径
        
    Returns:
        是否为数据文件
    """
    data_extensions = {"csv", "xlsx", "xls", "json", "h5", "hdf5", "mat", "nc", "npy", "npz"}
    return get_file_extension(file_path) in data_extensions


class Singleton:
    """
    单例模式装饰器
    
    使用方法:
        @Singleton
        class MyClass:
            pass
    """
    
    def __init__(self, cls):
        self._cls = cls
        self._instance = None
        
    def __call__(self, *args, **kwargs):
        if self._instance is None:
            self._instance = self._cls(*args, **kwargs)
        return self._instance

