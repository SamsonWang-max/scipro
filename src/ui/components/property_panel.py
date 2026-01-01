"""
属性面板
Property Panel

显示和编辑选中对象的属性
"""

from typing import Any, Dict, Optional

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QScrollArea, QFormLayout, QLabel,
    QLineEdit, QSpinBox, QDoubleSpinBox,
    QCheckBox, QComboBox, QColorDialog,
    QPushButton, QGroupBox,
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor


class ColorButton(QPushButton):
    """颜色选择按钮"""
    
    color_changed = pyqtSignal(QColor)
    
    def __init__(self, color: QColor = QColor("#000000"), parent=None):
        super().__init__(parent)
        self._color = color
        self._update_style()
        self.clicked.connect(self._on_clicked)
        
    @property
    def color(self) -> QColor:
        return self._color
        
    @color.setter
    def color(self, value: QColor) -> None:
        self._color = value
        self._update_style()
        
    def _update_style(self) -> None:
        self.setStyleSheet(
            f"background-color: {self._color.name()}; "
            f"border: 1px solid #999; "
            f"min-width: 60px; max-height: 24px;"
        )
        
    def _on_clicked(self) -> None:
        color = QColorDialog.getColor(self._color, self, "选择颜色")
        if color.isValid():
            self.color = color
            self.color_changed.emit(color)


class PropertyPanel(QWidget):
    """
    属性面板
    
    显示和编辑选中对象的属性
    """
    
    # 信号
    property_changed = pyqtSignal(str, object)  # 属性名, 新值
    
    def __init__(self, parent: Optional[QWidget] = None):
        """初始化属性面板"""
        super().__init__(parent)
        
        self._current_object = None
        self._property_widgets: Dict[str, QWidget] = {}
        
        self._init_ui()
        
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(4)
        
        # 标题
        title_label = QLabel("属性")
        title_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(title_label)
        
        # 滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        # 内容区域
        self._content_widget = QWidget()
        self._content_layout = QVBoxLayout(self._content_widget)
        self._content_layout.setContentsMargins(0, 0, 0, 0)
        self._content_layout.setSpacing(8)
        
        scroll_area.setWidget(self._content_widget)
        layout.addWidget(scroll_area)
        
        # 添加默认的属性组
        self._add_transform_group()
        self._add_style_group()
        self._add_text_group()
        
        # 添加弹簧
        self._content_layout.addStretch()
        
    def _add_transform_group(self) -> None:
        """添加变换属性组"""
        group = QGroupBox("变换")
        form = QFormLayout(group)
        form.setContentsMargins(8, 8, 8, 8)
        
        # 位置
        x_spin = QDoubleSpinBox()
        x_spin.setRange(-10000, 10000)
        x_spin.valueChanged.connect(lambda v: self._on_property_changed("x", v))
        form.addRow("X:", x_spin)
        self._property_widgets["x"] = x_spin
        
        y_spin = QDoubleSpinBox()
        y_spin.setRange(-10000, 10000)
        y_spin.valueChanged.connect(lambda v: self._on_property_changed("y", v))
        form.addRow("Y:", y_spin)
        self._property_widgets["y"] = y_spin
        
        # 尺寸
        width_spin = QDoubleSpinBox()
        width_spin.setRange(0, 10000)
        width_spin.valueChanged.connect(lambda v: self._on_property_changed("width", v))
        form.addRow("宽度:", width_spin)
        self._property_widgets["width"] = width_spin
        
        height_spin = QDoubleSpinBox()
        height_spin.setRange(0, 10000)
        height_spin.valueChanged.connect(lambda v: self._on_property_changed("height", v))
        form.addRow("高度:", height_spin)
        self._property_widgets["height"] = height_spin
        
        # 旋转
        rotation_spin = QDoubleSpinBox()
        rotation_spin.setRange(-360, 360)
        rotation_spin.setSuffix("°")
        rotation_spin.valueChanged.connect(lambda v: self._on_property_changed("rotation", v))
        form.addRow("旋转:", rotation_spin)
        self._property_widgets["rotation"] = rotation_spin
        
        self._content_layout.addWidget(group)
        
    def _add_style_group(self) -> None:
        """添加样式属性组"""
        group = QGroupBox("样式")
        form = QFormLayout(group)
        form.setContentsMargins(8, 8, 8, 8)
        
        # 填充颜色
        fill_color = ColorButton(QColor("#FFFFFF"))
        fill_color.color_changed.connect(lambda c: self._on_property_changed("fill_color", c.name()))
        form.addRow("填充:", fill_color)
        self._property_widgets["fill_color"] = fill_color
        
        # 边框颜色
        stroke_color = ColorButton(QColor("#000000"))
        stroke_color.color_changed.connect(lambda c: self._on_property_changed("stroke_color", c.name()))
        form.addRow("边框:", stroke_color)
        self._property_widgets["stroke_color"] = stroke_color
        
        # 边框宽度
        stroke_width = QDoubleSpinBox()
        stroke_width.setRange(0, 100)
        stroke_width.setSingleStep(0.5)
        stroke_width.valueChanged.connect(lambda v: self._on_property_changed("stroke_width", v))
        form.addRow("边框宽度:", stroke_width)
        self._property_widgets["stroke_width"] = stroke_width
        
        # 透明度
        opacity_spin = QSpinBox()
        opacity_spin.setRange(0, 100)
        opacity_spin.setSuffix("%")
        opacity_spin.valueChanged.connect(lambda v: self._on_property_changed("opacity", v / 100))
        form.addRow("透明度:", opacity_spin)
        self._property_widgets["opacity"] = opacity_spin
        
        self._content_layout.addWidget(group)
        
    def _add_text_group(self) -> None:
        """添加文本属性组"""
        group = QGroupBox("文本")
        form = QFormLayout(group)
        form.setContentsMargins(8, 8, 8, 8)
        
        # 字体
        font_combo = QComboBox()
        font_combo.addItems(["Arial", "Times New Roman", "Microsoft YaHei", "SimHei", "SimSun"])
        font_combo.currentTextChanged.connect(lambda t: self._on_property_changed("font_family", t))
        form.addRow("字体:", font_combo)
        self._property_widgets["font_family"] = font_combo
        
        # 字号
        font_size = QSpinBox()
        font_size.setRange(1, 200)
        font_size.setValue(12)
        font_size.valueChanged.connect(lambda v: self._on_property_changed("font_size", v))
        form.addRow("字号:", font_size)
        self._property_widgets["font_size"] = font_size
        
        # 粗体
        bold_check = QCheckBox()
        bold_check.stateChanged.connect(lambda s: self._on_property_changed("bold", s == Qt.CheckState.Checked.value))
        form.addRow("粗体:", bold_check)
        self._property_widgets["bold"] = bold_check
        
        # 斜体
        italic_check = QCheckBox()
        italic_check.stateChanged.connect(lambda s: self._on_property_changed("italic", s == Qt.CheckState.Checked.value))
        form.addRow("斜体:", italic_check)
        self._property_widgets["italic"] = italic_check
        
        self._content_layout.addWidget(group)
        
    def set_object(self, obj: Any) -> None:
        """
        设置要显示属性的对象
        
        Args:
            obj: 目标对象
        """
        self._current_object = obj
        self._update_values()
        
    def clear(self) -> None:
        """清除当前对象"""
        self._current_object = None
        
    def _update_values(self) -> None:
        """更新属性值显示"""
        if self._current_object is None:
            return
            
        # TODO: 根据对象类型更新属性值
        pass
        
    def _on_property_changed(self, name: str, value: Any) -> None:
        """属性值变化"""
        if self._current_object is not None:
            self.property_changed.emit(name, value)

