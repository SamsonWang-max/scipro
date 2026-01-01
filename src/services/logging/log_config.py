"""
日志配置
Log Config

日志系统配置管理
"""

from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional
import re


@dataclass
class LogConfig:
    """日志配置"""
    
    # 日志级别
    log_level: str = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    
    # 文件配置
    log_file_path: Optional[Path] = None
    log_file_enabled: bool = True
    
    # 控制台配置
    console_enabled: bool = True
    console_level: str = "INFO"
    
    # UI 面板配置
    ui_panel_enabled: bool = True
    ui_panel_level: str = "WARNING"  # UI 只显示警告及以上
    
    # 文件轮转配置
    max_file_size_mb: int = 10  # 单文件最大大小（MB）
    backup_count: int = 5  # 保留的备份文件数量
    retention_days: int = 30  # 日志保留天数
    
    # 敏感信息过滤
    sensitive_patterns: List[str] = None
    filter_sensitive: bool = True
    
    # 调试模式
    debug_mode: bool = False
    
    def __post_init__(self):
        """初始化后处理"""
        if self.log_file_path is None:
            self.log_file_path = Path.home() / ".scivis" / "logs" / "scivis.log"
        
        if self.sensitive_patterns is None:
            # 默认敏感信息模式
            self.sensitive_patterns = [
                r'password["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                r'api[_-]?key["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                r'token["\']?\s*[:=]\s*["\']([^"\']+)["\']',
                r'secret["\']?\s*[:=]\s*["\']([^"\']+)["\']',
            ]
        
        if self.debug_mode:
            self.log_level = "DEBUG"
            self.console_level = "DEBUG"
    
    def filter_sensitive_info(self, message: str) -> str:
        """
        过滤敏感信息
        
        Args:
            message: 原始消息
            
        Returns:
            过滤后的消息
        """
        if not self.filter_sensitive:
            return message
        
        filtered = message
        for pattern in self.sensitive_patterns:
            try:
                filtered = re.sub(pattern, r'\1=***', filtered, flags=re.IGNORECASE)
            except Exception:
                pass
        
        return filtered
    
    def get_log_dir(self) -> Path:
        """获取日志目录"""
        return self.log_file_path.parent
    
    def ensure_log_dir(self) -> None:
        """确保日志目录存在"""
        self.get_log_dir().mkdir(parents=True, exist_ok=True)

