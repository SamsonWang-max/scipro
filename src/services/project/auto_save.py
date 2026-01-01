"""
自动保存
Auto Save

定时自动保存和崩溃恢复
"""

import json
from pathlib import Path
from typing import Optional
from datetime import datetime
from PyQt6.QtCore import QObject, QTimer, pyqtSignal

from .project_model import Project
from .project_format import ProjectFormat

from src.utils.logger import get_logger

logger = get_logger(__name__)


class AutoSaveManager(QObject):
    """自动保存管理器"""
    
    # 信号
    auto_saved = pyqtSignal(Path)  # 备份文件路径
    backup_created = pyqtSignal(Path)  # 备份文件路径
    
    def __init__(self, interval_seconds: int = 300, max_backups: int = 10, parent=None):
        """
        初始化自动保存管理器
        
        Args:
            interval_seconds: 自动保存间隔（秒）
            max_backups: 最大备份数量
            parent: 父对象
        """
        super().__init__(parent)
        
        self._interval_seconds = interval_seconds
        self._max_backups = max_backups
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_timer)
        
        self._project: Optional[Project] = None
        self._backup_dir: Optional[Path] = None
    
    def set_project(self, project: Optional[Project]) -> None:
        """
        设置当前项目
        
        Args:
            project: 项目对象
        """
        self._project = project
        
        if project and project.file_path:
            # 设置备份目录
            backup_dir = project.file_path.parent / ".autosave"
            backup_dir.mkdir(exist_ok=True)
            self._backup_dir = backup_dir
            
            # 启动定时器
            self._timer.start(self._interval_seconds * 1000)
        else:
            # 停止定时器
            self._timer.stop()
    
    def _on_timer(self) -> None:
        """定时器回调"""
        if self._project and self._backup_dir:
            self.auto_save()
    
    def auto_save(self) -> bool:
        """
        自动保存
        
        Returns:
            是否成功
        """
        if not self._project:
            return False
        
        if not self._backup_dir:
            return False
        
        try:
            # 创建备份文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = self._backup_dir / f"autosave_{timestamp}.svproj"
            
            # 保存项目
            success = ProjectFormat.save(self._project, backup_file)
            
            if success:
                # 清理旧备份
                self._cleanup_old_backups()
                
                self.auto_saved.emit(backup_file)
                logger.debug(f"自动保存: {backup_file}")
            
            return success
            
        except Exception as e:
            logger.error(f"自动保存失败: {e}")
            return False
    
    def _cleanup_old_backups(self) -> None:
        """清理旧备份"""
        if not self._backup_dir:
            return
        
        # 获取所有备份文件
        backup_files = sorted(
            self._backup_dir.glob("autosave_*.svproj"),
            key=lambda p: p.stat().st_mtime,
            reverse=True
        )
        
        # 删除超出限制的备份
        if len(backup_files) > self._max_backups:
            for old_backup in backup_files[self._max_backups:]:
                try:
                    old_backup.unlink()
                    logger.debug(f"删除旧备份: {old_backup}")
                except Exception as e:
                    logger.warning(f"删除旧备份失败: {e}")
    
    def create_backup(self) -> Optional[Path]:
        """
        创建备份
        
        Returns:
            备份文件路径
        """
        if not self._project or not self._project.file_path:
            return None
        
        try:
            backup_dir = self._project.file_path.parent / ".backups"
            backup_dir.mkdir(exist_ok=True)
            
            # 创建备份文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = backup_dir / f"backup_{timestamp}.svproj"
            
            # 保存备份
            success = ProjectFormat.save(self._project, backup_file)
            
            if success:
                self.backup_created.emit(backup_file)
                logger.info(f"备份已创建: {backup_file}")
                return backup_file
            
            return None
            
        except Exception as e:
            logger.error(f"创建备份失败: {e}")
            return None
    
    def get_recovery_files(self) -> List[Path]:
        """
        获取恢复文件列表
        
        Returns:
            备份文件路径列表
        """
        if not self._backup_dir or not self._backup_dir.exists():
            return []
        
        # 获取所有自动保存文件
        backup_files = sorted(
            self._backup_dir.glob("autosave_*.svproj"),
            key=lambda p: p.stat().st_mtime,
            reverse=True
        )
        
        return backup_files
    
    def recover_project(self, backup_file: Path) -> Optional[Project]:
        """
        恢复项目
        
        Args:
            backup_file: 备份文件路径
            
        Returns:
            项目对象
        """
        return ProjectFormat.load(backup_file)
    
    def get_version_history(self, max_versions: int = 10) -> List[Dict[str, Any]]:
        """
        获取版本历史
        
        Args:
            max_versions: 最大版本数
            
        Returns:
            版本信息列表
        """
        if not self._backup_dir or not self._backup_dir.exists():
            return []
        
        backup_files = sorted(
            self._backup_dir.glob("autosave_*.svproj"),
            key=lambda p: p.stat().st_mtime,
            reverse=True
        )[:max_versions]
        
        versions = []
        for backup_file in backup_files:
            stat = backup_file.stat()
            versions.append({
                "file": backup_file,
                "created_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "size": stat.st_size,
            })
        
        return versions
    
    def set_interval(self, seconds: int) -> None:
        """
        设置自动保存间隔
        
        Args:
            seconds: 间隔（秒）
        """
        self._interval_seconds = seconds
        if self._timer.isActive():
            self._timer.stop()
            self._timer.start(seconds * 1000)

