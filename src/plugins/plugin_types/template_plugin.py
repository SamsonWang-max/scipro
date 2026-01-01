"""模板插件"""
from typing import List, Dict, Any, Optional
from abc import abstractmethod

from .base_type import BasePluginType


class TemplatePlugin(BasePluginType):
    """模板插件"""
    
    @property
    def plugin_type(self) -> str:
        """插件类型"""
        return "template"
    
    @abstractmethod
    def get_templates(self) -> List[Dict[str, Any]]:
        """
        获取模板列表
        
        Returns:
            模板列表 [{name, description, config, ...}, ...]
        """
        pass
    
    def get_template(self, name: str) -> Optional[Dict[str, Any]]:
        """
        获取指定模板
        
        Args:
            name: 模板名称
            
        Returns:
            模板配置字典
        """
        templates = self.get_templates()
        for template in templates:
            if template.get("name") == name:
                return template
        return None

