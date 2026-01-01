"""模板面板"""
from typing import Optional, List, Dict
from PyQt6.QtWidgets import QListWidget, QListWidgetItem, QVBoxLayout, QLabel
from PyQt6.QtCore import pyqtSignal

from .base_panel import BasePanel

from src.utils.logger import get_logger

logger = get_logger(__name__)


class TemplatePanel(BasePanel):
    """模板面板"""
    
    # 信号
    template_selected = pyqtSignal(str)  # template name
    
    def __init__(self, parent=None):
        """初始化模板面板"""
        super().__init__("模板", parent)
        self._templates: Dict[str, Dict] = {}
        self._load_templates()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        # 调用基类方法创建布局
        super()._init_ui()
        layout = self.layout()
        
        # 模板列表
        self._list = QListWidget(self)
        self._list.itemDoubleClicked.connect(self._on_template_double_clicked)
        layout.addWidget(self._list)
    
    def _load_templates(self) -> None:
        """加载模板"""
        # 预定义模板
        templates = [
            {"name": "单栏论文布局", "category": "论文", "file": "single_column.json"},
            {"name": "双栏论文布局", "category": "论文", "file": "double_column.json"},
            {"name": "2xN 对比实验", "category": "实验", "file": "comparison_2xn.json"},
            {"name": "3xN 对比实验", "category": "实验", "file": "comparison_3xn.json"},
            {"name": "消融实验布局", "category": "实验", "file": "ablation.json"},
            {"name": "方法流程图", "category": "流程图", "file": "method_flowchart.json"},
            {"name": "网络架构图", "category": "流程图", "file": "network_architecture.json"},
        ]
        
        for template in templates:
            self._templates[template["name"]] = template
            item = QListWidgetItem(template["name"], self._list)
            item.setToolTip(f"类别: {template['category']}")
    
    def _on_template_double_clicked(self, item: QListWidgetItem) -> None:
        """模板双击"""
        template_name = item.text()
        self.template_selected.emit(template_name)

