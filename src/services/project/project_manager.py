"""
项目管理器
Project Manager

管理项目的生命周期
"""

from pathlib import Path
from typing import Optional, List, Dict, Any
from PyQt6.QtCore import QObject, pyqtSignal

from .project_model import Project, Page
from .project_format import ProjectFormat

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ProjectManager(QObject):
    """项目管理器"""
    
    # 信号
    project_created = pyqtSignal(Project)
    project_opened = pyqtSignal(Project)
    project_saved = pyqtSignal(Project)
    project_closed = pyqtSignal()
    project_modified = pyqtSignal(Project)
    
    def __init__(self, parent=None):
        """初始化项目管理器"""
        super().__init__(parent)
        
        self._current_project: Optional[Project] = None
        self._is_modified: bool = False
    
    # ==================== 项目管理 ====================
    
    def new_project(self, name: str = "Untitled", template: Optional[str] = None) -> Project:
        """
        新建项目
        
        Args:
            name: 项目名称
            template: 模板名称（可选）
            
        Returns:
            项目对象
        """
        # 关闭当前项目
        if self._current_project:
            self.close_project()
        
        # 创建新项目
        project = Project(name=name)
        
        # 如果指定了模板，应用模板
        if template:
            # TODO: 从模板加载
            pass
        
        # 添加默认页面
        default_page = Page(name="Page 1")
        project.add_page(default_page)
        
        self._current_project = project
        self._is_modified = False
        
        self.project_created.emit(project)
        logger.info(f"新建项目: {name}")
        
        return project
    
    def open_project(self, file_path: Path) -> Optional[Project]:
        """
        打开项目
        
        Args:
            file_path: 项目文件路径
            
        Returns:
            项目对象（失败返回 None）
        """
        # 关闭当前项目
        if self._current_project:
            self.close_project()
        
        # 加载项目
        project = ProjectFormat.load(file_path)
        if project:
            project.file_path = file_path
            self._current_project = project
            self._is_modified = False
            
            # 转换路径为绝对路径
            ProjectFormat.convert_paths(project, file_path, to_relative=False)
            
            # 添加到最近项目
            self._add_to_recent_projects(file_path)
            
            self.project_opened.emit(project)
            logger.info(f"打开项目: {file_path}")
            
            return project
        else:
            logger.error(f"打开项目失败: {file_path}")
            return None
    
    def save_project(self, file_path: Optional[Path] = None) -> bool:
        """
        保存项目
        
        Args:
            file_path: 保存路径（None 表示使用当前路径）
            
        Returns:
            是否成功
        """
        if not self._current_project:
            logger.warning("没有打开的项目")
            return False
        
        # 确定保存路径
        if file_path is None:
            file_path = self._current_project.file_path
        
        if file_path is None:
            logger.error("未指定保存路径")
            return False
        
        file_path = Path(file_path)
        
        # 确保目录存在
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 转换路径为相对路径
        ProjectFormat.convert_paths(self._current_project, file_path, to_relative=True)
        
        # 保存项目
        success = ProjectFormat.save(self._current_project, file_path)
        
        if success:
            self._current_project.file_path = file_path
            self._is_modified = False
            self._current_project.mark_saved()
            
            # 添加到最近项目
            self._add_to_recent_projects(file_path)
            
            self.project_saved.emit(self._current_project)
            logger.info(f"项目已保存: {file_path}")
        
        return success
    
    def save_project_as(self, file_path: Path) -> bool:
        """
        另存为
        
        Args:
            file_path: 保存路径
            
        Returns:
            是否成功
        """
        return self.save_project(file_path)
    
    def close_project(self) -> bool:
        """
        关闭项目
        
        Returns:
            是否成功（如果项目已修改且未保存，可能返回 False）
        """
        if not self._current_project:
            return True
        
        # 检查是否需要保存
        if self._is_modified:
            # TODO: 显示保存提示对话框
            # 这里先自动保存
            if self._current_project.file_path:
                self.save_project()
        
        self._current_project = None
        self._is_modified = False
        
        self.project_closed.emit()
        logger.info("项目已关闭")
        
        return True
    
    # ==================== 项目状态 ====================
    
    def get_current_project(self) -> Optional[Project]:
        """获取当前项目"""
        return self._current_project
    
    def is_modified(self) -> bool:
        """检查项目是否已修改"""
        return self._is_modified
    
    def mark_modified(self) -> None:
        """标记为已修改"""
        if self._current_project:
            self._is_modified = True
            self.project_modified.emit(self._current_project)
    
    # ==================== 页面管理 ====================
    
    def add_page(self, page: Optional[Page] = None) -> Optional[Page]:
        """
        添加页面
        
        Args:
            page: 页面对象（None 表示创建新页面）
            
        Returns:
            页面对象
        """
        if not self._current_project:
            return None
        
        if page is None:
            page = Page(name=f"Page {len(self._current_project.pages) + 1}")
        
        self._current_project.add_page(page)
        self.mark_modified()
        
        return page
    
    def remove_page(self, page_id: str) -> bool:
        """
        删除页面
        
        Args:
            page_id: 页面 ID
            
        Returns:
            是否成功
        """
        if not self._current_project:
            return False
        
        success = self._current_project.remove_page(page_id)
        if success:
            self.mark_modified()
        return success
    
    def get_current_page(self) -> Optional[Page]:
        """获取当前页面"""
        if not self._current_project:
            return None
        return self._current_project.get_current_page()
    
    def set_current_page(self, page_id: str) -> bool:
        """
        设置当前页面
        
        Args:
            page_id: 页面 ID
            
        Returns:
            是否成功
        """
        if not self._current_project:
            return False
        return self._current_project.set_current_page(page_id)
    
    # ==================== 最近项目 ====================
    
    def _add_to_recent_projects(self, file_path: Path) -> None:
        """添加到最近项目列表"""
        # TODO: 通过配置管理器保存到用户配置
        pass
    
    def get_recent_projects(self, max_count: int = 10) -> List[Path]:
        """
        获取最近项目列表
        
        Args:
            max_count: 最大数量
            
        Returns:
            项目路径列表
        """
        # TODO: 从用户配置加载
        return []

