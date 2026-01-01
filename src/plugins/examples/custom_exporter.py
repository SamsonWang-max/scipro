"""
自定义导出插件示例

这是一个示例插件，展示如何创建自定义导出格式
"""

from pathlib import Path
from typing import Any, Dict
import json

from ..base_plugin import BasePlugin, PluginMetadata
from ..plugin_types.exporter_plugin import ExporterPlugin


class CustomExporterPlugin(ExporterPlugin):
    """自定义导出插件示例"""
    
    @property
    def metadata(self) -> PluginMetadata:
        """插件元数据"""
        return PluginMetadata(
            name="custom_exporter",
            version="1.0.0",
            author="SciVis Team",
            description="示例自定义导出插件",
            dependencies=[],
            min_app_version="1.0.0",
        )
    
    @property
    def plugin_type(self) -> str:
        """插件类型"""
        return "exporter"
    
    def get_format_name(self) -> str:
        """获取格式名称"""
        return "自定义格式"
    
    def get_file_extension(self) -> str:
        """获取文件扩展名"""
        return ".sci"
    
    def export(self, data: Any, file_path: Path, config: Dict[str, Any]) -> bool:
        """导出数据"""
        try:
            # 简单的 JSON 导出
            export_data = {
                "data": data.tolist() if hasattr(data, 'tolist') else str(data),
                "config": config,
                "format": "sci",
            }
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            self.log_info(f"导出成功: {file_path}")
            return True
            
        except Exception as e:
            self.log_error(f"导出失败: {e}")
            return False
    
    def get_export_options(self) -> Dict[str, Any]:
        """获取导出选项"""
        return {
            "compress": {
                "type": "bool",
                "default": False,
                "description": "是否压缩",
            },
            "pretty_print": {
                "type": "bool",
                "default": True,
                "description": "是否美化输出",
            },
        }

