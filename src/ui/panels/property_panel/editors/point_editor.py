"""坐标点编辑器"""
from PyQt6.QtWidgets import QDoubleSpinBox, QLabel, QHBoxLayout
from PyQt6.QtCore import QPointF

from .base_editor import BaseEditor


class PointEditor(BaseEditor):
    """坐标点编辑（X, Y）"""
    
    def __init__(
        self,
        label: str = "",
        min_value: float = -999999.0,
        max_value: float = 999999.0,
        decimals: int = 2,
        parent=None
    ):
        """初始化坐标点编辑器"""
        self._min_value = min_value
        self._max_value = max_value
        self._decimals = decimals
        super().__init__(label, parent)
    
    def _create_widgets(self, layout: QHBoxLayout) -> None:
        """创建控件"""
        # X 坐标
        layout.addWidget(QLabel("X:", self))
        self._x_spin = QDoubleSpinBox(self)
        self._x_spin.setRange(self._min_value, self._max_value)
        self._x_spin.setDecimals(self._decimals)
        self._x_spin.valueChanged.connect(self.emit_value_changed)
        layout.addWidget(self._x_spin)
        
        # Y 坐标
        layout.addWidget(QLabel("Y:", self))
        self._y_spin = QDoubleSpinBox(self)
        self._y_spin.setRange(self._min_value, self._max_value)
        self._y_spin.setDecimals(self._decimals)
        self._y_spin.valueChanged.connect(self.emit_value_changed)
        layout.addWidget(self._y_spin)
    
    def get_value(self) -> QPointF:
        """获取值"""
        return QPointF(self._x_spin.value(), self._y_spin.value())
    
    def set_value(self, value) -> None:
        """设置值"""
        if isinstance(value, QPointF):
            self._x_spin.setValue(value.x())
            self._y_spin.setValue(value.y())
        elif isinstance(value, (tuple, list)) and len(value) >= 2:
            self._x_spin.setValue(float(value[0]))
            self._y_spin.setValue(float(value[1]))

