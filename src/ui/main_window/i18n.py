"""
国际化支持
Internationalization Support
"""

from typing import Dict
from PyQt6.QtCore import QTranslator, QLocale


class TranslatorManager:
    """翻译管理器"""
    
    def __init__(self):
        """初始化"""
        self._translators: Dict[str, QTranslator] = {}
        self._current_language = "zh_CN"
    
    def load_translation(self, language: str, app) -> bool:
        """
        加载翻译文件
        
        Args:
            language: 语言代码 (zh_CN, en_US)
            app: QApplication 实例
            
        Returns:
            是否成功加载
        """
        # 移除旧翻译
        for translator in self._translators.values():
            app.removeTranslator(translator)
        
        self._translators.clear()
        
        # 加载新翻译
        translator = QTranslator()
        loaded = translator.load(f"scivis_{language}", ":/translations")
        
        if loaded:
            app.installTranslator(translator)
            self._translators[language] = translator
            self._current_language = language
            return True
        
        return False
    
    @property
    def current_language(self) -> str:
        """当前语言"""
        return self._current_language


# 翻译文本映射（简化版，实际应该从 .ts 文件加载）
_TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "zh_CN": {
        "File": "文件",
        "Edit": "编辑",
        "View": "视图",
        "Insert": "插入",
        "Format": "格式",
        "Tools": "工具",
        "Help": "帮助",
    },
    "en_US": {
        "File": "File",
        "Edit": "Edit",
        "View": "View",
        "Insert": "Insert",
        "Format": "Format",
        "Tools": "Tools",
        "Help": "Help",
    },
}


def tr(key: str, language: str = "zh_CN") -> str:
    """
    翻译文本
    
    Args:
        key: 文本键
        language: 语言代码
        
    Returns:
        翻译后的文本
    """
    return _TRANSLATIONS.get(language, {}).get(key, key)

