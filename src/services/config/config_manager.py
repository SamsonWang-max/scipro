"""
配置管理器
Config Manager

管理所有配置的加载、保存和访问
"""

from pathlib import Path
from typing import Optional, Dict, Any, Callable
from PyQt6.QtCore import QObject, pyqtSignal

from .config_model import BaseConfig, AppConfig, ProjectConfig, UserConfig
from .config_storage import ConfigStorage

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ConfigManager(QObject):
    """配置管理器"""
    
    # 信号
    config_changed = pyqtSignal(str, object)  # config_name, config_object
    
    def __init__(self, config_dir: Optional[Path] = None, parent=None):
        """
        初始化配置管理器
        
        Args:
            config_dir: 配置目录
            parent: 父对象
        """
        super().__init__(parent)
        
        self._storage = ConfigStorage(config_dir)
        self._app_config: Optional[AppConfig] = None
        self._project_config: Optional[ProjectConfig] = None
        self._user_config: Optional[UserConfig] = None
        
        # 配置变更回调
        self._change_callbacks: Dict[str, List[Callable]] = {}
        
        # 加载配置
        self._load_all_configs()
    
    # ==================== 配置加载与保存 ====================
    
    def _load_all_configs(self) -> None:
        """加载所有配置"""
        self._load_app_config()
        self._load_user_config()
        # 项目配置在打开项目时加载
    
    def _load_app_config(self) -> None:
        """加载应用配置"""
        config_dict = self._storage.load_json(
            "app_config.json",
            default=self._get_default_app_config(),
            encrypted=False
        )
        
        self._app_config = AppConfig(config_dict)
        logger.info("应用配置已加载")
    
    def _load_project_config(self, project_path: Optional[Path] = None) -> None:
        """
        加载项目配置
        
        Args:
            project_path: 项目路径（None 表示使用默认配置）
        """
        if project_path and (project_path / "project_config.json").exists():
            config_dict = self._storage.load_json(
                str(project_path / "project_config.json"),
                default=self._get_default_project_config()
            )
        else:
            config_dict = self._get_default_project_config()
        
        self._project_config = ProjectConfig(config_dict)
        logger.info("项目配置已加载")
    
    def _load_user_config(self) -> None:
        """加载用户配置"""
        config_dict = self._storage.load_json(
            "user_config.json",
            default=self._get_default_user_config(),
            encrypted=True  # 用户配置加密
        )
        
        self._user_config = UserConfig(config_dict)
        logger.info("用户配置已加载")
    
    def save_app_config(self) -> bool:
        """保存应用配置"""
        if self._app_config:
            config_dict = self._app_config.to_dict()
            success = self._storage.save_json("app_config.json", config_dict)
            if success:
                self.config_changed.emit("app", self._app_config)
                self._notify_change_callbacks("app", self._app_config)
            return success
        return False
    
    def save_project_config(self, project_path: Optional[Path] = None) -> bool:
        """
        保存项目配置
        
        Args:
            project_path: 项目路径（None 表示不保存到文件）
        """
        if self._project_config:
            config_dict = self._project_config.to_dict()
            
            if project_path:
                project_path = Path(project_path)
                project_path.mkdir(parents=True, exist_ok=True)
                success = self._storage.save_json(
                    str(project_path / "project_config.json"),
                    config_dict
                )
            else:
                # 保存到全局位置（临时）
                success = self._storage.save_json("temp_project_config.json", config_dict)
            
            if success:
                self.config_changed.emit("project", self._project_config)
                self._notify_change_callbacks("project", self._project_config)
            return success
        return False
    
    def save_user_config(self) -> bool:
        """保存用户配置"""
        if self._user_config:
            config_dict = self._user_config.to_dict()
            success = self._storage.save_json(
                "user_config.json",
                config_dict,
                encrypt=True
            )
            if success:
                self.config_changed.emit("user", self._user_config)
                self._notify_change_callbacks("user", self._user_config)
            return success
        return False
    
    # ==================== 配置访问 ====================
    
    def get_app_config(self) -> AppConfig:
        """获取应用配置"""
        if self._app_config is None:
            self._load_app_config()
        return self._app_config
    
    def get_project_config(self) -> ProjectConfig:
        """获取项目配置"""
        if self._project_config is None:
            self._load_project_config()
        return self._project_config
    
    def get_user_config(self) -> UserConfig:
        """获取用户配置"""
        if self._user_config is None:
            self._load_user_config()
        return self._user_config
    
    # ==================== 配置迁移 ====================
    
    def migrate_config(self, from_version: str, to_version: str) -> bool:
        """
        迁移配置（版本升级）
        
        Args:
            from_version: 源版本
            to_version: 目标版本
            
        Returns:
            是否成功
        """
        try:
            # 备份配置
            self._storage.backup_config("app_config.json")
            
            # 执行迁移
            # TODO: 实现具体的迁移逻辑
            
            logger.info(f"配置已从 {from_version} 迁移到 {to_version}")
            return True
        except Exception as e:
            logger.error(f"配置迁移失败: {e}")
            return False
    
    # ==================== 配置验证 ====================
    
    def validate_config(self, config: BaseConfig):
        """
        验证配置
        
        Args:
            config: 配置对象
            
        Returns:
            tuple[bool, Optional[str]]: (是否有效, 错误消息)
        """
        try:
            # 基本验证
            if isinstance(config, AppConfig):
                # 验证路径是否存在或可创建
                if config.default_project_dir:
                    Path(config.default_project_dir).mkdir(parents=True, exist_ok=True)
                # 验证数值范围
                if config.cache_size_mb < 0:
                    return False, "缓存大小不能为负数"
                if config.max_undo_steps < 0:
                    return False, "撤销步数不能为负数"
            
            return True, None
        except Exception as e:
            return False, str(e)
    
    # ==================== 默认配置 ====================
    
    def _get_default_app_config(self) -> Dict[str, Any]:
        """获取默认应用配置"""
        default = AppConfig()
        return default.to_dict()
    
    def _get_default_project_config(self) -> Dict[str, Any]:
        """获取默认项目配置"""
        default = ProjectConfig()
        return default.to_dict()
    
    def _get_default_user_config(self) -> Dict[str, Any]:
        """获取默认用户配置"""
        default = UserConfig()
        return default.to_dict()
    
    # ==================== 配置变更回调 ====================
    
    def register_change_callback(
        self,
        config_name: str,
        callback: Callable[[BaseConfig], None]
    ) -> None:
        """
        注册配置变更回调
        
        Args:
            config_name: 配置名称（app, project, user）
            callback: 回调函数
        """
        if config_name not in self._change_callbacks:
            self._change_callbacks[config_name] = []
        self._change_callbacks[config_name].append(callback)
    
    def _notify_change_callbacks(self, config_name: str, config: BaseConfig) -> None:
        """通知配置变更回调"""
        if config_name in self._change_callbacks:
            for callback in self._change_callbacks[config_name]:
                try:
                    callback(config)
                except Exception as e:
                    logger.error(f"配置变更回调执行失败: {e}")
    
    # ==================== 工具方法 ====================
    
    def reset_to_default(self, config_name: str) -> bool:
        """
        重置配置为默认值
        
        Args:
            config_name: 配置名称
            
        Returns:
            是否成功
        """
        if config_name == "app":
            self._app_config = AppConfig()
            return self.save_app_config()
        elif config_name == "project":
            self._project_config = ProjectConfig()
            return self.save_project_config()
        elif config_name == "user":
            self._user_config = UserConfig()
            return self.save_user_config()
        return False
    
    def get_storage(self) -> ConfigStorage:
        """获取配置存储对象"""
        return self._storage

