"""
配置管理模块
Configuration management module

提供应用程序配置的加载、保存和访问功能
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional
from dataclasses import dataclass, field

import yaml

from .logger import get_logger

logger = get_logger(__name__)

# 配置目录
CONFIG_DIR = Path(__file__).parent.parent.parent / "config"
DEFAULT_CONFIG_FILE = CONFIG_DIR / "default_config.yaml"
USER_CONFIG_FILE = CONFIG_DIR / "user_config.yaml"


@dataclass
class WindowConfig:
    """窗口配置"""
    width: int = 1400
    height: int = 900
    maximized: bool = False
    x: Optional[int] = None
    y: Optional[int] = None


@dataclass
class EditorConfig:
    """编辑器配置"""
    auto_save: bool = True
    auto_save_interval: int = 300  # 秒
    undo_limit: int = 100
    grid_visible: bool = True
    snap_to_grid: bool = True
    grid_size: int = 10


@dataclass
class ExportConfig:
    """导出配置"""
    default_format: str = "png"
    default_dpi: int = 300
    default_quality: int = 95
    output_directory: str = ""


@dataclass  
class PluginConfig:
    """插件配置"""
    enabled_plugins: list = field(default_factory=list)
    plugin_directories: list = field(default_factory=list)
    auto_update: bool = True


@dataclass
class AppConfig:
    """应用程序总配置"""
    theme: str = "dark"
    language: str = "zh_CN"
    recent_files: list = field(default_factory=list)
    max_recent_files: int = 10
    window: WindowConfig = field(default_factory=WindowConfig)
    editor: EditorConfig = field(default_factory=EditorConfig)
    export: ExportConfig = field(default_factory=ExportConfig)
    plugins: PluginConfig = field(default_factory=PluginConfig)


class ConfigManager:
    """
    配置管理器
    
    负责加载、保存和管理应用程序配置
    支持默认配置和用户配置的合并
    """
    
    def __init__(self, config_file: Optional[Path] = None):
        """
        初始化配置管理器
        
        Args:
            config_file: 自定义配置文件路径
        """
        self._config_file = config_file or USER_CONFIG_FILE
        self._config: AppConfig = AppConfig()
        self._raw_config: Dict[str, Any] = {}
        
    @property
    def config(self) -> AppConfig:
        """获取配置对象"""
        return self._config
    
    def load(self) -> None:
        """加载配置文件"""
        # 确保配置目录存在
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        
        # 加载默认配置
        default_config = self._load_yaml(DEFAULT_CONFIG_FILE)
        
        # 加载用户配置
        user_config = self._load_yaml(self._config_file)
        
        # 合并配置（用户配置覆盖默认配置）
        self._raw_config = self._merge_configs(default_config, user_config)
        
        # 解析为配置对象
        self._parse_config()
        
        logger.info("配置加载完成")
        
    def save(self) -> None:
        """保存配置到文件"""
        # 更新原始配置
        self._update_raw_config()
        
        # 保存到文件
        self._save_yaml(self._config_file, self._raw_config)
        
        logger.info(f"配置已保存到 {self._config_file}")
        
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置值
        
        Args:
            key: 配置键，支持点号分隔的路径（如 "window.width"）
            default: 默认值
            
        Returns:
            配置值
        """
        keys = key.split(".")
        value = self._raw_config
        
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
            
    def set(self, key: str, value: Any) -> None:
        """
        设置配置值
        
        Args:
            key: 配置键，支持点号分隔的路径
            value: 配置值
        """
        keys = key.split(".")
        config = self._raw_config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
            
        config[keys[-1]] = value
        
        # 重新解析配置
        self._parse_config()
        
    def _load_yaml(self, file_path: Path) -> Dict[str, Any]:
        """从 YAML 文件加载配置"""
        if not file_path.exists():
            logger.debug(f"配置文件不存在: {file_path}")
            return {}
            
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f)
                return config or {}
        except Exception as e:
            logger.warning(f"加载配置文件失败: {file_path}, 错误: {e}")
            return {}
            
    def _save_yaml(self, file_path: Path, config: Dict[str, Any]) -> None:
        """保存配置到 YAML 文件"""
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                yaml.dump(
                    config, 
                    f, 
                    default_flow_style=False, 
                    allow_unicode=True,
                    sort_keys=False,
                )
        except Exception as e:
            logger.error(f"保存配置文件失败: {file_path}, 错误: {e}")
            
    def _merge_configs(
        self, 
        base: Dict[str, Any], 
        override: Dict[str, Any]
    ) -> Dict[str, Any]:
        """递归合并两个配置字典"""
        result = base.copy()
        
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_configs(result[key], value)
            else:
                result[key] = value
                
        return result
        
    def _parse_config(self) -> None:
        """将原始配置解析为配置对象"""
        cfg = self._raw_config
        
        # 解析窗口配置
        window_cfg = cfg.get("window", {})
        self._config.window = WindowConfig(
            width=window_cfg.get("width", 1400),
            height=window_cfg.get("height", 900),
            maximized=window_cfg.get("maximized", False),
            x=window_cfg.get("x"),
            y=window_cfg.get("y"),
        )
        
        # 解析编辑器配置
        editor_cfg = cfg.get("editor", {})
        self._config.editor = EditorConfig(
            auto_save=editor_cfg.get("auto_save", True),
            auto_save_interval=editor_cfg.get("auto_save_interval", 300),
            undo_limit=editor_cfg.get("undo_limit", 100),
            grid_visible=editor_cfg.get("grid_visible", True),
            snap_to_grid=editor_cfg.get("snap_to_grid", True),
            grid_size=editor_cfg.get("grid_size", 10),
        )
        
        # 解析导出配置
        export_cfg = cfg.get("export", {})
        self._config.export = ExportConfig(
            default_format=export_cfg.get("default_format", "png"),
            default_dpi=export_cfg.get("default_dpi", 300),
            default_quality=export_cfg.get("default_quality", 95),
            output_directory=export_cfg.get("output_directory", ""),
        )
        
        # 解析插件配置
        plugin_cfg = cfg.get("plugins", {})
        self._config.plugins = PluginConfig(
            enabled_plugins=plugin_cfg.get("enabled_plugins", []),
            plugin_directories=plugin_cfg.get("plugin_directories", []),
            auto_update=plugin_cfg.get("auto_update", True),
        )
        
        # 解析其他配置
        self._config.theme = cfg.get("theme", "dark")
        self._config.language = cfg.get("language", "zh_CN")
        self._config.recent_files = cfg.get("recent_files", [])
        self._config.max_recent_files = cfg.get("max_recent_files", 10)
        
    def _update_raw_config(self) -> None:
        """将配置对象更新到原始配置"""
        self._raw_config.update({
            "theme": self._config.theme,
            "language": self._config.language,
            "recent_files": self._config.recent_files,
            "max_recent_files": self._config.max_recent_files,
            "window": {
                "width": self._config.window.width,
                "height": self._config.window.height,
                "maximized": self._config.window.maximized,
                "x": self._config.window.x,
                "y": self._config.window.y,
            },
            "editor": {
                "auto_save": self._config.editor.auto_save,
                "auto_save_interval": self._config.editor.auto_save_interval,
                "undo_limit": self._config.editor.undo_limit,
                "grid_visible": self._config.editor.grid_visible,
                "snap_to_grid": self._config.editor.snap_to_grid,
                "grid_size": self._config.editor.grid_size,
            },
            "export": {
                "default_format": self._config.export.default_format,
                "default_dpi": self._config.export.default_dpi,
                "default_quality": self._config.export.default_quality,
                "output_directory": self._config.export.output_directory,
            },
            "plugins": {
                "enabled_plugins": self._config.plugins.enabled_plugins,
                "plugin_directories": self._config.plugins.plugin_directories,
                "auto_update": self._config.plugins.auto_update,
            },
        })

