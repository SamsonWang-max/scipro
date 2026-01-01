"""
图表类型标签页
Chart Type Tab

选择图表类型
"""

from typing import Dict, Any
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QGridLayout, QPushButton,
    QGroupBox, QComboBox, QLabel
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIcon

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ChartTypeTab(QWidget):
    """图表类型标签页"""
    
    # 信号
    config_changed = pyqtSignal(dict)  # config update
    
    def __init__(self, parent=None):
        """初始化图表类型标签页"""
        super().__init__(parent)
        
        self._config: Dict[str, Any] = {}
        self._current_type = "line"
        self._type_buttons: Dict[str, QPushButton] = {}
        
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 图表类型网格
        type_group = QGroupBox("图表类型", self)
        type_layout = QGridLayout()
        
        # 定义图表类型
        chart_types = [
            # 折线类
            ("line", "折线图", 0, 0),
            ("area", "面积图", 0, 1),
            ("step", "阶梯图", 0, 2),
            
            # 柱状图类
            ("bar", "柱状图", 1, 0),
            ("barh", "水平柱状图", 1, 1),
            ("bar_grouped", "分组柱状图", 1, 2),
            ("bar_stacked", "堆叠柱状图", 1, 3),
            
            # 散点类
            ("scatter", "散点图", 2, 0),
            ("bubble", "气泡图", 2, 1),
            
            # 饼图类
            ("pie", "饼图", 3, 0),
            ("donut", "环形图", 3, 1),
            
            # 统计类
            ("box", "箱线图", 4, 0),
            ("violin", "小提琴图", 4, 1),
            
            # 其他
            ("heatmap", "热力图", 5, 0),
            ("radar", "雷达图", 5, 1),
            ("roc", "ROC 曲线", 6, 0),
            ("pr", "PR 曲线", 6, 1),
        ]
        
        for chart_id, chart_name, row, col in chart_types:
            btn = QPushButton(chart_name, self)
            btn.setCheckable(True)
            btn.setMinimumHeight(40)
            btn.clicked.connect(lambda checked, cid=chart_id: self._on_type_selected(cid))
            type_layout.addWidget(btn, row, col)
            self._type_buttons[chart_id] = btn
        
        # 默认选中折线图
        if "line" in self._type_buttons:
            self._type_buttons["line"].setChecked(True)
        
        type_group.setLayout(type_layout)
        layout.addWidget(type_group)
        
        # 子类型选项
        subtype_group = QGroupBox("子类型选项", self)
        subtype_layout = QVBoxLayout()
        
        self._subtype_label = QLabel("子类型:", self)
        subtype_layout.addWidget(self._subtype_label)
        
        self._subtype_combo = QComboBox(self)
        self._subtype_combo.currentTextChanged.connect(self._on_subtype_changed)
        subtype_layout.addWidget(self._subtype_combo)
        
        subtype_group.setLayout(subtype_layout)
        layout.addWidget(subtype_group)
        
        layout.addStretch()
    
    def _on_type_selected(self, chart_type: str) -> None:
        """类型选择"""
        # 取消其他按钮
        for btn_id, btn in self._type_buttons.items():
            if btn_id != chart_type:
                btn.setChecked(False)
        
        self._current_type = chart_type
        
        # 更新子类型选项
        self._update_subtypes(chart_type)
        
        # 发射配置改变
        self.config_changed.emit({"type": chart_type})
    
    def _update_subtypes(self, chart_type: str) -> None:
        """更新子类型选项"""
        self._subtype_combo.clear()
        
        subtypes_map = {
            "line": ["标准", "平滑", "阶梯"],
            "bar": ["垂直", "水平", "分组", "堆叠"],
            "scatter": ["标准", "密度", "回归线"],
            "pie": ["标准", "环形", "3D"],
            "heatmap": ["标准", "聚类", "归一化"],
        }
        
        subtypes = subtypes_map.get(chart_type, [])
        if subtypes:
            self._subtype_combo.addItems(subtypes)
            self._subtype_label.setVisible(True)
            self._subtype_combo.setVisible(True)
        else:
            self._subtype_label.setVisible(False)
            self._subtype_combo.setVisible(False)
    
    def _on_subtype_changed(self, subtype: str) -> None:
        """子类型改变"""
        self.config_changed.emit({
            "type": self._current_type,
            "subtype": subtype,
        })
    
    def set_config(self, config: Dict[str, Any]) -> None:
        """设置配置"""
        self._config = config
        
        chart_type = config.get("type", "line")
        if chart_type in self._type_buttons:
            self._on_type_selected(chart_type)
        
        subtype = config.get("subtype")
        if subtype:
            index = self._subtype_combo.findText(subtype)
            if index >= 0:
                self._subtype_combo.setCurrentIndex(index)
    
    def get_config(self) -> Dict[str, Any]:
        """获取配置"""
        return {
            "type": self._current_type,
            "subtype": self._subtype_combo.currentText() if self._subtype_combo.isVisible() else None,
        }

