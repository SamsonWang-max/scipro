"""
尺寸配置面板
Size Panel

配置导出尺寸
"""

from typing import Dict, Any
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QGroupBox, QRadioButton,
    QButtonGroup, QComboBox, QSpinBox, QDoubleSpinBox,
    QLabel, QCheckBox
)
from PyQt6.QtCore import pyqtSignal

from src.utils.logger import get_logger

logger = get_logger(__name__)


class SizePanel(QWidget):
    """尺寸配置面板"""
    
    # 信号
    config_changed = pyqtSignal(dict)  # config update
    
    def __init__(self, parent=None):
        """初始化尺寸面板"""
        super().__init__(parent)
        
        self._config: Dict[str, Any] = {}
        self._preset_group = QButtonGroup(self)
        
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 预设尺寸
        preset_group = QGroupBox("预设尺寸", self)
        preset_layout = QVBoxLayout()
        
        presets = [
            ("single_column", "单栏（3.5 英寸）", 3.5, None),
            ("double_column", "双栏（7 英寸）", 7.0, None),
            ("full_page", "全页", 8.5, 11.0),
            ("a4", "A4", 8.27, 11.69),
            ("letter", "Letter", 8.5, 11.0),
            ("custom", "自定义", None, None),
        ]
        
        for preset_id, preset_name, width, height in presets:
            radio = QRadioButton(preset_name, self)
            radio.setData(preset_id)
            self._preset_group.addButton(radio)
            radio.toggled.connect(lambda checked, pid=preset_id: checked and self._on_preset_selected(pid))
            preset_layout.addWidget(radio)
        
        preset_group.setLayout(preset_layout)
        layout.addWidget(preset_group)
        
        # 自定义尺寸
        custom_group = QGroupBox("自定义尺寸", self)
        custom_layout = QVBoxLayout()
        
        # 单位
        custom_layout.addWidget(QLabel("单位:", self))
        self._unit_combo = QComboBox(self)
        self._unit_combo.addItems(["英寸 (inch)", "厘米 (cm)", "毫米 (mm)", "像素 (px)"])
        self._unit_combo.currentTextChanged.connect(self._on_config_changed)
        custom_layout.addWidget(self._unit_combo)
        
        # 宽度
        custom_layout.addWidget(QLabel("宽度:", self))
        self._width_spin = QDoubleSpinBox(self)
        self._width_spin.setRange(1, 10000)
        self._width_spin.setValue(6.0)
        self._width_spin.setDecimals(2)
        self._width_spin.valueChanged.connect(self._on_config_changed)
        custom_layout.addWidget(self._width_spin)
        
        # 高度
        custom_layout.addWidget(QLabel("高度:", self))
        self._height_spin = QDoubleSpinBox(self)
        self._height_spin.setRange(1, 10000)
        self._height_spin.setValue(4.5)
        self._height_spin.setDecimals(2)
        self._height_spin.valueChanged.connect(self._on_config_changed)
        custom_layout.addWidget(self._height_spin)
        
        # 宽高比锁定
        self._lock_aspect = QCheckBox("锁定宽高比", self)
        self._lock_aspect.toggled.connect(self._on_config_changed)
        custom_layout.addWidget(self._lock_aspect)
        
        custom_group.setLayout(custom_layout)
        layout.addWidget(custom_group)
        
        # DPI 设置
        dpi_group = QGroupBox("DPI 设置", self)
        dpi_layout = QVBoxLayout()
        
        self._dpi_group = QButtonGroup(self)
        dpi_presets = [72, 150, 300, 600, 1200]
        
        for dpi in dpi_presets:
            radio = QRadioButton(f"{dpi} DPI", self)
            self._dpi_group.addButton(radio)
            radio.toggled.connect(lambda checked, d=dpi: checked and self._on_dpi_selected(d))
            if dpi == 300:
                radio.setChecked(True)
            dpi_layout.addWidget(radio)
        
        # 自定义 DPI
        custom_dpi_layout = QHBoxLayout()
        custom_dpi_radio = QRadioButton("自定义:", self)
        self._dpi_group.addButton(custom_dpi_radio)
        custom_dpi_layout.addWidget(custom_dpi_radio)
        
        self._custom_dpi_spin = QSpinBox(self)
        self._custom_dpi_spin.setRange(1, 4800)
        self._custom_dpi_spin.setValue(300)
        self._custom_dpi_spin.setEnabled(False)
        custom_dpi_radio.toggled.connect(self._custom_dpi_spin.setEnabled)
        custom_dpi_radio.toggled.connect(lambda checked: checked and self._on_dpi_selected(self._custom_dpi_spin.value()))
        self._custom_dpi_spin.valueChanged.connect(lambda: self._on_dpi_selected(self._custom_dpi_spin.value()))
        custom_dpi_layout.addWidget(self._custom_dpi_spin)
        custom_dpi_layout.addStretch()
        dpi_layout.addLayout(custom_dpi_layout)
        
        dpi_group.setLayout(dpi_layout)
        layout.addWidget(dpi_group)
        
        layout.addStretch()
    
    def _on_preset_selected(self, preset_id: str) -> None:
        """预设选择"""
        presets = {
            "single_column": (3.5, None),
            "double_column": (7.0, None),
            "full_page": (8.5, 11.0),
            "a4": (8.27, 11.69),
            "letter": (8.5, 11.0),
        }
        
        if preset_id in presets:
            width, height = presets[preset_id]
            self._width_spin.setValue(width)
            if height:
                self._height_spin.setValue(height)
        
        self._config["preset"] = preset_id
        self._on_config_changed()
    
    def _on_dpi_selected(self, dpi: int) -> None:
        """DPI 选择"""
        self._config["dpi"] = dpi
        self._on_config_changed()
    
    def _on_config_changed(self) -> None:
        """配置改变"""
        # 获取单位
        unit_text = self._unit_combo.currentText()
        unit_map = {
            "英寸 (inch)": "inch",
            "厘米 (cm)": "cm",
            "毫米 (mm)": "mm",
            "像素 (px)": "px",
        }
        unit = unit_map.get(unit_text, "inch")
        
        width = self._width_spin.value()
        height = self._height_spin.value()
        
        # 转换为英寸
        if unit == "cm":
            width = width / 2.54
            height = height / 2.54
        elif unit == "mm":
            width = width / 25.4
            height = height / 25.4
        elif unit == "px":
            # 根据 DPI 转换
            dpi = self._config.get("dpi", 300)
            width = width / dpi
            height = height / dpi
        
        self._config["width"] = width
        self._config["height"] = height
        self._config["unit"] = unit
        self._config["lock_aspect"] = self._lock_aspect.isChecked()
        
        self.config_changed.emit({
            "size": {
                "width": width,
                "height": height,
                "unit": unit,
                "lock_aspect": self._lock_aspect.isChecked(),
            },
            "dpi": self._config.get("dpi", 300),
        })
    
    def set_config(self, config: Dict[str, Any]) -> None:
        """设置配置"""
        self._config = config
        
        # 尺寸
        size = config.get("size", {})
        width = size.get("width", 6.0)
        height = size.get("height", 4.5)
        
        unit = size.get("unit", "inch")
        unit_map = {"inch": "英寸 (inch)", "cm": "厘米 (cm)", "mm": "毫米 (mm)", "px": "像素 (px)"}
        self._unit_combo.setCurrentText(unit_map.get(unit, "英寸 (inch)"))
        
        # 转换回显示单位
        if unit == "cm":
            width = width * 2.54
            height = height * 2.54
        elif unit == "mm":
            width = width * 25.4
            height = height * 25.4
        
        self._width_spin.setValue(width)
        self._height_spin.setValue(height)
        self._lock_aspect.setChecked(size.get("lock_aspect", False))
        
        # DPI
        dpi = config.get("dpi", 300)
        self._config["dpi"] = dpi
    
    def get_config(self) -> Dict[str, Any]:
        """获取配置"""
        return {
            "size": {
                "width": self._config.get("width", 6.0),
                "height": self._config.get("height", 4.5),
                "unit": self._config.get("unit", "inch"),
                "lock_aspect": self._config.get("lock_aspect", False),
            },
            "dpi": self._config.get("dpi", 300),
        }

