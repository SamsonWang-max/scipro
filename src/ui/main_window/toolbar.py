"""
工具栏
Toolbar

实现各种工具栏
"""

from typing import Optional, List
from PyQt6.QtWidgets import QToolBar, QToolButton, QWidget
from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtGui import QIcon, QKeySequence, QAction

from src.utils.logger import get_logger

logger = get_logger(__name__)


class Toolbar(QToolBar):
    """主工具栏"""
    
    # 信号
    action_triggered = pyqtSignal(str)  # action name
    
    def __init__(self, title: str = "主工具栏", parent=None):
        """初始化工具栏"""
        super().__init__(title, parent)
        self.setMovable(True)
        self.setFloatable(True)
        self.setIconSize(QSize(24, 24))
        self.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
    
    def add_action(
        self,
        name: str,
        text: str,
        icon: Optional[QIcon] = None,
        shortcut: Optional[QKeySequence] = None,
        checkable: bool = False,
    ) -> QAction:
        """
        添加动作
        
        Args:
            name: 动作名称
            text: 显示文本
            icon: 图标
            shortcut: 快捷键
            checkable: 是否可选中
            
        Returns:
            QAction
        """
        action = QAction(text, self)
        if icon:
            action.setIcon(icon)
        if shortcut:
            action.setShortcut(shortcut)
        action.setCheckable(checkable)
        action.setData(name)
        action.triggered.connect(lambda: self.action_triggered.emit(name))
        
        self.addAction(action)
        return action
    
    def add_separator(self) -> None:
        """添加分隔符"""
        self.addSeparator()


class FormatToolbar(QToolBar):
    """格式工具栏"""
    
    # 信号
    font_family_changed = pyqtSignal(str)
    font_size_changed = pyqtSignal(int)
    bold_toggled = pyqtSignal(bool)
    italic_toggled = pyqtSignal(bool)
    underline_toggled = pyqtSignal(bool)
    color_changed = pyqtSignal()  # QColor
    align_changed = pyqtSignal(int)  # alignment
    
    def __init__(self, parent=None):
        """初始化格式工具栏"""
        super().__init__("格式", parent)
        self.setMovable(True)
        self.setFloatable(True)
        self.setIconSize(QSize(20, 20))
        
        self._init_widgets()
    
    def _init_widgets(self) -> None:
        """初始化控件"""
        from PyQt6.QtWidgets import QFontComboBox, QSpinBox
        
        # 字体选择
        self._font_combo = QFontComboBox(self)
        self._font_combo.currentFontChanged.connect(self.font_family_changed.emit)
        self.addWidget(self._font_combo)
        
        self.addSeparator()
        
        # 字号
        self._font_size_spin = QSpinBox(self)
        self._font_size_spin.setRange(6, 144)
        self._font_size_spin.setValue(12)
        self._font_size_spin.valueChanged.connect(self.font_size_changed.emit)
        self.addWidget(self._font_size_spin)
        
        self.addSeparator()
        
        # 粗体
        bold_action = self.addAction("B", self.bold_toggled.emit)
        bold_action.setCheckable(True)
        bold_action.setShortcut(QKeySequence("Ctrl+B"))
        bold_action.setToolTip("粗体")
        
        # 斜体
        italic_action = self.addAction("I", self.italic_toggled.emit)
        italic_action.setCheckable(True)
        italic_action.setShortcut(QKeySequence("Ctrl+I"))
        italic_action.setToolTip("斜体")
        
        # 下划线
        underline_action = self.addAction("U", self.underline_toggled.emit)
        underline_action.setCheckable(True)
        underline_action.setShortcut(QKeySequence("Ctrl+U"))
        underline_action.setToolTip("下划线")
        
        self.addSeparator()
        
        # 颜色
        color_action = self.addAction("A", self._on_color_clicked)
        color_action.setToolTip("颜色")
        
        self.addSeparator()
        
        # 对齐
        align_left = self.addAction("左", lambda: self.align_changed.emit(int(Qt.AlignmentFlag.AlignLeft)))
        align_left.setToolTip("左对齐")
        
        align_center = self.addAction("中", lambda: self.align_changed.emit(int(Qt.AlignmentFlag.AlignCenter)))
        align_center.setToolTip("居中")
        
        align_right = self.addAction("右", lambda: self.align_changed.emit(int(Qt.AlignmentFlag.AlignRight)))
        align_right.setToolTip("右对齐")
    
    def _on_color_clicked(self) -> None:
        """颜色按钮点击"""
        from PyQt6.QtWidgets import QColorDialog
        from PyQt6.QtGui import QColor
        
        color = QColorDialog.getColor(QColor(0, 0, 0), self)
        if color.isValid():
            self.color_changed.emit()


class DrawToolbar(QToolBar):
    """绘图工具栏"""
    
    # 信号
    tool_selected = pyqtSignal(str)  # tool name
    
    def __init__(self, parent=None):
        """初始化绘图工具栏"""
        super().__init__("绘图工具", parent)
        self.setMovable(True)
        self.setFloatable(True)
        self.setIconSize(QSize(24, 24))
        self.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
        
        self._tool_group = None
        self._init_tools()
    
    def _init_tools(self) -> None:
        """初始化绘图工具"""
        from PyQt6.QtGui import QActionGroup
        
        self._tool_group = QActionGroup(self)
        self._tool_group.setExclusive(True)
        
        # 选择工具
        select_action = self.add_action("select", "选择", checkable=True)
        select_action.setChecked(True)
        self._tool_group.addAction(select_action)
        
        self.addSeparator()
        
        # 矩形
        rect_action = self.add_action("rectangle", "矩形", checkable=True)
        self._tool_group.addAction(rect_action)
        
        # 圆形
        circle_action = self.add_action("circle", "圆形", checkable=True)
        self._tool_group.addAction(circle_action)
        
        # 直线
        line_action = self.add_action("line", "直线", checkable=True)
        self._tool_group.addAction(line_action)
        
        # 箭头
        arrow_action = self.add_action("arrow", "箭头", checkable=True)
        self._tool_group.addAction(arrow_action)
        
        # 自由绘制
        freehand_action = self.add_action("freehand", "自由绘制", checkable=True)
        self._tool_group.addAction(freehand_action)
        
        self.addSeparator()
        
        # 文本
        text_action = self.add_action("text", "文本", checkable=True)
        self._tool_group.addAction(text_action)
    
    def add_action(
        self,
        name: str,
        text: str,
        icon: Optional[QIcon] = None,
        checkable: bool = False,
    ) -> QAction:
        """添加工具动作"""
        action = QAction(text, self)
        if icon:
            action.setIcon(icon)
        action.setCheckable(checkable)
        action.setData(name)
        
        if checkable:
            action.triggered.connect(lambda checked, n=name: self.tool_selected.emit(n))
        
        self.addAction(action)
        return action
    
    def add_separator(self) -> None:
        """添加分隔符"""
        self.addSeparator()
    
    def get_current_tool(self) -> Optional[str]:
        """获取当前选中的工具"""
        action = self._tool_group.checkedAction()
        if action:
            return action.data()
        return None

