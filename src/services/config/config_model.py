"""
配置模型
Config Model

定义配置数据模型
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, Optional, List
from pathlib import Path
import json


class BaseConfig(ABC):
    """配置基类"""
    
    def __init__(self, config_dict: Optional[Dict[str, Any]] = None):
        """
        初始化配置
        
        Args:
            config_dict: 配置字典
        """
        if config_dict:
            self.from_dict(config_dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """
        转换为字典
        
        Returns:
            配置字典
        """
        result = {}
        for key, value in self.__dict__.items():
            if not key.startswith('_'):
                if isinstance(value, Path):
                    result[key] = str(value)
                elif isinstance(value, (dict, list)):
                    result[key] = value
                else:
                    result[key] = value
        return result
    
    def from_dict(self, config_dict: Dict[str, Any]) -> None:
        """
        从字典加载
        
        Args:
            config_dict: 配置字典
        """
        for key, value in config_dict.items():
            if hasattr(self, key):
                setattr(self, key, value)
    
    def update(self, other: 'BaseConfig') -> None:
        """
        更新配置（合并）
        
        Args:
            other: 另一个配置对象
        """
        other_dict = other.to_dict()
        for key, value in other_dict.items():
            if hasattr(self, key) and value is not None:
                setattr(self, key, value)
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置值
        
        Args:
            key: 配置键
            default: 默认值
            
        Returns:
            配置值
        """
        return getattr(self, key, default)
    
    def set(self, key: str, value: Any) -> None:
        """
        设置配置值
        
        Args:
            key: 配置键
            value: 配置值
        """
        if hasattr(self, key):
            setattr(self, key, value)
        else:
            # 动态添加属性
            setattr(self, key, value)
    
    def reset_to_default(self) -> None:
        """重置为默认值"""
        # 子类需要重写此方法
        pass


@dataclass
class AppConfig(BaseConfig):
    """应用全局配置"""
    
    # 界面配置
    theme: str = "light"  # light, dark, custom
    language: str = "zh_CN"  # zh_CN, en_US
    font_size: int = 12
    toolbar_visible: bool = True
    statusbar_visible: bool = True
    panel_layout: Dict[str, bool] = field(default_factory=lambda: {
        "project_panel": True,
        "property_panel": True,
        "layer_panel": True,
        "template_panel": False,
        "style_panel": False,
        "history_panel": False,
    })
    
    # 性能配置
    cache_size_mb: int = 512  # 缓存大小（MB）
    max_undo_steps: int = 50  # 撤销历史限制
    auto_save_interval: int = 300  # 自动保存间隔（秒）
    gpu_acceleration: bool = False  # GPU 加速
    
    # 路径配置
    default_project_dir: Optional[str] = None
    temp_dir: Optional[str] = None
    plugin_dir: Optional[str] = None
    template_dir: Optional[str] = None
    
    # 导出默认配置
    export_default_format: str = "pdf"
    export_default_dpi: int = 300
    export_default_width: float = 6.0  # 英寸
    export_default_height: float = 4.5  # 英寸
    
    # 应用版本（用于配置迁移）
    config_version: str = "1.0.0"
    
    def __init__(self, config_dict: Optional[Dict[str, Any]] = None):
        """初始化配置（重写以正确处理 dataclass）"""
        # 先调用 dataclass 的默认初始化
        super(BaseConfig, self).__init__()
        # 然后从字典加载（如果提供）
        if config_dict:
            self.from_dict(config_dict)
        # 最后调用 post_init
        self.__post_init__()
    
    def __post_init__(self):
        """初始化后处理"""
        # 设置默认路径
        if self.default_project_dir is None:
            self.default_project_dir = str(Path.home() / "SciVis" / "Projects")
        if self.temp_dir is None:
            import tempfile
            self.temp_dir = str(Path(tempfile.gettempdir()) / "SciVis")
        if self.plugin_dir is None:
            self.plugin_dir = str(Path.home() / ".scivis" / "plugins")
        if self.template_dir is None:
            self.template_dir = str(Path.home() / ".scivis" / "templates")
    
    def reset_to_default(self) -> None:
        """重置为默认值"""
        # 创建新的默认实例并更新
        default = AppConfig()
        self.__dict__.update(default.__dict__)


@dataclass
class ProjectConfig(BaseConfig):
    """项目配置"""
    
    project_name: str = "Untitled"
    project_version: str = "1.0.0"
    canvas_width: float = 800.0  # 像素
    canvas_height: float = 600.0  # 像素
    canvas_dpi: int = 72
    background_color: str = "#FFFFFF"
    grid_enabled: bool = True
    grid_size: int = 20
    snap_to_grid: bool = False
    
    # 项目特定设置
    project_settings: Dict[str, Any] = field(default_factory=dict)
    
    def __init__(self, config_dict: Optional[Dict[str, Any]] = None):
        """初始化配置（重写以正确处理 dataclass）"""
        # 先调用 dataclass 的默认初始化
        super(BaseConfig, self).__init__()
        # 然后从字典加载（如果提供）
        if config_dict:
            self.from_dict(config_dict)
    
    def reset_to_default(self) -> None:
        """重置为默认值"""
        default = ProjectConfig()
        self.__dict__.update(default.__dict__)


@dataclass
class UserConfig(BaseConfig):
    """用户偏好配置"""
    
    # 最近项目
    recent_projects: List[str] = field(default_factory=list)
    max_recent_projects: int = 10
    
    # 最近使用的颜色
    recent_colors: List[str] = field(default_factory=list)
    max_recent_colors: int = 10
    
    # 最近使用的字体
    recent_fonts: List[str] = field(default_factory=list)
    max_recent_fonts: int = 10
    
    # 自定义快捷键（将在 ShortcutsManager 中处理）
    custom_shortcuts: Dict[str, str] = field(default_factory=dict)
    
    # 收藏的模板
    favorite_templates: List[str] = field(default_factory=list)
    
    # 窗口状态
    window_geometry: Optional[bytes] = None  # QByteArray 序列化
    window_state: Optional[bytes] = None
    
    # 用户偏好
    preferences: Dict[str, Any] = field(default_factory=dict)
    
    def __init__(self, config_dict: Optional[Dict[str, Any]] = None):
        """初始化配置（重写以正确处理 dataclass）"""
        # 先调用 dataclass 的默认初始化
        super(BaseConfig, self).__init__()
        # 然后从字典加载（如果提供）
        if config_dict:
            self.from_dict(config_dict)
    
    def add_recent_project(self, project_path: str) -> None:
        """添加最近项目"""
        if project_path in self.recent_projects:
            self.recent_projects.remove(project_path)
        self.recent_projects.insert(0, project_path)
        self.recent_projects = self.recent_projects[:self.max_recent_projects]
    
    def add_recent_color(self, color: str) -> None:
        """添加最近颜色"""
        if color in self.recent_colors:
            self.recent_colors.remove(color)
        self.recent_colors.insert(0, color)
        self.recent_colors = self.recent_colors[:self.max_recent_colors]
    
    def add_recent_font(self, font: str) -> None:
        """添加最近字体"""
        if font in self.recent_fonts:
            self.recent_fonts.remove(font)
        self.recent_fonts.insert(0, font)
        self.recent_fonts = self.recent_fonts[:self.max_recent_fonts]
    
    def reset_to_default(self) -> None:
        """重置为默认值"""
        default = UserConfig()
        self.__dict__.update(default.__dict__)

