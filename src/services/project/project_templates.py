"""
项目模板
Project Templates

提供项目模板功能
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional, List
from .project_model import Project, Page

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ProjectTemplates:
    """项目模板"""
    
    # 预设模板
    PRESET_TEMPLATES = {
        "blank": {
            "name": "空白项目",
            "description": "创建一个空白的项目",
            "width": 800.0,
            "height": 600.0,
            "dpi": 72,
        },
        "paper_single": {
            "name": "单栏论文",
            "description": "单栏论文图表项目（3.5 英寸宽）",
            "width": 252.0,  # 3.5 英寸 @ 72 DPI
            "height": 504.0,  # 7 英寸 @ 72 DPI
            "dpi": 300,
        },
        "paper_double": {
            "name": "双栏论文",
            "description": "双栏论文图表项目（7 英寸宽）",
            "width": 504.0,  # 7 英寸 @ 72 DPI
            "height": 504.0,  # 7 英寸 @ 72 DPI
            "dpi": 300,
        },
        "poster": {
            "name": "海报",
            "description": "海报项目（A0 尺寸）",
            "width": 2384.0,  # A0 @ 72 DPI
            "height": 3370.0,
            "dpi": 300,
        },
        "presentation": {
            "name": "演示",
            "description": "演示文稿项目（16:9）",
            "width": 1920.0,
            "height": 1080.0,
            "dpi": 150,
        },
    }
    
    def __init__(self, template_dir: Optional[Path] = None):
        """
        初始化项目模板
        
        Args:
            template_dir: 模板目录
        """
        if template_dir is None:
            template_dir = Path.home() / ".scivis" / "templates"
        
        self._template_dir = Path(template_dir)
        self._template_dir.mkdir(parents=True, exist_ok=True)
        
        self._custom_templates: Dict[str, Dict[str, Any]] = {}
        self._load_custom_templates()
    
    def _load_custom_templates(self) -> None:
        """加载自定义模板"""
        for template_file in self._template_dir.glob("*.json"):
            try:
                with open(template_file, 'r', encoding='utf-8') as f:
                    template_data = json.load(f)
                    template_id = template_file.stem
                    self._custom_templates[template_id] = template_data
            except Exception as e:
                logger.warning(f"加载模板失败 {template_file}: {e}")
    
    def get_template(self, template_id: str) -> Optional[Dict[str, Any]]:
        """
        获取模板
        
        Args:
            template_id: 模板 ID
            
        Returns:
            模板数据
        """
        # 先检查预设模板
        if template_id in self.PRESET_TEMPLATES:
            return self.PRESET_TEMPLATES[template_id]
        
        # 检查自定义模板
        if template_id in self._custom_templates:
            return self._custom_templates[template_id]
        
        return None
    
    def get_all_templates(self) -> Dict[str, Dict[str, Any]]:
        """
        获取所有模板
        
        Returns:
            模板字典 {template_id: template_data}
        """
        all_templates = {}
        all_templates.update(self.PRESET_TEMPLATES)
        all_templates.update(self._custom_templates)
        return all_templates
    
    def create_project_from_template(self, template_id: str, project_name: str = "Untitled") -> Optional[Project]:
        """
        从模板创建项目
        
        Args:
            template_id: 模板 ID
            project_name: 项目名称
            
        Returns:
            项目对象
        """
        template = self.get_template(template_id)
        if not template:
            logger.error(f"模板不存在: {template_id}")
            return None
        
        # 创建项目
        project = Project(name=project_name)
        
        # 创建页面
        page = Page(
            name="Page 1",
            width=template.get("width", 800.0),
            height=template.get("height", 600.0),
            dpi=template.get("dpi", 72),
        )
        
        # 应用模板设置
        if "background_color" in template:
            page.background_color = template["background_color"]
        if "grid_enabled" in template:
            page.grid_enabled = template["grid_enabled"]
        if "grid_size" in template:
            page.grid_size = template["grid_size"]
        
        project.add_page(page)
        
        # 应用项目设置
        if "project_settings" in template:
            project.project_settings = template["project_settings"].copy()
        if "style_config" in template:
            project.style_config = template["style_config"].copy()
        
        logger.info(f"从模板创建项目: {template_id}")
        return project
    
    def save_template(self, template_id: str, template_data: Dict[str, Any]) -> bool:
        """
        保存模板
        
        Args:
            template_id: 模板 ID
            template_data: 模板数据
            
        Returns:
            是否成功
        """
        try:
            template_file = self._template_dir / f"{template_id}.json"
            
            with open(template_file, 'w', encoding='utf-8') as f:
                json.dump(template_data, f, indent=2, ensure_ascii=False)
            
            self._custom_templates[template_id] = template_data
            logger.info(f"模板已保存: {template_id}")
            return True
            
        except Exception as e:
            logger.error(f"保存模板失败: {e}")
            return False
    
    def create_template_from_project(self, project: Project, template_id: str, name: str, description: str = "") -> bool:
        """
        从项目创建模板
        
        Args:
            project: 项目对象
            template_id: 模板 ID
            name: 模板名称
            description: 模板描述
            
        Returns:
            是否成功
        """
        if not project.pages:
            logger.error("项目没有页面，无法创建模板")
            return False
        
        # 使用第一个页面作为模板
        page = project.pages[0]
        
        template_data = {
            "name": name,
            "description": description,
            "width": page.width,
            "height": page.height,
            "dpi": page.dpi,
            "background_color": page.background_color,
            "grid_enabled": page.grid_enabled,
            "grid_size": page.grid_size,
            "project_settings": project.project_settings.copy(),
            "style_config": project.style_config.copy(),
        }
        
        return self.save_template(template_id, template_data)
    
    def delete_template(self, template_id: str) -> bool:
        """
        删除模板
        
        Args:
            template_id: 模板 ID
            
        Returns:
            是否成功
        """
        # 不能删除预设模板
        if template_id in self.PRESET_TEMPLATES:
            logger.warning(f"不能删除预设模板: {template_id}")
            return False
        
        if template_id in self._custom_templates:
            try:
                template_file = self._template_dir / f"{template_id}.json"
                if template_file.exists():
                    template_file.unlink()
                del self._custom_templates[template_id]
                logger.info(f"模板已删除: {template_id}")
                return True
            except Exception as e:
                logger.error(f"删除模板失败: {e}")
        
        return False

