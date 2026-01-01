"""
应用 API
App API

提供对应用程序状态的访问
"""

from typing import Any, Optional, Dict
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QObject, pyqtSignal


class AppAPI(QObject):
    """应用 API"""
    
    # 信号
    app_state_changed = pyqtSignal(str)  # state
    
    def __init__(self, app: Optional[QApplication] = None):
        """初始化应用 API"""
        super().__init__()
        self._app = app or QApplication.instance()
        self._state: Dict[str, Any] = {}
    
    def get_application(self) -> Optional[QApplication]:
        """获取应用程序实例"""
        return self._app
    
    def get_state(self, key: str, default: Any = None) -> Any:
        """
        获取应用状态
        
        Args:
            key: 状态键
            default: 默认值
            
        Returns:
            状态值
        """
        return self._state.get(key, default)
    
    def set_state(self, key: str, value: Any) -> None:
        """
        设置应用状态
        
        Args:
            key: 状态键
            value: 状态值
        """
        self._state[key] = value
        self.app_state_changed.emit(key)
    
    def get_version(self) -> str:
        """获取应用版本"""
        return "1.0.0"  # TODO: 从配置获取
    
    def quit(self) -> None:
        """退出应用"""
        if self._app:
            self._app.quit()
    
    def show_message(self, message: str, title: str = "信息") -> None:
        """显示消息"""
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.information(None, title, message)

