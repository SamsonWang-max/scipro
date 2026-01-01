"""
坐标轴标签页
Axis Tab

配置坐标轴
"""

from typing import Dict, Any
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QTabWidget, QGroupBox,
    QLabel, QLineEdit, QComboBox, QCheckBox,
    QDoubleSpinBox, QSpinBox
)
from PyQt6.QtCore import pyqtSignal

from src.utils.logger import get_logger

logger = get_logger(__name__)


class AxisTab(QWidget):
    """坐标轴标签页"""
    
    # 信号
    config_changed = pyqtSignal(dict)  # config update
    
    def __init__(self, parent=None):
        """初始化坐标轴标签页"""
        super().__init__(parent)
        
        self._config: Dict[str, Any] = {}
        
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 使用标签页组织 X/Y/次坐标轴
        self._axis_tabs = QTabWidget(self)
        
        # X 轴
        self._x_axis_widget = self._create_axis_widget("X")
        self._axis_tabs.addTab(self._x_axis_widget, "X 轴")
        
        # Y 轴
        self._y_axis_widget = self._create_axis_widget("Y")
        self._axis_tabs.addTab(self._y_axis_widget, "Y 轴")
        
        # 次 Y 轴
        self._y2_axis_widget = self._create_axis_widget("Y2")
        self._axis_tabs.addTab(self._y2_axis_widget, "次 Y 轴")
        
        layout.addWidget(self._axis_tabs)
        
        # 比例锁定
        lock_group = QGroupBox("比例锁定", self)
        lock_layout = QVBoxLayout()
        
        self._lock_aspect_check = QCheckBox("锁定宽高比", self)
        self._lock_aspect_check.toggled.connect(self._on_config_changed)
        lock_layout.addWidget(self._lock_aspect_check)
        
        self._aspect_ratio = QDoubleSpinBox(self)
        self._aspect_ratio.setRange(0.1, 10.0)
        self._aspect_ratio.setValue(1.0)
        self._aspect_ratio.setDecimals(2)
        self._aspect_ratio.setEnabled(False)
        self._lock_aspect_check.toggled.connect(self._aspect_ratio.setEnabled)
        lock_layout.addWidget(QLabel("宽高比:"))
        lock_layout.addWidget(self._aspect_ratio)
        
        lock_group.setLayout(lock_layout)
        layout.addWidget(lock_group)
        
        layout.addStretch()
    
    def _create_axis_widget(self, axis_name: str) -> QWidget:
        """创建坐标轴配置控件"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 标题
        title_group = QGroupBox("标题", self)
        title_layout = QVBoxLayout()
        
        title_layout.addWidget(QLabel("标题文本:", self))
        title_edit = QLineEdit(self)
        title_edit.textChanged.connect(self._on_config_changed)
        title_layout.addWidget(title_edit)
        setattr(self, f"_{axis_name.lower()}_title", title_edit)
        
        title_group.setLayout(title_layout)
        layout.addWidget(title_group)
        
        # 范围
        range_group = QGroupBox("范围", self)
        range_layout = QVBoxLayout()
        
        range_mode = QComboBox(self)
        range_mode.addItems(["自动", "手动"])
        range_mode.currentTextChanged.connect(self._on_config_changed)
        range_layout.addWidget(QLabel("范围模式:"))
        range_layout.addWidget(range_mode)
        setattr(self, f"_{axis_name.lower()}_range_mode", range_mode)
        
        range_layout.addWidget(QLabel("最小值:"))
        min_spin = QDoubleSpinBox(self)
        min_spin.setRange(-999999, 999999)
        min_spin.setEnabled(False)
        range_mode.currentTextChanged.connect(lambda text: min_spin.setEnabled(text == "手动"))
        range_layout.addWidget(min_spin)
        setattr(self, f"_{axis_name.lower()}_min", min_spin)
        
        range_layout.addWidget(QLabel("最大值:"))
        max_spin = QDoubleSpinBox(self)
        max_spin.setRange(-999999, 999999)
        max_spin.setEnabled(False)
        range_mode.currentTextChanged.connect(lambda text: max_spin.setEnabled(text == "手动"))
        range_layout.addWidget(max_spin)
        setattr(self, f"_{axis_name.lower()}_max", max_spin)
        
        range_group.setLayout(range_layout)
        layout.addWidget(range_group)
        
        # 刻度
        tick_group = QGroupBox("刻度", self)
        tick_layout = QVBoxLayout()
        
        tick_layout.addWidget(QLabel("刻度类型:"))
        scale_combo = QComboBox(self)
        scale_combo.addItems(["线性", "对数"])
        scale_combo.currentTextChanged.connect(self._on_config_changed)
        tick_layout.addWidget(scale_combo)
        setattr(self, f"_{axis_name.lower()}_scale", scale_combo)
        
        tick_layout.addWidget(QLabel("刻度间隔:"))
        interval_spin = QDoubleSpinBox(self)
        interval_spin.setRange(0.1, 10000)
        interval_spin.setValue(1.0)
        interval_spin.setEnabled(False)
        tick_layout.addWidget(interval_spin)
        setattr(self, f"_{axis_name.lower()}_interval", interval_spin)
        
        auto_interval = QCheckBox("自动间隔", self)
        auto_interval.setChecked(True)
        auto_interval.toggled.connect(interval_spin.setDisabled)
        tick_layout.addWidget(auto_interval)
        setattr(self, f"_{axis_name.lower()}_auto_interval", auto_interval)
        
        tick_layout.addWidget(QLabel("标签格式:"))
        format_edit = QLineEdit(self)
        format_edit.setPlaceholderText("例如: {:.2f}")
        format_edit.textChanged.connect(self._on_config_changed)
        tick_layout.addWidget(format_edit)
        setattr(self, f"_{axis_name.lower()}_format", format_edit)
        
        tick_group.setLayout(tick_layout)
        layout.addWidget(tick_group)
        
        # 网格线
        grid_group = QGroupBox("网格线", self)
        grid_layout = QVBoxLayout()
        
        show_grid = QCheckBox("显示网格线", self)
        show_grid.toggled.connect(self._on_config_changed)
        grid_layout.addWidget(show_grid)
        setattr(self, f"_{axis_name.lower()}_grid", show_grid)
        
        grid_group.setLayout(grid_layout)
        layout.addWidget(grid_group)
        
        # 轴线样式
        line_group = QGroupBox("轴线样式", self)
        line_layout = QVBoxLayout()
        
        line_layout.addWidget(QLabel("线宽:"))
        linewidth_spin = QDoubleSpinBox(self)
        linewidth_spin.setRange(0.1, 5.0)
        linewidth_spin.setValue(1.0)
        linewidth_spin.valueChanged.connect(self._on_config_changed)
        line_layout.addWidget(linewidth_spin)
        setattr(self, f"_{axis_name.lower()}_linewidth", linewidth_spin)
        
        line_group.setLayout(line_layout)
        layout.addWidget(line_group)
        
        layout.addStretch()
        
        return widget
    
    def _on_config_changed(self) -> None:
        """配置改变"""
        config = self.get_config()
        self.config_changed.emit(config)
    
    def set_config(self, config: Dict[str, Any]) -> None:
        """设置配置"""
        self._config = config
        
        axes_config = config.get("axes", {})
        
        # X 轴
        x_config = axes_config.get("x", {})
        if hasattr(self, "_x_title"):
            self._x_title.setText(x_config.get("title", "X"))
        if hasattr(self, "_x_range_mode"):
            self._x_range_mode.setCurrentText("手动" if x_config.get("range") != "auto" else "自动")
        if hasattr(self, "_x_scale"):
            self._x_scale.setCurrentText("对数" if x_config.get("scale") == "log" else "线性")
        if hasattr(self, "_x_grid"):
            self._x_grid.setChecked(x_config.get("grid", True))
        
        # Y 轴
        y_config = axes_config.get("y", {})
        if hasattr(self, "_y_title"):
            self._y_title.setText(y_config.get("title", "Y"))
        if hasattr(self, "_y_range_mode"):
            self._y_range_mode.setCurrentText("手动" if y_config.get("range") != "auto" else "自动")
        if hasattr(self, "_y_scale"):
            self._y_scale.setCurrentText("对数" if y_config.get("scale") == "log" else "线性")
        if hasattr(self, "_y_grid"):
            self._y_grid.setChecked(y_config.get("grid", True))
    
    def get_config(self) -> Dict[str, Any]:
        """获取配置"""
        axes_config = {}
        
        # X 轴
        x_config = {}
        if hasattr(self, "_x_title"):
            x_config["title"] = self._x_title.text()
        if hasattr(self, "_x_range_mode"):
            if self._x_range_mode.currentText() == "手动":
                if hasattr(self, "_x_min") and hasattr(self, "_x_max"):
                    x_config["range"] = [self._x_min.value(), self._x_max.value()]
            else:
                x_config["range"] = "auto"
        if hasattr(self, "_x_scale"):
            x_config["scale"] = "log" if self._x_scale.currentText() == "对数" else "linear"
        if hasattr(self, "_x_grid"):
            x_config["grid"] = self._x_grid.isChecked()
        axes_config["x"] = x_config
        
        # Y 轴
        y_config = {}
        if hasattr(self, "_y_title"):
            y_config["title"] = self._y_title.text()
        if hasattr(self, "_y_range_mode"):
            if self._y_range_mode.currentText() == "手动":
                if hasattr(self, "_y_min") and hasattr(self, "_y_max"):
                    y_config["range"] = [self._y_min.value(), self._y_max.value()]
            else:
                y_config["range"] = "auto"
        if hasattr(self, "_y_scale"):
            y_config["scale"] = "log" if self._y_scale.currentText() == "对数" else "linear"
        if hasattr(self, "_y_grid"):
            y_config["grid"] = self._y_grid.isChecked()
        axes_config["y"] = y_config
        
        return {"axes": axes_config}

