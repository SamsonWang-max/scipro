"""
样式管理器
Style Manager

全局样式状态管理、应用、同步、历史等。
"""

from typing import Any, Dict, List, Optional, Callable, Union
from pathlib import Path
import json

try:
    import yaml
except ImportError:
    yaml = None

from .theme import Theme, PresetThemes
from .color import ColorPalette, PresetPalettes
from .font import FontConfig, PresetFonts


class StyleManager:
    """
    样式管理器
    
    管理全局样式状态，提供样式应用、同步、历史等功能。
    """
    
    _instance: Optional["StyleManager"] = None
    
    def __new__(cls) -> "StyleManager":
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """初始化样式管理器"""
        if self._initialized:
            return
        
        self._current_theme: Optional[Theme] = PresetThemes.default()
        self._history: List[Theme] = [self._current_theme]
        self._history_index: int = 0
        self._max_history: int = 20
        self._listeners: List[Callable[[Theme], None]] = []  # 样式变更监听器
        self._preview_mode: bool = False
        self._initialized = True
    
    @property
    def current_theme(self) -> Optional[Theme]:
        """当前主题"""
        return self._current_theme
    
    def set_theme(self, theme: Theme, save_history: bool = True) -> None:
        """
        设置主题
        
        Args:
            theme: 主题对象
            save_history: 是否保存到历史
        """
        old_theme = self._current_theme
        self._current_theme = theme
        
        if save_history:
            self._save_to_history()
        
        # 通知监听器
        self._notify_listeners(theme)
    
    def set_preset_theme(self, name: str) -> None:
        """
        设置预设主题
        
        Args:
            name: 主题名称
        """
        theme = PresetThemes.get(name)
        if theme:
            self.set_theme(theme)
        else:
            raise ValueError(f"未知的主题: {name}")
    
    def update_theme(self, **kwargs) -> None:
        """
        更新当前主题
        
        Args:
            **kwargs: 主题属性
        """
        if self._current_theme is None:
            raise ValueError("当前没有主题")
        
        # 创建覆盖版本
        new_theme = self._current_theme.override(**kwargs)
        self.set_theme(new_theme)
    
    def apply_theme(self, target: Any) -> None:
        """
        应用主题到目标对象
        
        Args:
            target: 目标对象（需要实现 apply_theme 方法）
        """
        if self._current_theme is None:
            return
        
        if hasattr(target, "apply_theme"):
            target.apply_theme(self._current_theme)
    
    def add_listener(self, callback: Callable[[Theme], None]) -> None:
        """
        添加样式变更监听器
        
        Args:
            callback: 回调函数
        """
        if callback not in self._listeners:
            self._listeners.append(callback)
    
    def remove_listener(self, callback: Callable[[Theme], None]) -> None:
        """移除监听器"""
        if callback in self._listeners:
            self._listeners.remove(callback)
    
    def _notify_listeners(self, theme: Theme) -> None:
        """通知所有监听器"""
        for listener in self._listeners:
            try:
                listener(theme)
            except Exception:
                pass  # 忽略监听器错误
    
    # ==================== 历史管理 ====================
    
    def _save_to_history(self) -> None:
        """保存到历史"""
        if self._current_theme is None:
            return
        
        # 移除当前位置之后的历史
        if self._history_index < len(self._history) - 1:
            self._history = self._history[:self._history_index + 1]
        
        # 添加新状态
        self._history.append(self._current_theme)
        self._history_index = len(self._history) - 1
        
        # 限制历史长度
        if len(self._history) > self._max_history:
            self._history.pop(0)
            self._history_index -= 1
    
    def undo(self) -> bool:
        """撤销"""
        if self._history_index > 0:
            self._history_index -= 1
            self._current_theme = self._history[self._history_index]
            self._notify_listeners(self._current_theme)
            return True
        return False
    
    def redo(self) -> bool:
        """重做"""
        if self._history_index < len(self._history) - 1:
            self._history_index += 1
            self._current_theme = self._history[self._history_index]
            self._notify_listeners(self._current_theme)
            return True
        return False
    
    def can_undo(self) -> bool:
        """是否可以撤销"""
        return self._history_index > 0
    
    def can_redo(self) -> bool:
        """是否可以重做"""
        return self._history_index < len(self._history) - 1
    
    # ==================== 预览模式 ====================
    
    def enable_preview(self, theme: Theme) -> None:
        """
        启用预览模式
        
        Args:
            theme: 预览主题
        """
        self._preview_mode = True
        self._preview_theme = theme
        self._notify_listeners(theme)
    
    def disable_preview(self) -> None:
        """禁用预览模式"""
        self._preview_mode = False
        if self._current_theme:
            self._notify_listeners(self._current_theme)
    
    def get_active_theme(self) -> Optional[Theme]:
        """获取活动主题（预览模式返回预览主题）"""
        if self._preview_mode and hasattr(self, "_preview_theme"):
            return self._preview_theme
        return self._current_theme
    
    # ==================== 序列化 ====================
    
    def export_theme(self, path: Union[str, Path], format: str = "json") -> None:
        """
        导出主题
        
        Args:
            path: 文件路径
            format: 格式 ("json" 或 "yaml")
        """
        if self._current_theme is None:
            raise ValueError("没有当前主题")
        
        data = self._current_theme.to_dict()
        
        path = Path(path)
        
        if format.lower() == "json":
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        elif format.lower() == "yaml":
            if yaml is None:
                raise ImportError("需要安装 PyYAML: pip install pyyaml")
            with open(path, "w", encoding="utf-8") as f:
                yaml.dump(data, f, allow_unicode=True, default_flow_style=False)
        else:
            raise ValueError(f"不支持的格式: {format}")
    
    def import_theme(self, path: Union[str, Path]) -> None:
        """
        导入主题
        
        Args:
            path: 文件路径
        """
        path = Path(path)
        
        if path.suffix.lower() == ".json":
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        elif path.suffix.lower() in [".yaml", ".yml"]:
            if yaml is None:
                raise ImportError("需要安装 PyYAML: pip install pyyaml")
            with open(path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
        else:
            raise ValueError(f"不支持的文件格式: {path.suffix}")
        
        theme = Theme.from_dict(data)
        self.set_theme(theme)
    
    def export_style_package(
        self,
        path: Union[str, Path],
        name: str,
        description: str = "",
    ) -> None:
        """
        导出样式包（包含主题、调色板、字体等）
        
        Args:
            path: 文件路径
            name: 包名称
            description: 描述
        """
        if self._current_theme is None:
            raise ValueError("没有当前主题")
        
        package = {
            "name": name,
            "description": description,
            "version": "1.0",
            "theme": self._current_theme.to_dict(),
            "palette": self._current_theme.palette.to_dict(),
            "font": self._current_theme.font.to_dict(),
        }
        
        path = Path(path)
        
        if path.suffix.lower() == ".json":
            with open(path, "w", encoding="utf-8") as f:
                json.dump(package, f, indent=2, ensure_ascii=False)
        else:
            raise ValueError(f"不支持的文件格式: {path.suffix}")
    
    def import_style_package(self, path: Union[str, Path]) -> None:
        """
        导入样式包
        
        Args:
            path: 文件路径
        """
        path = Path(path)
        
        with open(path, "r", encoding="utf-8") as f:
            if path.suffix.lower() == ".json":
                package = json.load(f)
            else:
                raise ValueError(f"不支持的文件格式: {path.suffix}")
        
        theme = Theme.from_dict(package["theme"])
        self.set_theme(theme)
    
    # ==================== 批量更新 ====================
    
    def batch_update(self, updates: Dict[str, Any]) -> None:
        """
        批量更新样式
        
        Args:
            updates: 更新字典
        """
        if self._current_theme is None:
            raise ValueError("没有当前主题")
        
        # 提取不同类别的更新
        theme_updates = {}
        
        if "palette" in updates:
            palette_name = updates["palette"]
            palette = PresetPalettes.get(palette_name)
            if palette:
                theme_updates["palette"] = palette
        
        if "font" in updates:
            font_name = updates["font"]
            font = PresetFonts.get(font_name)
            if font:
                theme_updates["font"] = font
        
        if "background_color" in updates:
            from .color import Color
            theme_updates["background_color"] = Color(hex_color=updates["background_color"])
        
        if "dpi" in updates:
            theme_updates["dpi"] = updates["dpi"]
        
        # 应用更新
        if theme_updates:
            self.update_theme(**theme_updates)
    
    # ==================== 验证 ====================
    
    def validate_theme(self, theme: Optional[Theme] = None) -> Dict[str, List[str]]:
        """
        验证主题
        
        Args:
            theme: 主题（None 表示当前主题）
            
        Returns:
            验证结果 {"warnings": [...], "errors": [...]}
        """
        target_theme = theme or self._current_theme
        if target_theme is None:
            return {"warnings": [], "errors": ["没有主题"], "valid": False}
        
        warnings = []
        errors = []
        
        # 检查调色板
        if not target_theme.palette.is_colorblind_friendly():
            warnings.append("调色板可能对色盲不友好")
        
        # 检查字体
        if target_theme.font.size < 6:
            errors.append("字体大小过小")
        elif target_theme.font.size < 8:
            warnings.append("字体大小可能过小")
        
        # 检查 DPI
        if target_theme.dpi < 150:
            errors.append("DPI 过低")
        elif target_theme.dpi < 300:
            warnings.append("DPI 低于推荐值 (300)")
        
        return {
            "warnings": warnings,
            "errors": errors,
            "valid": len(errors) == 0,
        }

