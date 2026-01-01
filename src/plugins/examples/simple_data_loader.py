"""
简单数据加载器插件示例

这是一个示例插件，展示如何创建自定义数据加载器
"""

from pathlib import Path
from typing import Any, List, Optional, Dict
import numpy as np

from ..base_plugin import BasePlugin, PluginMetadata
from ..plugin_types.data_loader_plugin import DataLoaderPlugin


class SimpleDataLoaderPlugin(DataLoaderPlugin):
    """简单数据加载器插件示例"""
    
    @property
    def metadata(self) -> PluginMetadata:
        """插件元数据"""
        return PluginMetadata(
            name="simple_data_loader",
            version="1.0.0",
            author="SciVis Team",
            description="示例数据加载器插件",
            dependencies=[],
            min_app_version="1.0.0",
        )
    
    @property
    def plugin_type(self) -> str:
        """插件类型"""
        return "data_loader"
    
    def get_supported_formats(self) -> List[str]:
        """获取支持的文件格式"""
        return ['.txt', '.dat']
    
    def can_load(self, file_path: Path) -> bool:
        """检查是否可以加载"""
        return file_path.suffix.lower() in self.get_supported_formats()
    
    def load(self, file_path: Path, **kwargs) -> Any:
        """加载数据"""
        try:
            # 简单的文本数据加载
            data = np.loadtxt(file_path)
            return data
        except Exception as e:
            self.log_error(f"加载数据失败: {e}")
            return None
    
    def get_metadata(self, file_path: Path) -> Optional[Dict[str, Any]]:
        """获取元数据"""
        if file_path.exists():
            stat = file_path.stat()
            return {
                "size": stat.st_size,
                "modified": stat.st_mtime,
            }
        return None

