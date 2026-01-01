"""
工具栏
Toolbar

主工具栏和工具按钮
"""

from typing import Optional

from PyQt6.QtWidgets import (
    QToolBar, QToolButton, QWidget, QComboBox,
    QSpinBox, QLabel, QSizePolicy,
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QAction, QIcon


class MainToolBar(QToolBar):
    """
    主工具栏
    
    包含常用操作的快捷按钮
    """
    
    # 信号
    tool_selected = pyqtSignal(str)  # 工具选择
    zoom_changed = pyqtSignal(int)   # 缩放变化
    
    def __init__(self, parent: Optional[QWidget] = None):
        """初始化工具栏"""
        super().__init__("主工具栏", parent)
        
        self.setMovable(True)
        self.setIconSize(QSize(24, 24))
        
        self._init_actions()
        
    def _init_actions(self) -> None:
        """初始化工具栏动作"""
        # 文件操作
        new_action = QAction("新建", self)
        new_action.setToolTip("新建项目 (Ctrl+N)")
        self.addAction(new_action)
        
        open_action = QAction("打开", self)
        open_action.setToolTip("打开文件 (Ctrl+O)")
        self.addAction(open_action)
        
        save_action = QAction("保存", self)
        save_action.setToolTip("保存文件 (Ctrl+S)")
        self.addAction(save_action)
        
        self.addSeparator()
        
        # 编辑操作
        undo_action = QAction("撤销", self)
        undo_action.setToolTip("撤销 (Ctrl+Z)")
        self.addAction(undo_action)
        
        redo_action = QAction("重做", self)
        redo_action.setToolTip("重做 (Ctrl+Y)")
        self.addAction(redo_action)
        
        self.addSeparator()
        
        # 选择工具
        select_action = QAction("选择", self)
        select_action.setToolTip("选择工具 (V)")
        select_action.setCheckable(True)
        select_action.setChecked(True)
        select_action.triggered.connect(lambda: self.tool_selected.emit("select"))
        self.addAction(select_action)
        
        pan_action = QAction("平移", self)
        pan_action.setToolTip("平移工具 (H)")
        pan_action.setCheckable(True)
        pan_action.triggered.connect(lambda: self.tool_selected.emit("pan"))
        self.addAction(pan_action)
        
        zoom_action = QAction("缩放", self)
        zoom_action.setToolTip("缩放工具 (Z)")
        zoom_action.setCheckable(True)
        zoom_action.triggered.connect(lambda: self.tool_selected.emit("zoom"))
        self.addAction(zoom_action)
        
        self.addSeparator()
        
        # 图表工具
        line_chart_action = QAction("折线图", self)
        line_chart_action.setToolTip("插入折线图")
        line_chart_action.triggered.connect(lambda: self.tool_selected.emit("line_chart"))
        self.addAction(line_chart_action)
        
        scatter_action = QAction("散点图", self)
        scatter_action.setToolTip("插入散点图")
        scatter_action.triggered.connect(lambda: self.tool_selected.emit("scatter_chart"))
        self.addAction(scatter_action)
        
        bar_action = QAction("柱状图", self)
        bar_action.setToolTip("插入柱状图")
        bar_action.triggered.connect(lambda: self.tool_selected.emit("bar_chart"))
        self.addAction(bar_action)
        
        self.addSeparator()
        
        # 添加弹性空间
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.addWidget(spacer)
        
        # 缩放控件
        zoom_label = QLabel("缩放:")
        self.addWidget(zoom_label)
        
        self._zoom_combo = QComboBox()
        self._zoom_combo.addItems(["25%", "50%", "75%", "100%", "150%", "200%", "400%"])
        self._zoom_combo.setCurrentText("100%")
        self._zoom_combo.setEditable(True)
        self._zoom_combo.setMinimumWidth(80)
        self._zoom_combo.currentTextChanged.connect(self._on_zoom_changed)
        self.addWidget(self._zoom_combo)
        
    def _on_zoom_changed(self, text: str) -> None:
        """缩放值变化"""
        try:
            value = int(text.rstrip("%"))
            self.zoom_changed.emit(value)
        except ValueError:
            pass
            
    def set_zoom(self, value: int) -> None:
        """设置缩放值"""
        self._zoom_combo.setCurrentText(f"{value}%")

