"""
图表编辑器对话框
Chart Editor Dialog

主导图编辑对话框框架
"""

from typing import Optional, Dict, Any
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget,
    QPushButton, QDialogButtonBox, QSplitter, QWidget
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QCloseEvent

from .preview_renderer import PreviewRenderer
from .tabs import (
    DataTab, ChartTypeTab, SeriesTab,
    AxisTab, LegendTab, AdvancedTab
)

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ChartEditorDialog(QDialog):
    """图表编辑器对话框"""
    
    # 信号
    chart_created = pyqtSignal(object)  # chart object
    chart_updated = pyqtSignal(object)  # chart object
    
    def __init__(self, chart_data: Optional[Dict] = None, parent=None):
        """
        初始化图表编辑器
        
        Args:
            chart_data: 现有图表数据（编辑模式）
            parent: 父窗口
        """
        super().__init__(parent)
        
        self.setWindowTitle("图表编辑器")
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)
        
        # 图表配置
        self._chart_config: Dict[str, Any] = chart_data or self._default_config()
        self._preview_dirty = True
        
        # 初始化 UI
        self._init_ui()
        self._init_connections()
        
        # 初始预览
        self._update_preview()
    
    def _default_config(self) -> Dict[str, Any]:
        """默认配置"""
        return {
            "type": "line",
            "data": {
                "x": [],
                "y": [],
                "series": [],
            },
            "series": [],
            "axes": {
                "x": {"title": "X", "range": "auto"},
                "y": {"title": "Y", "range": "auto"},
            },
            "legend": {"show": True, "position": "upper right"},
            "title": {"text": "", "show": False},
        }
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        
        # 主分割器
        splitter = QSplitter(Qt.Orientation.Horizontal, self)
        layout.addWidget(splitter)
        
        # 左侧：配置面板
        self._config_tabs = QTabWidget(self)
        self._config_tabs.setTabPosition(QTabWidget.TabPosition.North)
        
        # 添加各个标签页
        self._data_tab = DataTab(self)
        self._config_tabs.addTab(self._data_tab, "数据")
        
        self._chart_type_tab = ChartTypeTab(self)
        self._config_tabs.addTab(self._chart_type_tab, "图表类型")
        
        self._series_tab = SeriesTab(self)
        self._config_tabs.addTab(self._series_tab, "系列")
        
        self._axis_tab = AxisTab(self)
        self._config_tabs.addTab(self._axis_tab, "坐标轴")
        
        self._legend_tab = LegendTab(self)
        self._config_tabs.addTab(self._legend_tab, "图例与标题")
        
        self._advanced_tab = AdvancedTab(self)
        self._config_tabs.addTab(self._advanced_tab, "高级")
        
        splitter.addWidget(self._config_tabs)
        
        # 右侧：预览区域
        self._preview_renderer = PreviewRenderer(self)
        splitter.addWidget(self._preview_renderer)
        
        # 设置分割比例
        splitter.setSizes([400, 1000])
        
        # 按钮
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Cancel |
            QDialogButtonBox.StandardButton.Apply,
            self
        )
        
        self._ok_btn = button_box.button(QDialogButtonBox.StandardButton.Ok)
        self._cancel_btn = button_box.button(QDialogButtonBox.StandardButton.Cancel)
        self._apply_btn = button_box.button(QDialogButtonBox.StandardButton.Apply)
        
        layout.addWidget(button_box)
    
    def _init_connections(self) -> None:
        """初始化信号连接"""
        # 标签页信号
        self._data_tab.config_changed.connect(self._on_config_changed)
        self._chart_type_tab.config_changed.connect(self._on_config_changed)
        self._series_tab.config_changed.connect(self._on_config_changed)
        self._axis_tab.config_changed.connect(self._on_config_changed)
        self._legend_tab.config_changed.connect(self._on_config_changed)
        self._advanced_tab.config_changed.connect(self._on_config_changed)
        
        # 按钮信号
        self._ok_btn.clicked.connect(self._on_ok)
        self._cancel_btn.clicked.connect(self.reject)
        self._apply_btn.clicked.connect(self._on_apply)
        
        # 初始化标签页配置
        self._data_tab.set_config(self._chart_config)
        self._chart_type_tab.set_config(self._chart_config)
        self._series_tab.set_config(self._chart_config)
        self._axis_tab.set_config(self._chart_config)
        self._legend_tab.set_config(self._chart_config)
        self._advanced_tab.set_config(self._chart_config)
    
    def _on_config_changed(self, config_update: Dict[str, Any]) -> None:
        """配置改变"""
        self._chart_config.update(config_update)
        self._preview_dirty = True
        self._update_preview()
    
    def _update_preview(self) -> None:
        """更新预览"""
        if self._preview_dirty:
            self._preview_renderer.update_chart(self._chart_config)
            self._preview_dirty = False
    
    def _on_ok(self) -> None:
        """确定按钮"""
        self._on_apply()
        self.accept()
    
    def _on_apply(self) -> None:
        """应用按钮"""
        # 收集所有标签页的配置
        self._chart_config.update(self._data_tab.get_config())
        self._chart_config.update(self._chart_type_tab.get_config())
        self._chart_config.update(self._series_tab.get_config())
        self._chart_config.update(self._axis_tab.get_config())
        self._chart_config.update(self._legend_tab.get_config())
        self._chart_config.update(self._advanced_tab.get_config())
        
        # 创建图表对象
        chart_obj = self._create_chart_object()
        
        # 发射信号
        if hasattr(self, '_is_edit_mode') and self._is_edit_mode:
            self.chart_updated.emit(chart_obj)
        else:
            self.chart_created.emit(chart_obj)
        
        self._update_preview()
    
    def _create_chart_object(self) -> Any:
        """创建图表对象"""
        # TODO: 使用渲染引擎创建图表对象
        return {
            "type": "chart",
            "config": self._chart_config.copy(),
        }
    
    def get_chart_config(self) -> Dict[str, Any]:
        """获取图表配置"""
        return self._chart_config.copy()
    
    def save_template(self, name: str) -> None:
        """保存为模板"""
        # TODO: 保存配置为模板
        pass
    
    def load_template(self, name: str) -> None:
        """加载模板"""
        # TODO: 从模板加载配置
        pass

