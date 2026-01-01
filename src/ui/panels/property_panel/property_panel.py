"""
属性编辑面板
Property Panel

主属性编辑面板框架
"""

from typing import Optional, List, Dict, Any, Type
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QScrollArea, QGroupBox,
    QLabel, QFormLayout
)
from PyQt6.QtCore import Qt, pyqtSignal

from .property_binding import PropertyGroup
from .editors import BaseEditor

from src.utils.logger import get_logger

logger = get_logger(__name__)


class PropertyPanel(QWidget):
    """属性编辑面板"""
    
    # 信号
    property_changed = pyqtSignal(str, object)  # property_name, value
    
    def __init__(self, parent=None):
        """初始化属性面板"""
        super().__init__(parent)
        
        self._current_objects: List[Any] = []
        self._property_groups: Dict[str, PropertyGroup] = {}
        self._group_widgets: Dict[str, QGroupBox] = {}
        self._editors: Dict[str, BaseEditor] = {}
        
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        
        # 标题
        title = QLabel("属性", self)
        title.setStyleSheet("font-weight: bold; font-size: 12pt; padding: 5px;")
        layout.addWidget(title)
        
        # 滚动区域
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        self._content_widget = QWidget()
        self._content_layout = QVBoxLayout(self._content_widget)
        self._content_layout.setContentsMargins(0, 0, 0, 0)
        self._content_layout.setSpacing(5)
        self._content_layout.addStretch()
        
        scroll.setWidget(self._content_widget)
        layout.addWidget(scroll)
    
    def set_objects(self, objects: List[Any]) -> None:
        """
        设置要编辑的对象
        
        Args:
            objects: 对象列表（空列表表示无选中）
        """
        self._current_objects = objects
        
        # 清除现有属性组
        self._clear_properties()
        
        if not objects:
            # 无选中时显示画布属性
            self._show_canvas_properties()
        elif len(objects) == 1:
            # 单选：显示对象属性
            self._show_object_properties(objects[0])
        else:
            # 多选：显示共同属性
            self._show_common_properties(objects)
    
    def add_property_group(
        self,
        name: str,
        properties: Dict[str, Dict[str, Any]],
        obj: Optional[Any] = None
    ) -> PropertyGroup:
        """
        添加属性组
        
        Args:
            name: 组名
            properties: 属性定义 {property_name: {type, label, ...}}
            obj: 对象（None 使用当前对象）
            
        Returns:
            属性组
        """
        # 创建分组框
        group_box = QGroupBox(name, self)
        form_layout = QFormLayout()
        form_layout.setSpacing(5)
        form_layout.setContentsMargins(5, 10, 5, 5)
        
        # 创建属性组
        target_obj = obj or (self._current_objects[0] if self._current_objects else None)
        prop_group = PropertyGroup(name, target_obj)
        
        # 为每个属性创建编辑器
        for prop_name, prop_config in properties.items():
            editor = self._create_editor(prop_name, prop_config)
            if editor:
                form_layout.addRow(prop_config.get("label", prop_name) + ":", editor)
                self._editors[prop_name] = editor
                
                if target_obj:
                    prop_group.add_binding(prop_name, editor)
        
        group_box.setLayout(form_layout)
        self._content_layout.insertWidget(self._content_layout.count() - 1, group_box)
        
        self._property_groups[name] = prop_group
        self._group_widgets[name] = group_box
        
        # 连接信号
        prop_group.property_changed.connect(self._on_property_changed)
        
        return prop_group
    
    def _create_editor(self, prop_name: str, config: Dict[str, Any]) -> Optional[BaseEditor]:
        """创建属性编辑器"""
        from .editors import (
            NumberEditor, TextEditor, ColorEditor, FontEditor,
            ComboEditor, SliderEditor, CheckEditor, PointEditor,
            SizeEditor, RangeEditor, FileEditor, ListEditor
        )
        
        editor_type = config.get("type", "text")
        label = config.get("label", prop_name)
        
        try:
            if editor_type == "number":
                return NumberEditor(
                    label=label,
                    min_value=config.get("min", -999999.0),
                    max_value=config.get("max", 999999.0),
                    step=config.get("step", 1.0),
                    decimals=config.get("decimals", 2),
                    is_int=config.get("int", False),
                    units=config.get("units"),
                    allow_expression=config.get("expression", True),
                )
            elif editor_type == "text":
                return TextEditor(
                    label=label,
                    multiline=config.get("multiline", False),
                    placeholder=config.get("placeholder", ""),
                )
            elif editor_type == "color":
                return ColorEditor(
                    label=label,
                    allow_alpha=config.get("alpha", False),
                    format=config.get("format", "hex"),
                )
            elif editor_type == "font":
                return FontEditor(label=label)
            elif editor_type == "combo":
                return ComboEditor(
                    label=label,
                    items=config.get("items", []),
                    editable=config.get("editable", False),
                )
            elif editor_type == "slider":
                return SliderEditor(
                    label=label,
                    min_value=config.get("min", 0),
                    max_value=config.get("max", 100),
                )
            elif editor_type == "check":
                return CheckEditor(label=label, text=config.get("text", ""))
            elif editor_type == "point":
                return PointEditor(
                    label=label,
                    min_value=config.get("min", -999999.0),
                    max_value=config.get("max", 999999.0),
                    decimals=config.get("decimals", 2),
                )
            elif editor_type == "size":
                return SizeEditor(
                    label=label,
                    min_value=config.get("min", 0.0),
                    max_value=config.get("max", 999999.0),
                    decimals=config.get("decimals", 2),
                )
            elif editor_type == "range":
                return RangeEditor(
                    label=label,
                    min_value=config.get("min", -999999.0),
                    max_value=config.get("max", 999999.0),
                    decimals=config.get("decimals", 2),
                )
            elif editor_type == "file":
                return FileEditor(
                    label=label,
                    filter=config.get("filter", "所有文件 (*.*)"),
                )
            elif editor_type == "list":
                return ListEditor(
                    label=label,
                    items=config.get("items", []),
                    editable=config.get("editable", True),
                )
            else:
                logger.warning(f"未知的编辑器类型: {editor_type}")
                return TextEditor(label=label)
        except Exception as e:
            logger.error(f"创建编辑器失败: {prop_name}, {e}")
            return None
    
    def _clear_properties(self) -> None:
        """清除所有属性"""
        # 移除所有分组框
        for group_box in self._group_widgets.values():
            group_box.setParent(None)
            group_box.deleteLater()
        
        self._property_groups.clear()
        self._group_widgets.clear()
        self._editors.clear()
    
    def _show_canvas_properties(self) -> None:
        """显示画布属性"""
        # TODO: 实现画布属性
        pass
    
    def _show_object_properties(self, obj: Any) -> None:
        """显示对象属性"""
        # 根据对象类型加载对应的属性组
        obj_type = type(obj).__name__
        
        try:
            if obj_type == "ImageItem":
                from .image_properties import create_image_properties
                create_image_properties(self, obj)
            elif obj_type == "ChartItem":
                from .chart_properties import create_chart_properties
                create_chart_properties(self, obj)
            elif obj_type == "TextItem":
                from .text_properties import create_text_properties
                create_text_properties(self, obj)
            elif obj_type in ("ShapeItem", "ArrowItem", "LabelItem"):
                from .layout_properties import create_layout_properties
                create_layout_properties(self, obj)
            else:
                # 默认显示布局属性
                from .layout_properties import create_layout_properties
                create_layout_properties(self, obj)
        except Exception as e:
            logger.error(f"加载属性组失败: {obj_type}, {e}")
            # 至少显示布局属性
            from .layout_properties import create_layout_properties
            create_layout_properties(self, obj)
    
    def _show_common_properties(self, objects: List[Any]) -> None:
        """显示共同属性"""
        # 只显示所有对象都有的属性
        from .layout_properties import create_common_layout_properties
        create_common_layout_properties(self, objects)
    
    def _on_property_changed(self, prop_name: str, value: Any) -> None:
        """属性改变"""
        # 通知所有选中的对象
        for obj in self._current_objects:
            try:
                if hasattr(obj, prop_name):
                    setattr(obj, prop_name, value)
                    obj.update()
            except Exception as e:
                logger.error(f"设置属性失败: {prop_name}, {e}")
        
        self.property_changed.emit(prop_name, value)
    
    def update_properties(self) -> None:
        """更新所有属性显示"""
        for prop_group in self._property_groups.values():
            prop_group.update_all()

