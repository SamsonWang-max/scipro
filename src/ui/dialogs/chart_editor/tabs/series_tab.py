"""
系列样式标签页
Series Tab

配置图表系列样式
"""

from typing import Dict, Any, List
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget,
    QListWidgetItem, QPushButton, QGroupBox, QComboBox,
    QLabel, QSpinBox, QDoubleSpinBox, QCheckBox, QLineEdit
)
from PyQt6.QtCore import Qt, pyqtSignal

from src.ui.panels.property_panel.editors.color_editor import ColorEditor

from src.utils.logger import get_logger

logger = get_logger(__name__)


class SeriesTab(QWidget):
    """系列样式标签页"""
    
    # 信号
    config_changed = pyqtSignal(dict)  # config update
    
    def __init__(self, parent=None):
        """初始化系列标签页"""
        super().__init__(parent)
        
        self._config: Dict[str, Any] = {}
        self._current_series_index = -1
        
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 系列列表
        list_group = QGroupBox("系列列表", self)
        list_layout = QVBoxLayout()
        
        self._series_list = QListWidget(self)
        self._series_list.setMaximumHeight(150)
        self._series_list.currentRowChanged.connect(self._on_series_selected)
        list_layout.addWidget(self._series_list)
        
        btn_layout = QHBoxLayout()
        
        self._add_btn = QPushButton("添加", self)
        self._add_btn.clicked.connect(self._on_add_series)
        btn_layout.addWidget(self._add_btn)
        
        self._delete_btn = QPushButton("删除", self)
        self._delete_btn.clicked.connect(self._on_delete_series)
        btn_layout.addWidget(self._delete_btn)
        
        self._up_btn = QPushButton("上移", self)
        self._up_btn.clicked.connect(self._on_move_up)
        btn_layout.addWidget(self._up_btn)
        
        self._down_btn = QPushButton("下移", self)
        self._down_btn.clicked.connect(self._on_move_down)
        btn_layout.addWidget(self._down_btn)
        
        list_layout.addLayout(btn_layout)
        list_group.setLayout(list_layout)
        layout.addWidget(list_group)
        
        # 系列配置
        config_group = QGroupBox("系列配置", self)
        config_layout = QVBoxLayout()
        
        # 名称
        config_layout.addWidget(QLabel("名称（图例显示）:", self))
        self._name_edit = QLineEdit(self)
        self._name_edit.textChanged.connect(self._on_config_changed)
        config_layout.addWidget(self._name_edit)
        
        # 颜色
        config_layout.addWidget(QLabel("颜色:", self))
        self._color_editor = ColorEditor(allow_alpha=False)
        self._color_editor.value_changed.connect(self._on_config_changed)
        config_layout.addWidget(self._color_editor)
        
        # 线型
        config_layout.addWidget(QLabel("线型:", self))
        self._linestyle_combo = QComboBox(self)
        self._linestyle_combo.addItems(["实线 (-)", "虚线 (--)", "点线 (:)", "点划线 (-.)", "无"])
        self._linestyle_combo.currentTextChanged.connect(self._on_config_changed)
        config_layout.addWidget(self._linestyle_combo)
        
        # 线宽
        config_layout.addWidget(QLabel("线宽:", self))
        self._linewidth_spin = QDoubleSpinBox(self)
        self._linewidth_spin.setRange(0.1, 10.0)
        self._linewidth_spin.setValue(1.5)
        self._linewidth_spin.setSingleStep(0.1)
        self._linewidth_spin.valueChanged.connect(self._on_config_changed)
        config_layout.addWidget(self._linewidth_spin)
        
        # 标记形状
        config_layout.addWidget(QLabel("标记形状:", self))
        self._marker_combo = QComboBox(self)
        self._marker_combo.addItems(["无", "圆 (o)", "方形 (s)", "三角形 (^)", "菱形 (d)", "星形 (*)", "加号 (+)"])
        self._marker_combo.currentTextChanged.connect(self._on_config_changed)
        config_layout.addWidget(self._marker_combo)
        
        # 标记大小
        config_layout.addWidget(QLabel("标记大小:", self))
        self._markersize_spin = QSpinBox(self)
        self._markersize_spin.setRange(0, 50)
        self._markersize_spin.setValue(0)
        self._markersize_spin.valueChanged.connect(self._on_config_changed)
        config_layout.addWidget(self._markersize_spin)
        
        # 填充样式
        config_layout.addWidget(QLabel("填充样式:", self))
        self._fillstyle_combo = QComboBox(self)
        self._fillstyle_combo.addItems(["无", "实心", "半透明"])
        self._fillstyle_combo.currentTextChanged.connect(self._on_config_changed)
        config_layout.addWidget(self._fillstyle_combo)
        
        # 误差线
        error_group = QGroupBox("误差线", self)
        error_layout = QVBoxLayout()
        
        self._errorbar_check = QCheckBox("显示误差线", self)
        self._errorbar_check.toggled.connect(self._on_config_changed)
        error_layout.addWidget(self._errorbar_check)
        
        self._errorbar_type = QComboBox(self)
        self._errorbar_type.addItems(["标准差", "标准误", "置信区间", "自定义"])
        self._errorbar_type.setEnabled(False)
        self._errorbar_check.toggled.connect(self._errorbar_type.setEnabled)
        error_layout.addWidget(QLabel("误差类型:"))
        error_layout.addWidget(self._errorbar_type)
        
        error_group.setLayout(error_layout)
        config_layout.addWidget(error_group)
        
        config_group.setLayout(config_layout)
        layout.addWidget(config_group)
        
        # 批量应用
        batch_group = QGroupBox("批量应用", self)
        batch_layout = QVBoxLayout()
        
        self._apply_color_btn = QPushButton("应用当前颜色到所有系列", self)
        self._apply_color_btn.clicked.connect(self._on_apply_color_to_all)
        batch_layout.addWidget(self._apply_color_btn)
        
        batch_group.setLayout(batch_layout)
        layout.addWidget(batch_group)
        
        layout.addStretch()
    
    def _on_series_selected(self, index: int) -> None:
        """系列选择"""
        self._current_series_index = index
        self._load_series_config()
    
    def _load_series_config(self) -> None:
        """加载系列配置"""
        if self._current_series_index < 0:
            return
        
        series_list = self._config.get("series", [])
        if self._current_series_index >= len(series_list):
            return
        
        series = series_list[self._current_series_index]
        
        self._name_edit.setText(series.get("name", ""))
        
        # 颜色
        color = series.get("color", "blue")
        from PyQt6.QtGui import QColor
        if isinstance(color, str):
            qcolor = QColor(color)
        else:
            qcolor = QColor(*color) if isinstance(color, (list, tuple)) else QColor(0, 0, 255)
        self._color_editor.set_value(qcolor)
        
        # 线型
        linestyle = series.get("linestyle", "-")
        linestyle_map = {"-": "实线 (-)", "--": "虚线 (--)", ":": "点线 (:)", "-.": "点划线 (-.)", "": "无"}
        self._linestyle_combo.setCurrentText(linestyle_map.get(linestyle, "实线 (-)"))
        
        self._linewidth_spin.setValue(series.get("linewidth", 1.5))
        
        # 标记
        marker = series.get("marker", "")
        marker_map = {"": "无", "o": "圆 (o)", "s": "方形 (s)", "^": "三角形 (^)", "d": "菱形 (d)", "*": "星形 (*)", "+": "加号 (+)"}
        self._marker_combo.setCurrentText(marker_map.get(marker, "无"))
        
        self._markersize_spin.setValue(series.get("markersize", 0))
        
        # 填充
        fillstyle = series.get("fillstyle", "none")
        fillstyle_map = {"none": "无", "full": "实心", "alpha": "半透明"}
        self._fillstyle_combo.setCurrentText(fillstyle_map.get(fillstyle, "无"))
        
        # 误差线
        errorbar = series.get("errorbar", {})
        self._errorbar_check.setChecked(errorbar.get("show", False))
        self._errorbar_type.setCurrentText(errorbar.get("type", "标准差"))
    
    def _on_config_changed(self) -> None:
        """配置改变"""
        if self._current_series_index < 0:
            return
        
        # 更新当前系列配置
        series_list = self._config.get("series", [])
        if self._current_series_index < len(series_list):
            series = series_list[self._current_series_index]
            
            series["name"] = self._name_edit.text()
            series["color"] = self._color_editor.get_value().name()
            
            # 线型映射
            linestyle_map = {"实线 (-)": "-", "虚线 (--)": "--", "点线 (:)": ":", "点划线 (-.)": "-.", "无": ""}
            series["linestyle"] = linestyle_map.get(self._linestyle_combo.currentText(), "-")
            
            series["linewidth"] = self._linewidth_spin.value()
            
            # 标记映射
            marker_map = {"无": "", "圆 (o)": "o", "方形 (s)": "s", "三角形 (^)": "^", "菱形 (d)": "d", "星形 (*)": "*", "加号 (+)": "+"}
            series["marker"] = marker_map.get(self._marker_combo.currentText(), "")
            
            series["markersize"] = self._markersize_spin.value()
            
            # 填充映射
            fillstyle_map = {"无": "none", "实心": "full", "半透明": "alpha"}
            series["fillstyle"] = fillstyle_map.get(self._fillstyle_combo.currentText(), "none")
            
            # 误差线
            series["errorbar"] = {
                "show": self._errorbar_check.isChecked(),
                "type": self._errorbar_type.currentText(),
            }
            
            # 更新列表显示
            item = self._series_list.item(self._current_series_index)
            if item:
                item.setText(series["name"] or f"系列 {self._current_series_index + 1}")
        
        self.config_changed.emit({"series": series_list})
    
    def _on_add_series(self) -> None:
        """添加系列"""
        series_list = self._config.get("series", [])
        new_series = {
            "name": f"系列 {len(series_list) + 1}",
            "color": "blue",
            "linestyle": "-",
            "linewidth": 1.5,
            "marker": "",
            "markersize": 0,
        }
        series_list.append(new_series)
        
        item = QListWidgetItem(new_series["name"])
        self._series_list.addItem(item)
        self._series_list.setCurrentRow(len(series_list) - 1)
        
        self.config_changed.emit({"series": series_list})
    
    def _on_delete_series(self) -> None:
        """删除系列"""
        if self._current_series_index < 0:
            return
        
        series_list = self._config.get("series", [])
        if self._current_series_index < len(series_list):
            series_list.pop(self._current_series_index)
            self._series_list.takeItem(self._current_series_index)
            
            if series_list:
                new_index = min(self._current_series_index, len(series_list) - 1)
                self._series_list.setCurrentRow(new_index)
            else:
                self._current_series_index = -1
        
        self.config_changed.emit({"series": series_list})
    
    def _on_move_up(self) -> None:
        """上移"""
        if self._current_series_index > 0:
            series_list = self._config.get("series", [])
            series_list[self._current_series_index], series_list[self._current_series_index - 1] = \
                series_list[self._current_series_index - 1], series_list[self._current_series_index]
            
            item = self._series_list.takeItem(self._current_series_index)
            self._series_list.insertItem(self._current_series_index - 1, item)
            self._series_list.setCurrentRow(self._current_series_index - 1)
            
            self.config_changed.emit({"series": series_list})
    
    def _on_move_down(self) -> None:
        """下移"""
        series_list = self._config.get("series", [])
        if self._current_series_index < len(series_list) - 1:
            series_list[self._current_series_index], series_list[self._current_series_index + 1] = \
                series_list[self._current_series_index + 1], series_list[self._current_series_index]
            
            item = self._series_list.takeItem(self._current_series_index)
            self._series_list.insertItem(self._current_series_index + 1, item)
            self._series_list.setCurrentRow(self._current_series_index + 1)
            
            self.config_changed.emit({"series": series_list})
    
    def _on_apply_color_to_all(self) -> None:
        """应用颜色到所有系列"""
        color = self._color_editor.get_value()
        series_list = self._config.get("series", [])
        
        for series in series_list:
            series["color"] = color.name()
        
        self.config_changed.emit({"series": series_list})
    
    def set_config(self, config: Dict[str, Any]) -> None:
        """设置配置"""
        self._config = config
        
        # 更新系列列表
        self._series_list.clear()
        series_list = config.get("series", [])
        
        for i, series in enumerate(series_list):
            item = QListWidgetItem(series.get("name", f"系列 {i+1}"))
            self._series_list.addItem(item)
        
        if series_list:
            self._series_list.setCurrentRow(0)
    
    def get_config(self) -> Dict[str, Any]:
        """获取配置"""
        return {
            "series": self._config.get("series", []),
        }

