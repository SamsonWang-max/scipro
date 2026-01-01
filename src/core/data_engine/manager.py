"""
数据管理器
Data Manager

提供数据的注册、索引、查询、缓存等功能。
"""

import re
import threading
import weakref
from collections import OrderedDict
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional, Pattern, Tuple, Union
from uuid import uuid4

from .models.base import DataContainer, DataMetadata, DataType
from .loaders.base import LoaderRegistry, LoadResult, loader_registry


@dataclass
class DataBinding:
    """
    数据绑定关系
    
    Attributes:
        source_id: 源数据 ID
        target_id: 目标数据 ID
        binding_type: 绑定类型
        metadata: 绑定元数据
    """
    source_id: str
    target_id: str
    binding_type: str = "association"
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)


class LRUCache:
    """
    LRU 缓存
    
    使用 OrderedDict 实现的 LRU 缓存策略。
    """
    
    def __init__(self, max_size: int = 100, max_memory: int = 1024 * 1024 * 1024):
        """
        初始化缓存
        
        Args:
            max_size: 最大缓存数量
            max_memory: 最大内存占用（字节）
        """
        self._cache: OrderedDict[str, DataContainer] = OrderedDict()
        self._max_size = max_size
        self._max_memory = max_memory
        self._current_memory = 0
        self._lock = threading.Lock()
    
    def get(self, key: str) -> Optional[DataContainer]:
        """获取缓存项"""
        with self._lock:
            if key in self._cache:
                # 移动到末尾（最近使用）
                self._cache.move_to_end(key)
                return self._cache[key]
            return None
    
    def put(self, key: str, value: DataContainer) -> None:
        """添加缓存项"""
        with self._lock:
            # 如果已存在，先删除
            if key in self._cache:
                self._current_memory -= self._cache[key].size_bytes
                del self._cache[key]
            
            # 添加新项
            self._cache[key] = value
            self._current_memory += value.size_bytes
            
            # 移动到末尾
            self._cache.move_to_end(key)
            
            # 驱逐策略
            self._evict()
    
    def remove(self, key: str) -> bool:
        """移除缓存项"""
        with self._lock:
            if key in self._cache:
                self._current_memory -= self._cache[key].size_bytes
                del self._cache[key]
                return True
            return False
    
    def clear(self) -> None:
        """清空缓存"""
        with self._lock:
            self._cache.clear()
            self._current_memory = 0
    
    def _evict(self) -> None:
        """驱逐策略"""
        # 按数量驱逐
        while len(self._cache) > self._max_size:
            key, value = self._cache.popitem(last=False)
            self._current_memory -= value.size_bytes
        
        # 按内存驱逐
        while self._current_memory > self._max_memory and self._cache:
            key, value = self._cache.popitem(last=False)
            self._current_memory -= value.size_bytes
    
    @property
    def size(self) -> int:
        """缓存项数量"""
        return len(self._cache)
    
    @property
    def memory_usage(self) -> int:
        """内存占用"""
        return self._current_memory
    
    def contains(self, key: str) -> bool:
        """检查是否包含键"""
        return key in self._cache


class DataManager:
    """
    数据管理器
    
    单例模式，提供数据的注册、索引、查询、缓存等功能。
    
    Features:
        - 数据注册和索引
        - LRU 缓存管理
        - 数据关联绑定
        - 批量导入
        - 元数据自动提取
    
    Examples:
        >>> manager = DataManager()
        >>> 
        >>> # 注册数据
        >>> data_id = manager.register(image_data, name="sample")
        >>> 
        >>> # 查询数据
        >>> data = manager.get(data_id)
        >>> 
        >>> # 按名称查询
        >>> results = manager.query(name="sample")
        >>> 
        >>> # 批量导入
        >>> imported = manager.import_folder("./images", pattern="*.png")
    """
    
    _instance: Optional["DataManager"] = None
    _lock = threading.Lock()
    
    def __new__(cls) -> "DataManager":
        """单例模式"""
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._initialized = False
            return cls._instance
    
    def __init__(
        self,
        cache_size: int = 100,
        cache_memory: int = 2 * 1024 * 1024 * 1024,  # 2GB
    ):
        """
        初始化数据管理器
        
        Args:
            cache_size: 缓存最大数量
            cache_memory: 缓存最大内存
        """
        if self._initialized:
            return
        
        # 数据存储
        self._data: Dict[str, DataContainer] = {}
        
        # 索引
        self._name_index: Dict[str, List[str]] = {}  # name -> [id]
        self._type_index: Dict[DataType, List[str]] = {}  # type -> [id]
        self._tag_index: Dict[str, List[str]] = {}  # tag -> [id]
        self._path_index: Dict[str, str] = {}  # path -> id
        
        # 绑定关系
        self._bindings: Dict[str, List[DataBinding]] = {}  # source_id -> [binding]
        
        # 缓存
        self._cache = LRUCache(max_size=cache_size, max_memory=cache_memory)
        
        # 加载器注册表
        self._loader_registry = loader_registry
        
        # 锁
        self._lock = threading.Lock()
        
        self._initialized = True
    
    # ==================== 数据注册 ====================
    
    def register(
        self,
        data: DataContainer,
        name: Optional[str] = None,
        tags: Optional[List[str]] = None,
        cache: bool = True,
    ) -> str:
        """
        注册数据
        
        Args:
            data: 数据容器
            name: 数据名称
            tags: 标签列表
            cache: 是否加入缓存
            
        Returns:
            数据 ID
        """
        with self._lock:
            data_id = data.id
            
            # 设置名称
            if name:
                data.name = name
            
            # 添加标签
            if tags:
                data.metadata.tags.extend(tags)
            
            # 存储数据
            self._data[data_id] = data
            
            # 更新索引
            self._update_indices(data_id, data)
            
            # 加入缓存
            if cache:
                self._cache.put(data_id, data)
            
            return data_id
    
    def unregister(self, data_id: str) -> bool:
        """
        注销数据
        
        Args:
            data_id: 数据 ID
            
        Returns:
            是否成功
        """
        with self._lock:
            if data_id not in self._data:
                return False
            
            data = self._data[data_id]
            
            # 移除索引
            self._remove_from_indices(data_id, data)
            
            # 移除绑定
            if data_id in self._bindings:
                del self._bindings[data_id]
            
            # 移除缓存
            self._cache.remove(data_id)
            
            # 移除数据
            del self._data[data_id]
            
            return True
    
    def _update_indices(self, data_id: str, data: DataContainer) -> None:
        """更新索引"""
        # 名称索引
        name = data.name
        if name:
            if name not in self._name_index:
                self._name_index[name] = []
            if data_id not in self._name_index[name]:
                self._name_index[name].append(data_id)
        
        # 类型索引
        data_type = data.data_type
        if data_type not in self._type_index:
            self._type_index[data_type] = []
        if data_id not in self._type_index[data_type]:
            self._type_index[data_type].append(data_id)
        
        # 标签索引
        for tag in data.metadata.tags:
            if tag not in self._tag_index:
                self._tag_index[tag] = []
            if data_id not in self._tag_index[tag]:
                self._tag_index[tag].append(data_id)
        
        # 路径索引
        source_path = data.metadata.source_path
        if source_path:
            self._path_index[source_path] = data_id
    
    def _remove_from_indices(self, data_id: str, data: DataContainer) -> None:
        """从索引中移除"""
        # 名称索引
        name = data.name
        if name and name in self._name_index:
            if data_id in self._name_index[name]:
                self._name_index[name].remove(data_id)
            if not self._name_index[name]:
                del self._name_index[name]
        
        # 类型索引
        data_type = data.data_type
        if data_type in self._type_index:
            if data_id in self._type_index[data_type]:
                self._type_index[data_type].remove(data_id)
            if not self._type_index[data_type]:
                del self._type_index[data_type]
        
        # 标签索引
        for tag in data.metadata.tags:
            if tag in self._tag_index:
                if data_id in self._tag_index[tag]:
                    self._tag_index[tag].remove(data_id)
                if not self._tag_index[tag]:
                    del self._tag_index[tag]
        
        # 路径索引
        source_path = data.metadata.source_path
        if source_path and source_path in self._path_index:
            del self._path_index[source_path]
    
    # ==================== 数据查询 ====================
    
    def get(self, data_id: str) -> Optional[DataContainer]:
        """
        获取数据
        
        Args:
            data_id: 数据 ID
            
        Returns:
            数据容器
        """
        # 先查缓存
        cached = self._cache.get(data_id)
        if cached is not None:
            return cached
        
        # 查数据存储
        data = self._data.get(data_id)
        if data is not None:
            self._cache.put(data_id, data)
        
        return data
    
    def get_by_name(self, name: str) -> List[DataContainer]:
        """
        按名称获取数据
        
        Args:
            name: 数据名称
            
        Returns:
            数据容器列表
        """
        data_ids = self._name_index.get(name, [])
        return [self.get(did) for did in data_ids if self.get(did)]
    
    def get_by_type(self, data_type: DataType) -> List[DataContainer]:
        """
        按类型获取数据
        
        Args:
            data_type: 数据类型
            
        Returns:
            数据容器列表
        """
        data_ids = self._type_index.get(data_type, [])
        return [self.get(did) for did in data_ids if self.get(did)]
    
    def get_by_tag(self, tag: str) -> List[DataContainer]:
        """
        按标签获取数据
        
        Args:
            tag: 标签
            
        Returns:
            数据容器列表
        """
        data_ids = self._tag_index.get(tag, [])
        return [self.get(did) for did in data_ids if self.get(did)]
    
    def get_by_path(self, path: str) -> Optional[DataContainer]:
        """
        按路径获取数据
        
        Args:
            path: 文件路径
            
        Returns:
            数据容器
        """
        data_id = self._path_index.get(path)
        if data_id:
            return self.get(data_id)
        return None
    
    def query(
        self,
        name: Optional[str] = None,
        data_type: Optional[DataType] = None,
        tags: Optional[List[str]] = None,
        filter_func: Optional[Callable[[DataContainer], bool]] = None,
    ) -> List[DataContainer]:
        """
        查询数据
        
        Args:
            name: 名称过滤
            data_type: 类型过滤
            tags: 标签过滤
            filter_func: 自定义过滤函数
            
        Returns:
            符合条件的数据列表
        """
        # 获取候选 ID
        candidate_ids = set(self._data.keys())
        
        # 名称过滤
        if name:
            name_ids = set(self._name_index.get(name, []))
            candidate_ids &= name_ids
        
        # 类型过滤
        if data_type:
            type_ids = set(self._type_index.get(data_type, []))
            candidate_ids &= type_ids
        
        # 标签过滤
        if tags:
            for tag in tags:
                tag_ids = set(self._tag_index.get(tag, []))
                candidate_ids &= tag_ids
        
        # 获取数据
        results = []
        for data_id in candidate_ids:
            data = self.get(data_id)
            if data is not None:
                if filter_func is None or filter_func(data):
                    results.append(data)
        
        return results
    
    def search(
        self,
        pattern: Union[str, Pattern],
        field: str = "name",
    ) -> List[DataContainer]:
        """
        正则搜索
        
        Args:
            pattern: 正则模式
            field: 搜索字段 (name, tags, source_path)
            
        Returns:
            匹配的数据列表
        """
        if isinstance(pattern, str):
            pattern = re.compile(pattern)
        
        results = []
        
        for data in self._data.values():
            if field == "name":
                if pattern.search(data.name or ""):
                    results.append(data)
            elif field == "tags":
                for tag in data.metadata.tags:
                    if pattern.search(tag):
                        results.append(data)
                        break
            elif field == "source_path":
                path = data.metadata.source_path or ""
                if pattern.search(path):
                    results.append(data)
        
        return results
    
    def exists(self, data_id: str) -> bool:
        """检查数据是否存在"""
        return data_id in self._data
    
    def count(self, data_type: Optional[DataType] = None) -> int:
        """
        统计数据数量
        
        Args:
            data_type: 可选的类型过滤
            
        Returns:
            数量
        """
        if data_type is None:
            return len(self._data)
        return len(self._type_index.get(data_type, []))
    
    def list_all(self) -> List[str]:
        """列出所有数据 ID"""
        return list(self._data.keys())
    
    def iter_all(self) -> Iterator[DataContainer]:
        """迭代所有数据"""
        for data_id in self._data:
            yield self.get(data_id)
    
    # ==================== 数据绑定 ====================
    
    def bind(
        self,
        source_id: str,
        target_id: str,
        binding_type: str = "association",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """
        绑定数据关系
        
        Args:
            source_id: 源数据 ID
            target_id: 目标数据 ID
            binding_type: 绑定类型 (association, parent-child, reference)
            metadata: 绑定元数据
            
        Returns:
            是否成功
        """
        if source_id not in self._data or target_id not in self._data:
            return False
        
        binding = DataBinding(
            source_id=source_id,
            target_id=target_id,
            binding_type=binding_type,
            metadata=metadata or {},
        )
        
        if source_id not in self._bindings:
            self._bindings[source_id] = []
        
        self._bindings[source_id].append(binding)
        return True
    
    def unbind(
        self,
        source_id: str,
        target_id: Optional[str] = None,
    ) -> int:
        """
        解除绑定
        
        Args:
            source_id: 源数据 ID
            target_id: 目标数据 ID（None 表示解除所有）
            
        Returns:
            解除的绑定数量
        """
        if source_id not in self._bindings:
            return 0
        
        if target_id is None:
            count = len(self._bindings[source_id])
            del self._bindings[source_id]
            return count
        else:
            original_count = len(self._bindings[source_id])
            self._bindings[source_id] = [
                b for b in self._bindings[source_id]
                if b.target_id != target_id
            ]
            return original_count - len(self._bindings[source_id])
    
    def get_bindings(
        self,
        source_id: str,
        binding_type: Optional[str] = None,
    ) -> List[DataBinding]:
        """
        获取绑定关系
        
        Args:
            source_id: 源数据 ID
            binding_type: 可选的类型过滤
            
        Returns:
            绑定列表
        """
        bindings = self._bindings.get(source_id, [])
        
        if binding_type:
            bindings = [b for b in bindings if b.binding_type == binding_type]
        
        return bindings
    
    def get_bound_data(
        self,
        source_id: str,
        binding_type: Optional[str] = None,
    ) -> List[DataContainer]:
        """
        获取绑定的数据
        
        Args:
            source_id: 源数据 ID
            binding_type: 可选的类型过滤
            
        Returns:
            绑定的数据列表
        """
        bindings = self.get_bindings(source_id, binding_type)
        results = []
        
        for binding in bindings:
            data = self.get(binding.target_id)
            if data is not None:
                results.append(data)
        
        return results
    
    # ==================== 批量导入 ====================
    
    def import_file(
        self,
        file_path: Union[str, Path],
        name: Optional[str] = None,
        tags: Optional[List[str]] = None,
        **loader_kwargs
    ) -> Optional[str]:
        """
        导入单个文件
        
        Args:
            file_path: 文件路径
            name: 数据名称
            tags: 标签
            **loader_kwargs: 加载器参数
            
        Returns:
            数据 ID，失败返回 None
        """
        # 检查是否已导入
        path_str = str(Path(file_path).absolute())
        existing = self.get_by_path(path_str)
        if existing:
            return existing.id
        
        # 加载文件
        result = self._loader_registry.load(file_path, **loader_kwargs)
        
        if not result.success or result.data is None:
            return None
        
        # 注册数据
        data_name = name or Path(file_path).stem
        return self.register(result.data, name=data_name, tags=tags)
    
    def import_folder(
        self,
        folder_path: Union[str, Path],
        pattern: str = "*",
        recursive: bool = False,
        tags: Optional[List[str]] = None,
        progress_callback: Optional[Callable[[int, int, str], None]] = None,
        **loader_kwargs
    ) -> List[str]:
        """
        批量导入文件夹
        
        Args:
            folder_path: 文件夹路径
            pattern: glob 模式
            recursive: 是否递归
            tags: 标签
            progress_callback: 进度回调 (current, total, file_path)
            **loader_kwargs: 加载器参数
            
        Returns:
            导入的数据 ID 列表
        """
        folder = Path(folder_path)
        
        if not folder.exists() or not folder.is_dir():
            return []
        
        # 获取文件列表
        if recursive:
            files = list(folder.rglob(pattern))
        else:
            files = list(folder.glob(pattern))
        
        # 过滤出支持的文件
        supported_exts = set(self._loader_registry.get_supported_extensions())
        files = [f for f in files if f.is_file() and f.suffix.lower().lstrip(".") in supported_exts]
        
        imported_ids = []
        total = len(files)
        
        for i, file_path in enumerate(files):
            if progress_callback:
                progress_callback(i + 1, total, str(file_path))
            
            data_id = self.import_file(file_path, tags=tags, **loader_kwargs)
            if data_id:
                imported_ids.append(data_id)
        
        return imported_ids
    
    def import_batch(
        self,
        file_paths: List[Union[str, Path]],
        tags: Optional[List[str]] = None,
        progress_callback: Optional[Callable[[int, int, str], None]] = None,
        **loader_kwargs
    ) -> List[str]:
        """
        批量导入文件列表
        
        Args:
            file_paths: 文件路径列表
            tags: 标签
            progress_callback: 进度回调
            **loader_kwargs: 加载器参数
            
        Returns:
            导入的数据 ID 列表
        """
        imported_ids = []
        total = len(file_paths)
        
        for i, file_path in enumerate(file_paths):
            if progress_callback:
                progress_callback(i + 1, total, str(file_path))
            
            data_id = self.import_file(file_path, tags=tags, **loader_kwargs)
            if data_id:
                imported_ids.append(data_id)
        
        return imported_ids
    
    # ==================== 缓存管理 ====================
    
    def clear_cache(self) -> None:
        """清空缓存"""
        self._cache.clear()
    
    def get_cache_info(self) -> Dict[str, Any]:
        """获取缓存信息"""
        return {
            "size": self._cache.size,
            "memory_usage": self._cache.memory_usage,
            "memory_usage_mb": self._cache.memory_usage / 1024 / 1024,
        }
    
    # ==================== 统计信息 ====================
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        type_counts = {
            t.name: len(ids) for t, ids in self._type_index.items()
        }
        
        total_memory = sum(
            data.size_bytes for data in self._data.values()
        )
        
        return {
            "total_count": len(self._data),
            "type_counts": type_counts,
            "total_memory_bytes": total_memory,
            "total_memory_mb": total_memory / 1024 / 1024,
            "unique_names": len(self._name_index),
            "unique_tags": len(self._tag_index),
            "binding_count": sum(len(b) for b in self._bindings.values()),
            "cache": self.get_cache_info(),
        }
    
    def get_summary(self) -> str:
        """获取摘要信息"""
        stats = self.get_statistics()
        
        lines = [
            "=== DataManager 统计 ===",
            f"总数据量: {stats['total_count']}",
            f"总内存: {stats['total_memory_mb']:.2f} MB",
            f"类型分布: {stats['type_counts']}",
            f"唯一名称: {stats['unique_names']}",
            f"标签数: {stats['unique_tags']}",
            f"绑定关系: {stats['binding_count']}",
            f"缓存项: {stats['cache']['size']}",
            f"缓存内存: {stats['cache']['memory_usage_mb']:.2f} MB",
        ]
        
        return "\n".join(lines)
    
    # ==================== 清理 ====================
    
    def clear(self) -> None:
        """清空所有数据"""
        with self._lock:
            self._data.clear()
            self._name_index.clear()
            self._type_index.clear()
            self._tag_index.clear()
            self._path_index.clear()
            self._bindings.clear()
            self._cache.clear()
    
    def reset(self) -> None:
        """重置管理器"""
        self.clear()

