"""范围编辑器"""
from PyQt6.QtWidgets import QDoubleSpinBox, QLabel, QHBoxLayout

from .base_editor import BaseEditor


class RangeEditor(BaseEditor):
    """范围编辑（最小-最大）"""
    
    def __init__(
        self,
        label: str = "",
        min_value: float = -999999.0,
        max_value: float = 999999.0,
        decimals: int = 2,
        parent=None
    ):
        """初始化范围编辑器"""
        self._min_value = min_value
        self._max_value = max_value
        self._decimals = decimals
        super().__init__(label, parent)
    
    def _create_widgets(self, layout: QHBoxLayout) -> None:
        """创建控件"""
        # 最小值
        layout.addWidget(QLabel("最小:", self))
        self._min_spin = QDoubleSpinBox(self)
        self._min_spin.setRange(self._min_value, self._max_value)
        self._min_spin.setDecimals(self._decimals)
        self._min_spin.valueChanged.connect(self._on_value_changed)
        layout.addWidget(self._min_spin)
        
        # 最大值
        layout.addWidget(QLabel("最大:", self))
        self._max_spin = QDoubleSpinBox(self)
        self._max_spin.setRange(self._min_value, self._max_value)
        self._max_spin.setDecimals(self._decimals)
        self._max_spin.valueChanged.connect(self._on_value_changed)
        layout.addWidget(self._max_spin)
    
    def _on_value_changed(self) -> None:
        """值改变"""
        # 确保最小值 <= 最大值
        if self._min_spin.value() > self._max_spin.value():
            self._max_spin.setValue(self._min_spin.value())
        if self._max_spin.value() < self._min_spin.value():
            self._min_spin.setValue(self._max_spin.value())
        self.emit_value_changed()
    
    def get_value(self) -> tuple:
        """获取值"""
        return (self._min_spin.value(), self._max_spin.value())
    
    def set_value(self, value) -> None:
        """设置值"""
        if isinstance(value, (tuple, list)) and len(value) >= 2:
            self._min_spin.setValue(float(value[0]))
            self._max_spin.setValue(float(value[1]))

