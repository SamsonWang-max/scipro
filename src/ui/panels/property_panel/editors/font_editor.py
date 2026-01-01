"""字体编辑器"""
from PyQt6.QtWidgets import QFontComboBox, QSpinBox, QPushButton, QHBoxLayout
from PyQt6.QtGui import QFont, QFontDialog

from .base_editor import BaseEditor


class FontEditor(BaseEditor):
    """字体选择器"""
    
    def __init__(self, label: str = "", parent=None):
        """初始化字体编辑器"""
        super().__init__(label, parent)
    
    def _create_widgets(self, layout: QHBoxLayout) -> None:
        """创建控件"""
        # 字体族
        self._font_combo = QFontComboBox(self)
        self._font_combo.currentFontChanged.connect(self._on_font_changed)
        layout.addWidget(self._font_combo)
        
        # 字号
        self._size_spin = QSpinBox(self)
        self._size_spin.setRange(6, 144)
        self._size_spin.setValue(12)
        self._size_spin.valueChanged.connect(self._on_font_changed)
        layout.addWidget(self._size_spin)
        
        # 字体对话框按钮
        self._dialog_btn = QPushButton("...", self)
        self._dialog_btn.setFixedWidth(30)
        self._dialog_btn.clicked.connect(self._on_dialog_clicked)
        layout.addWidget(self._dialog_btn)
    
    def _on_font_changed(self) -> None:
        """字体改变"""
        font = self.get_value()
        self._value = font
        self.emit_value_changed()
    
    def _on_dialog_clicked(self) -> None:
        """对话框按钮点击"""
        current_font = self.get_value()
        font, ok = QFontDialog.getFont(current_font, self)
        if ok:
            self.set_value(font)
            self.emit_value_changed()
    
    def get_value(self) -> QFont:
        """获取值"""
        font = self._font_combo.currentFont()
        font.setPointSize(self._size_spin.value())
        return font
    
    def set_value(self, value) -> None:
        """设置值"""
        if isinstance(value, QFont):
            self._font_combo.setCurrentFont(value)
            self._size_spin.setValue(value.pointSize())
        elif isinstance(value, dict):
            if "family" in value:
                # 通过字体名设置
                font = QFont(value["family"])
                if "size" in value:
                    font.setPointSize(value["size"])
                if "bold" in value:
                    font.setBold(value["bold"])
                if "italic" in value:
                    font.setItalic(value["italic"])
                self.set_value(font)

