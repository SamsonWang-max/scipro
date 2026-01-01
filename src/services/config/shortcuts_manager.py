"""
快捷键管理器
Shortcuts Manager

管理应用快捷键
"""

from typing import Dict, Optional, List, Tuple
from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtCore import QObject, pyqtSignal

from .config_manager import ConfigManager

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ShortcutsManager(QObject):
    """快捷键管理器"""
    
    # 信号
    shortcut_changed = pyqtSignal(str, str)  # action_name, new_shortcut
    conflict_detected = pyqtSignal(str, str, str)  # action1, action2, shortcut
    
    def __init__(self, config_manager: Optional[ConfigManager] = None, parent=None):
        """
        初始化快捷键管理器
        
        Args:
            config_manager: 配置管理器
            parent: 父对象
        """
        super().__init__(parent)
        
        self._config_manager = config_manager
        self._default_shortcuts: Dict[str, str] = {}
        self._custom_shortcuts: Dict[str, str] = {}
        self._active_shortcuts: Dict[str, QShortcut] = {}
        
        # 加载默认快捷键
        self._load_default_shortcuts()
        
        # 加载自定义快捷键
        if self._config_manager:
            self._load_custom_shortcuts()
    
    def _load_default_shortcuts(self) -> None:
        """加载默认快捷键"""
        self._default_shortcuts = {
            # 文件操作
            "file_new": "Ctrl+N",
            "file_open": "Ctrl+O",
            "file_save": "Ctrl+S",
            "file_save_as": "Ctrl+Shift+S",
            "file_export": "Ctrl+E",
            "file_exit": "Ctrl+Q",
            
            # 编辑操作
            "edit_undo": "Ctrl+Z",
            "edit_redo": "Ctrl+Y",
            "edit_cut": "Ctrl+X",
            "edit_copy": "Ctrl+C",
            "edit_paste": "Ctrl+V",
            "edit_delete": "Delete",
            "edit_select_all": "Ctrl+A",
            
            # 视图操作
            "view_zoom_in": "Ctrl+=",
            "view_zoom_out": "Ctrl+-",
            "view_zoom_fit": "Ctrl+0",
            "view_zoom_actual": "Ctrl+1",
            
            # 工具
            "tool_select": "S",
            "tool_pan": "P",
            "tool_zoom": "Z",
            "tool_text": "T",
            "tool_shape": "R",
            "tool_arrow": "A",
            
            # 其他
            "help_about": "F1",
        }
    
    def _load_custom_shortcuts(self) -> None:
        """加载自定义快捷键"""
        user_config = self._config_manager.get_user_config()
        self._custom_shortcuts = user_config.custom_shortcuts.copy()
    
    def _save_custom_shortcuts(self) -> None:
        """保存自定义快捷键"""
        if self._config_manager:
            user_config = self._config_manager.get_user_config()
            user_config.custom_shortcuts = self._custom_shortcuts.copy()
            self._config_manager.save_user_config()
    
    def get_shortcut(self, action_name: str) -> str:
        """
        获取快捷键
        
        Args:
            action_name: 动作名称
            
        Returns:
            快捷键字符串
        """
        # 优先返回自定义快捷键
        if action_name in self._custom_shortcuts:
            return self._custom_shortcuts[action_name]
        return self._default_shortcuts.get(action_name, "")
    
    def set_shortcut(self, action_name: str, shortcut: str) -> tuple[bool, Optional[str]]:
        """
        设置快捷键
        
        Args:
            action_name: 动作名称
            shortcut: 快捷键字符串
            
        Returns:
            (是否成功, 冲突的动作名称)
        """
        # 检查冲突
        conflict_action = self._check_conflict(action_name, shortcut)
        if conflict_action:
            self.conflict_detected.emit(action_name, conflict_action, shortcut)
            return False, conflict_action
        
        # 设置快捷键
        self._custom_shortcuts[action_name] = shortcut
        
        # 保存
        self._save_custom_shortcuts()
        
        # 通知变更
        self.shortcut_changed.emit(action_name, shortcut)
        
        logger.info(f"快捷键已设置: {action_name} -> {shortcut}")
        return True, None
    
    def reset_shortcut(self, action_name: str) -> bool:
        """
        重置快捷键为默认值
        
        Args:
            action_name: 动作名称
            
        Returns:
            是否成功
        """
        if action_name in self._custom_shortcuts:
            del self._custom_shortcuts[action_name]
            self._save_custom_shortcuts()
            
            default = self._default_shortcuts.get(action_name, "")
            self.shortcut_changed.emit(action_name, default)
            return True
        return False
    
    def reset_all_shortcuts(self) -> None:
        """重置所有快捷键为默认值"""
        self._custom_shortcuts.clear()
        self._save_custom_shortcuts()
        logger.info("所有快捷键已重置为默认值")
    
    def _check_conflict(self, action_name: str, shortcut: str) -> Optional[str]:
        """
        检查快捷键冲突
        
        Args:
            action_name: 动作名称
            shortcut: 快捷键字符串
            
        Returns:
            冲突的动作名称（如果有）
        """
        if not shortcut:
            return None
        
        # 检查与其他自定义快捷键的冲突
        for other_action, other_shortcut in self._custom_shortcuts.items():
            if other_action != action_name and other_shortcut == shortcut:
                return other_action
        
        # 检查与默认快捷键的冲突
        for other_action, other_shortcut in self._default_shortcuts.items():
            if other_action != action_name and other_shortcut == shortcut:
                # 如果该快捷键已被自定义，则检查自定义值
                if other_action not in self._custom_shortcuts:
                    return other_action
        
        return None
    
    def get_all_shortcuts(self) -> Dict[str, str]:
        """
        获取所有快捷键
        
        Returns:
            快捷键字典 {action_name: shortcut}
        """
        all_shortcuts = self._default_shortcuts.copy()
        all_shortcuts.update(self._custom_shortcuts)
        return all_shortcuts
    
    def get_actions_by_shortcut(self, shortcut: str) -> List[str]:
        """
        根据快捷键查找动作
        
        Args:
            shortcut: 快捷键字符串
            
        Returns:
            动作名称列表
        """
        actions = []
        for action_name, action_shortcut in self.get_all_shortcuts().items():
            if action_shortcut == shortcut:
                actions.append(action_name)
        return actions
    
    def validate_shortcut(self, shortcut: str) -> tuple[bool, Optional[str]]:
        """
        验证快捷键格式
        
        Args:
            shortcut: 快捷键字符串
            
        Returns:
            (是否有效, 错误消息)
        """
        if not shortcut:
            return True, None
        
        try:
            # 尝试创建 QKeySequence 验证格式
            key_seq = QKeySequence(shortcut)
            if key_seq.isEmpty():
                return False, "无效的快捷键格式"
            return True, None
        except Exception as e:
            return False, f"快捷键格式错误: {e}"
    
    def format_shortcut(self, shortcut: str) -> str:
        """
        格式化快捷键显示
        
        Args:
            shortcut: 快捷键字符串
            
        Returns:
            格式化后的字符串
        """
        try:
            key_seq = QKeySequence(shortcut)
            return key_seq.toString()
        except Exception:
            return shortcut

