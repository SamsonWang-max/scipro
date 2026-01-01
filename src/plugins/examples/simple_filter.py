"""
简单滤镜插件示例

这是一个示例插件，展示如何创建自定义图像滤镜
"""

from typing import Dict, Any
import numpy as np

from ..base_plugin import BasePlugin, PluginMetadata
from ..plugin_types.filter_plugin import FilterPlugin


class SimpleFilterPlugin(FilterPlugin):
    """简单滤镜插件示例"""
    
    @property
    def metadata(self) -> PluginMetadata:
        """插件元数据"""
        return PluginMetadata(
            name="simple_filter",
            version="1.0.0",
            author="SciVis Team",
            description="示例图像滤镜插件",
            dependencies=[],
            min_app_version="1.0.0",
        )
    
    @property
    def plugin_type(self) -> str:
        """插件类型"""
        return "filter"
    
    def get_filter_name(self) -> str:
        """获取滤镜名称"""
        return "简单模糊"
    
    def apply(self, image: np.ndarray, params: Dict[str, Any]) -> np.ndarray:
        """应用滤镜"""
        try:
            # 简单的均值滤波
            kernel_size = params.get("kernel_size", 3)
            
            from scipy import ndimage
            if len(image.shape) == 2:
                # 灰度图
                filtered = ndimage.uniform_filter(image, size=kernel_size)
            else:
                # 彩色图
                filtered = np.zeros_like(image)
                for i in range(image.shape[2]):
                    filtered[:, :, i] = ndimage.uniform_filter(image[:, :, i], size=kernel_size)
            
            return filtered.astype(image.dtype)
            
        except Exception as e:
            self.log_error(f"应用滤镜失败: {e}")
            return image
    
    def get_parameters(self) -> Dict[str, Dict[str, Any]]:
        """获取参数定义"""
        return {
            "kernel_size": {
                "type": "int",
                "default": 3,
                "min": 3,
                "max": 15,
                "step": 2,
                "description": "核大小（必须是奇数）",
            }
        }

