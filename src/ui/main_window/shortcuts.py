"""
快捷键管理
Shortcut Management
"""

from typing import Dict, Optional
from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QWidget


class ShortcutManager:
    """快捷键管理器"""
    
    def __init__(self, parent: QWidget):
        """
        初始化
        
        Args:
            parent: 父部件
        """
        self._parent = parent
        self._shortcuts: Dict[str, QShortcut] = {}
        
        # 定义快捷键映射
        self._shortcut_map = {
            # 文件操作
            "file.new": (QKeySequence.StandardKey.New, "新建"),
            "file.open": (QKeySequence.StandardKey.Open, "打开"),
            "file.save": (QKeySequence.StandardKey.Save, "保存"),
            "file.save_as": (QKeySequence("Ctrl+Shift+S"), "另存为"),
            "file.export": (QKeySequence("Ctrl+E"), "导出"),
            "file.quit": (QKeySequence.StandardKey.Quit, "退出"),
            
            # 编辑操作
            "edit.undo": (QKeySequence.StandardKey.Undo, "撤销"),
            "edit.redo": (QKeySequence.StandardKey.Redo, "重做"),
            "edit.cut": (QKeySequence.StandardKey.Cut, "剪切"),
            "edit.copy": (QKeySequence.StandardKey.Copy, "复制"),
            "edit.paste": (QKeySequence.StandardKey.Paste, "粘贴"),
            "edit.delete": (QKeySequence.StandardKey.Delete, "删除"),
            "edit.select_all": (QKeySequence.StandardKey.SelectAll, "全选"),
            
            # 视图操作
            "view.zoom_in": (QKeySequence.StandardKey.ZoomIn, "放大"),
            "view.zoom_out": (QKeySequence.StandardKey.ZoomOut, "缩小"),
            "view.zoom_fit": (QKeySequence("Ctrl+0"), "适应窗口"),
            "view.zoom_100": (QKeySequence("Ctrl+1"), "100%"),
            "view.fullscreen": (QKeySequence("F11"), "全屏"),
            
            # 插入操作
            "insert.image": (QKeySequence("Ctrl+I"), "插入图像"),
            "insert.chart": (QKeySequence("Ctrl+H"), "插入图表"),
            "insert.text": (QKeySequence("Ctrl+T"), "插入文本"),
            
            # 工具
            "tools.settings": (QKeySequence("Ctrl+,"), "设置"),
            
            # 帮助
            "help.documentation": (QKeySequence.StandardKey.HelpContents, "文档"),
        }
    
    def register_shortcut(
        self,
        key: str,
        callback,
        sequence: Optional[QKeySequence] = None,
    ) -> QShortcut:
        """
        注册快捷键
        
        Args:
            key: 快捷键键名
            callback: 回调函数
            sequence: 键序列（None 使用默认）
            
        Returns:
            QShortcut 对象
        """
        if sequence is None:
            if key in self._shortcut_map:
                sequence, _ = self._shortcut_map[key]
            else:
                raise ValueError(f"未知的快捷键键名: {key}")
        
        shortcut = QShortcut(sequence, self._parent)
        shortcut.activated.connect(callback)
        
        self._shortcuts[key] = shortcut
        return shortcut
    
    def get_shortcut_text(self, key: str) -> str:
        """获取快捷键文本"""
        if key in self._shortcut_map:
            sequence, _ = self._shortcut_map[key]
            return sequence.toString()
        return ""

