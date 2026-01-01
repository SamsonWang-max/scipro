"""滑块编辑器"""
from PyQt6.QtWidgets import QSlider, QSpinBox, QHBoxLayout
from PyQt6.QtCore import Qt

from .base_editor import BaseEditor


class SliderEditor(BaseEditor):
    """滑块调节编辑器"""
    
    def __init__(
        self,
        label: str = "",
        min_value: int = 0,
        max_value: int = 100,
        orientation: Qt.Orientation = Qt.Orientation.Horizontal,
        parent=None
    ):
        """
        初始化滑块编辑器
        
        Args:
            label: 标签
            min_value: 最小值
            max_value: 最大值
            orientation: 方向
            parent: 父部件
        """
        self._min_value = min_value
        self._max_value = max_value
        self._orientation = orientation
        super().__init__(label, parent)
    
    def _create_widgets(self, layout: QHBoxLayout) -> None:
        """创建控件"""
        # 滑块
        self._slider = QSlider(self._orientation, self)
        self._slider.setRange(self._min_value, self._max_value)
        self._slider.valueChanged.connect(self._on_slider_changed)
        layout.addWidget(self._slider)
        
        # 数值显示
        self._spinbox = QSpinBox(self)
        self._spinbox.setRange(self._min_value, self._max_value)
        self._spinbox.valueChanged.connect(self._on_spinbox_changed)
        self._spinbox.setMaximumWidth(80)
        layout.addWidget(self._spinbox)
    
    def _on_slider_changed(self, value: int) -> None:
        """滑块改变"""
        self._spinbox.blockSignals(True)
        self._spinbox.setValue(value)
        self._spinbox.blockSignals(False)
        self.emit_value_changed()
    
    def _on_spinbox_changed(self, value: int) -> None:
        """数值框改变"""
        self._slider.blockSignals(True)
        self._slider.setValue(value)
        self._slider.blockSignals(False)
        self.emit_value_changed()
    
    def get_value(self) -> int:
        """获取值"""
        return self._slider.value()
    
    def set_value(self, value) -> None:
        """设置值"""
        if value is not None:
            val = int(value)
            val = max(self._min_value, min(self._max_value, val))
            self._slider.setValue(val)
            self._spinbox.setValue(val)

