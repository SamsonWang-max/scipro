"""颜色编辑器"""
from typing import Optional
from PyQt6.QtWidgets import QPushButton, QLineEdit, QColorDialog, QHBoxLayout
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

from .base_editor import BaseEditor


class ColorEditor(BaseEditor):
    """颜色选择器（支持多种格式）"""
    
    def __init__(
        self,
        label: str = "",
        allow_alpha: bool = False,
        format: str = "hex",  # "hex", "rgb", "rgba"
        parent=None
    ):
        """
        初始化颜色编辑器
        
        Args:
            label: 标签
            allow_alpha: 是否允许透明度
            format: 颜色格式
            parent: 父部件
        """
        self._allow_alpha = allow_alpha
        self._format = format
        super().__init__(label, parent)
    
    def _create_widgets(self, layout: QHBoxLayout) -> None:
        """创建控件"""
        # 颜色按钮
        self._color_btn = QPushButton(self)
        self._color_btn.setFixedSize(40, 24)
        self._color_btn.clicked.connect(self._on_color_clicked)
        layout.addWidget(self._color_btn)
        
        # 颜色文本输入
        self._text_edit = QLineEdit(self)
        self._text_edit.setPlaceholderText("#RRGGBB")
        self._text_edit.textChanged.connect(self._on_text_changed)
        self._text_edit.editingFinished.connect(self._on_text_finished)
        layout.addWidget(self._text_edit)
    
    def _on_color_clicked(self) -> None:
        """颜色按钮点击"""
        current_color = self.get_value()
        if not isinstance(current_color, QColor):
            current_color = QColor(255, 255, 255)
        
        options = QColorDialog.ColorDialogOption.ShowAlphaChannel if self._allow_alpha else QColorDialog.ColorDialogOption()
        color = QColorDialog.getColor(current_color, self, options=options)
        
        if color.isValid():
            self.set_value(color)
            self.emit_value_changed()
    
    def _on_text_changed(self, text: str) -> None:
        """文本改变"""
        pass  # 不立即更新，等待编辑完成
    
    def _on_text_finished(self) -> None:
        """文本编辑完成"""
        text = self._text_edit.text()
        color = self._parse_color(text)
        if color:
            self.set_value(color)
            self.emit_value_changed()
    
    def _parse_color(self, text: str) -> Optional[QColor]:
        """解析颜色文本"""
        text = text.strip()
        
        # Hex 格式 (#RRGGBB 或 #RRGGBBAA)
        if text.startswith("#"):
            try:
                hex_text = text[1:]
                if len(hex_text) == 6:
                    return QColor.fromRgb(int(hex_text, 16))
                elif len(hex_text) == 8:
                    return QColor.fromRgba(int(hex_text, 16))
            except ValueError:
                pass
        
        # RGB/RGBA 格式 (255, 255, 255) 或 (255, 255, 255, 255)
        if text.startswith("(") and text.endswith(")"):
            try:
                values = [int(v.strip()) for v in text[1:-1].split(",")]
                if len(values) == 3:
                    return QColor(values[0], values[1], values[2])
                elif len(values) == 4:
                    return QColor(values[0], values[1], values[2], values[3])
            except (ValueError, IndexError):
                pass
        
        return None
    
    def _format_color(self, color: QColor) -> str:
        """格式化颜色"""
        if self._format == "hex":
            if self._allow_alpha:
                return color.name(QColor.NameFormat.HexArgb)
            else:
                return color.name()
        elif self._format == "rgb":
            return f"({color.red()}, {color.green()}, {color.blue()})"
        elif self._format == "rgba":
            return f"({color.red()}, {color.green()}, {color.blue()}, {color.alpha()})"
        return color.name()
    
    def _update_button_color(self, color: QColor) -> None:
        """更新按钮颜色"""
        style = f"background-color: {color.name()}; border: 1px solid #888;"
        self._color_btn.setStyleSheet(style)
    
    def get_value(self) -> QColor:
        """获取值"""
        return self._value if isinstance(self._value, QColor) else QColor(255, 255, 255)
    
    def set_value(self, value) -> None:
        """设置值"""
        if isinstance(value, QColor):
            self._value = value
        elif isinstance(value, (str, tuple, list)):
            color = self._parse_color(str(value)) if isinstance(value, str) else QColor(*value)
            if color:
                self._value = color
            else:
                self._value = QColor(255, 255, 255)
        else:
            self._value = QColor(255, 255, 255)
        
        self._update_button_color(self._value)
        self._text_edit.setText(self._format_color(self._value))

