"""尺寸编辑器"""
from PyQt6.QtWidgets import QDoubleSpinBox, QLabel, QHBoxLayout
from PyQt6.QtCore import QSizeF

from .base_editor import BaseEditor


class SizeEditor(BaseEditor):
    """尺寸编辑（宽×高）"""
    
    def __init__(
        self,
        label: str = "",
        min_value: float = 0.0,
        max_value: float = 999999.0,
        decimals: int = 2,
        parent=None
    ):
        """初始化尺寸编辑器"""
        self._min_value = min_value
        self._max_value = max_value
        self._decimals = decimals
        super().__init__(label, parent)
    
    def _create_widgets(self, layout: QHBoxLayout) -> None:
        """创建控件"""
        # 宽度
        layout.addWidget(QLabel("宽:", self))
        self._width_spin = QDoubleSpinBox(self)
        self._width_spin.setRange(self._min_value, self._max_value)
        self._width_spin.setDecimals(self._decimals)
        self._width_spin.valueChanged.connect(self.emit_value_changed)
        layout.addWidget(self._width_spin)
        
        # 高度
        layout.addWidget(QLabel("高:", self))
        self._height_spin = QDoubleSpinBox(self)
        self._height_spin.setRange(self._min_value, self._max_value)
        self._height_spin.setDecimals(self._decimals)
        self._height_spin.valueChanged.connect(self.emit_value_changed)
        layout.addWidget(self._height_spin)
    
    def get_value(self) -> QSizeF:
        """获取值"""
        return QSizeF(self._width_spin.value(), self._height_spin.value())
    
    def set_value(self, value) -> None:
        """设置值"""
        if isinstance(value, QSizeF):
            self._width_spin.setValue(value.width())
            self._height_spin.setValue(value.height())
        elif isinstance(value, (tuple, list)) and len(value) >= 2:
            self._width_spin.setValue(float(value[0]))
            self._height_spin.setValue(float(value[1]))

