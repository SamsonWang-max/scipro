"""
崩溃报告
Crash Reporter

崩溃信息收集和报告
"""

import sys
import traceback
import platform
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
import json

from PyQt6.QtCore import QObject, pyqtSignal

from .logger import get_logger

logger = get_logger(__name__)


class CrashReporter(QObject):
    """崩溃报告器"""
    
    # 信号
    crash_detected = pyqtSignal(dict)  # 崩溃信息
    
    def __init__(self, parent=None):
        """初始化崩溃报告器"""
        super().__init__(parent)
        
        self._crash_reports_dir = Path.home() / ".scivis" / "crash_reports"
        self._crash_reports_dir.mkdir(parents=True, exist_ok=True)
        
        # 安装异常钩子
        sys.excepthook = self._crash_handler
    
    def _crash_handler(self, exc_type, exc_value, exc_traceback):
        """崩溃处理器"""
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return
        
        # 收集崩溃信息
        crash_info = self._collect_crash_info(exc_type, exc_value, exc_traceback)
        
        # 生成崩溃报告
        report_path = self._generate_crash_report(crash_info)
        
        # 触发信号
        self.crash_detected.emit(crash_info)
        
        # 记录日志
        logger.critical(
            f"应用崩溃: {exc_value}\n"
            f"崩溃报告: {report_path}\n"
            f"{''.join(traceback.format_exception(exc_type, exc_value, exc_traceback))}"
        )
        
        # 调用原始异常处理器
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
    
    def _collect_crash_info(
        self,
        exc_type: type,
        exc_value: Exception,
        exc_traceback
    ) -> Dict[str, Any]:
        """
        收集崩溃信息
        
        Args:
            exc_type: 异常类型
            exc_value: 异常值
            exc_traceback: 追踪信息
            
        Returns:
            崩溃信息字典
        """
        # 系统信息
        system_info = {
            "platform": platform.platform(),
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "python_version": sys.version,
            "python_executable": sys.executable,
        }
        
        # 异常信息
        exception_info = {
            "type": exc_type.__name__,
            "message": str(exc_value),
            "traceback": ''.join(traceback.format_exception(exc_type, exc_value, exc_traceback)),
        }
        
        # 崩溃时间
        crash_time = datetime.now().isoformat()
        
        return {
            "crash_time": crash_time,
            "system_info": system_info,
            "exception": exception_info,
        }
    
    def _generate_crash_report(self, crash_info: Dict[str, Any]) -> Path:
        """
        生成崩溃报告
        
        Args:
            crash_info: 崩溃信息
            
        Returns:
            报告文件路径
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = self._crash_reports_dir / f"crash_report_{timestamp}.json"
        
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(crash_info, f, indent=2, ensure_ascii=False)
            
            logger.info(f"崩溃报告已生成: {report_file}")
            return report_file
            
        except Exception as e:
            logger.error(f"生成崩溃报告失败: {e}")
            return Path()
    
    def collect_system_info(self) -> Dict[str, Any]:
        """
        收集系统信息
        
        Returns:
            系统信息字典
        """
        try:
            import psutil
            PSUTIL_AVAILABLE = True
        except ImportError:
            PSUTIL_AVAILABLE = False
        
        if PSUTIL_AVAILABLE:
            system_info = {
                "cpu_count": psutil.cpu_count(),
                "memory_total": psutil.virtual_memory().total,
                "memory_available": psutil.virtual_memory().available,
                "disk_usage": {},
            }
            
            # 磁盘使用情况
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    system_info["disk_usage"][partition.mountpoint] = {
                        "total": usage.total,
                        "used": usage.used,
                        "free": usage.free,
                    }
                except PermissionError:
                    pass
            
            return system_info
        else:
            # psutil 未安装，返回基本信息
            return {
                "cpu_count": "unknown",
                "memory_total": "unknown",
            }
    
    def get_crash_reports(self) -> list[Path]:
        """
        获取崩溃报告列表
        
        Returns:
            报告文件路径列表
        """
        return sorted(
            self._crash_reports_dir.glob("crash_report_*.json"),
            key=lambda p: p.stat().st_mtime,
            reverse=True
        )
    
    def get_crash_report(self, report_path: Path) -> Optional[Dict[str, Any]]:
        """
        读取崩溃报告
        
        Args:
            report_path: 报告文件路径
            
        Returns:
            崩溃信息字典
        """
        try:
            with open(report_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"读取崩溃报告失败: {e}")
            return None
    
    def send_crash_report(self, report_path: Path, server_url: Optional[str] = None) -> bool:
        """
        发送崩溃报告（可选）
        
        Args:
            report_path: 报告文件路径
            server_url: 服务器 URL
            
        Returns:
            是否成功
        """
        # TODO: 实现报告发送功能
        logger.info(f"崩溃报告发送功能待实现: {report_path}")
        return False


class CrashRecoveryWizard:
    """崩溃恢复向导"""
    
    @staticmethod
    def show_recovery_dialog(crash_report: Dict[str, Any]) -> bool:
        """
        显示恢复对话框
        
        Args:
            crash_report: 崩溃报告
            
        Returns:
            是否尝试恢复
        """
        from PyQt6.QtWidgets import QMessageBox
        
        reply = QMessageBox.question(
            None,
            "应用崩溃",
            f"应用遇到了错误并崩溃。\n\n"
            f"错误类型: {crash_report['exception']['type']}\n"
            f"错误消息: {crash_report['exception']['message']}\n\n"
            f"是否尝试恢复？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        return reply == QMessageBox.StandardButton.Yes

