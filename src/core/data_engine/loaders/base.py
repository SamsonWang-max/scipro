"""
加载器基类
Loader Base Class

定义数据加载器的通用接口和注册机制。
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Type, Union
import asyncio
from concurrent.futures import ThreadPoolExecutor

from ..models.base import DataContainer, DataMetadata


class LoaderError(Exception):
    """加载器异常"""
    pass


class FileNotSupportedError(LoaderError):
    """文件格式不支持"""
    pass


class FileCorruptedError(LoaderError):
    """文件损坏"""
    pass


class FileTooLargeError(LoaderError):
    """文件过大"""
    pass


@dataclass
class LoadResult:
    """
    加载结果
    
    Attributes:
        success: 是否成功
        data: 加载的数据容器
        metadata: 元数据
        file_path: 文件路径
        error: 错误信息
        warnings: 警告列表
        load_time: 加载耗时（秒）
    """
    success: bool
    data: Optional[DataContainer] = None
    metadata: Optional[DataMetadata] = None
    file_path: Optional[str] = None
    error: Optional[str] = None
    warnings: List[str] = field(default_factory=list)
    load_time: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "file_path": self.file_path,
            "error": self.error,
            "warnings": self.warnings,
            "load_time": self.load_time,
        }


class BaseLoader(ABC):
    """
    加载器基类
    
    所有数据加载器的抽象基类，定义统一的接口。
    
    子类需要实现:
        - supported_extensions: 支持的文件扩展名列表
        - load(): 同步加载方法
        - validate(): 文件验证方法
        - get_metadata(): 元数据提取方法
    """
    
    # 默认线程池
    _executor = ThreadPoolExecutor(max_workers=4)
    
    def __init__(self, **options):
        """
        初始化加载器
        
        Args:
            **options: 加载器选项
        """
        self._options = options
        self._max_file_size = options.get("max_file_size", 10 * 1024 * 1024 * 1024)  # 10GB
    
    @property
    @abstractmethod
    def supported_extensions(self) -> List[str]:
        """
        支持的文件扩展名列表
        
        Returns:
            扩展名列表（小写，不含点号）
        """
        pass
    
    @property
    def name(self) -> str:
        """加载器名称"""
        return self.__class__.__name__
    
    @property
    def description(self) -> str:
        """加载器描述"""
        return f"{self.name} - 支持: {', '.join(self.supported_extensions)}"
    
    def supports(self, file_path: Union[str, Path]) -> bool:
        """
        检查是否支持该文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            是否支持
        """
        path = Path(file_path)
        ext = path.suffix.lower().lstrip(".")
        return ext in self.supported_extensions
    
    @abstractmethod
    def load(
        self,
        file_path: Union[str, Path],
        **kwargs
    ) -> LoadResult:
        """
        同步加载文件
        
        Args:
            file_path: 文件路径
            **kwargs: 额外参数
            
        Returns:
            加载结果
        """
        pass
    
    async def load_async(
        self,
        file_path: Union[str, Path],
        **kwargs
    ) -> LoadResult:
        """
        异步加载文件
        
        Args:
            file_path: 文件路径
            **kwargs: 额外参数
            
        Returns:
            加载结果
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self._executor,
            lambda: self.load(file_path, **kwargs)
        )
    
    @abstractmethod
    def validate(self, file_path: Union[str, Path]) -> bool:
        """
        验证文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            是否有效
        """
        pass
    
    @abstractmethod
    def get_metadata(self, file_path: Union[str, Path]) -> DataMetadata:
        """
        提取元数据（不加载完整数据）
        
        Args:
            file_path: 文件路径
            
        Returns:
            元数据对象
        """
        pass
    
    def _check_file(self, file_path: Union[str, Path]) -> Path:
        """
        检查文件存在性和大小
        
        Args:
            file_path: 文件路径
            
        Returns:
            Path 对象
            
        Raises:
            LoaderError: 文件检查失败
        """
        path = Path(file_path)
        
        if not path.exists():
            raise LoaderError(f"文件不存在: {path}")
        
        if not path.is_file():
            raise LoaderError(f"不是文件: {path}")
        
        file_size = path.stat().st_size
        if file_size > self._max_file_size:
            raise FileTooLargeError(
                f"文件过大: {file_size / 1024 / 1024 / 1024:.2f} GB，"
                f"限制: {self._max_file_size / 1024 / 1024 / 1024:.2f} GB"
            )
        
        if not self.supports(path):
            raise FileNotSupportedError(
                f"不支持的文件格式: {path.suffix}"
            )
        
        return path
    
    def _create_result(
        self,
        success: bool,
        data: Optional[DataContainer] = None,
        file_path: Optional[Union[str, Path]] = None,
        error: Optional[str] = None,
        warnings: Optional[List[str]] = None,
        load_time: float = 0.0,
    ) -> LoadResult:
        """创建加载结果"""
        return LoadResult(
            success=success,
            data=data,
            metadata=data.metadata if data else None,
            file_path=str(file_path) if file_path else None,
            error=error,
            warnings=warnings or [],
            load_time=load_time,
        )


class LoaderRegistry:
    """
    加载器注册表
    
    管理所有可用的加载器，提供自动选择功能。
    
    Examples:
        >>> registry = LoaderRegistry()
        >>> registry.register(ImageLoader())
        >>> registry.register(HDF5Loader())
        >>> 
        >>> # 自动选择加载器
        >>> loader = registry.get_loader("image.png")
        >>> result = loader.load("image.png")
    """
    
    _instance: Optional["LoaderRegistry"] = None
    
    def __new__(cls) -> "LoaderRegistry":
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._loaders = {}
            cls._instance._extension_map = {}
        return cls._instance
    
    def register(self, loader: BaseLoader) -> None:
        """
        注册加载器
        
        Args:
            loader: 加载器实例
        """
        self._loaders[loader.name] = loader
        
        for ext in loader.supported_extensions:
            if ext not in self._extension_map:
                self._extension_map[ext] = []
            self._extension_map[ext].append(loader)
    
    def unregister(self, name: str) -> None:
        """
        取消注册加载器
        
        Args:
            name: 加载器名称
        """
        if name in self._loaders:
            loader = self._loaders[name]
            del self._loaders[name]
            
            # 从扩展名映射中移除
            for ext in loader.supported_extensions:
                if ext in self._extension_map:
                    self._extension_map[ext] = [
                        l for l in self._extension_map[ext] if l.name != name
                    ]
    
    def get_loader(
        self,
        file_path: Union[str, Path],
        loader_name: Optional[str] = None,
    ) -> Optional[BaseLoader]:
        """
        获取适合的加载器
        
        Args:
            file_path: 文件路径
            loader_name: 指定加载器名称
            
        Returns:
            加载器实例
        """
        if loader_name:
            return self._loaders.get(loader_name)
        
        path = Path(file_path)
        ext = path.suffix.lower().lstrip(".")
        
        loaders = self._extension_map.get(ext, [])
        
        if loaders:
            return loaders[0]
        
        return None
    
    def get_all_loaders(self) -> Dict[str, BaseLoader]:
        """获取所有加载器"""
        return self._loaders.copy()
    
    def get_supported_extensions(self) -> List[str]:
        """获取所有支持的扩展名"""
        return list(self._extension_map.keys())
    
    def load(
        self,
        file_path: Union[str, Path],
        loader_name: Optional[str] = None,
        **kwargs
    ) -> LoadResult:
        """
        使用合适的加载器加载文件
        
        Args:
            file_path: 文件路径
            loader_name: 指定加载器名称
            **kwargs: 额外参数
            
        Returns:
            加载结果
        """
        loader = self.get_loader(file_path, loader_name)
        
        if loader is None:
            return LoadResult(
                success=False,
                file_path=str(file_path),
                error=f"没有找到支持该文件格式的加载器: {Path(file_path).suffix}"
            )
        
        return loader.load(file_path, **kwargs)
    
    async def load_async(
        self,
        file_path: Union[str, Path],
        loader_name: Optional[str] = None,
        **kwargs
    ) -> LoadResult:
        """
        异步加载文件
        
        Args:
            file_path: 文件路径
            loader_name: 指定加载器名称
            **kwargs: 额外参数
            
        Returns:
            加载结果
        """
        loader = self.get_loader(file_path, loader_name)
        
        if loader is None:
            return LoadResult(
                success=False,
                file_path=str(file_path),
                error=f"没有找到支持该文件格式的加载器: {Path(file_path).suffix}"
            )
        
        return await loader.load_async(file_path, **kwargs)
    
    def load_batch(
        self,
        file_paths: List[Union[str, Path]],
        **kwargs
    ) -> List[LoadResult]:
        """
        批量加载文件
        
        Args:
            file_paths: 文件路径列表
            **kwargs: 额外参数
            
        Returns:
            加载结果列表
        """
        results = []
        for path in file_paths:
            result = self.load(path, **kwargs)
            results.append(result)
        return results
    
    async def load_batch_async(
        self,
        file_paths: List[Union[str, Path]],
        **kwargs
    ) -> List[LoadResult]:
        """
        异步批量加载文件
        
        Args:
            file_paths: 文件路径列表
            **kwargs: 额外参数
            
        Returns:
            加载结果列表
        """
        tasks = [self.load_async(path, **kwargs) for path in file_paths]
        return await asyncio.gather(*tasks)


# 全局注册表实例
loader_registry = LoaderRegistry()

