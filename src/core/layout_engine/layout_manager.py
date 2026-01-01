"""
布局管理器
Layout Manager

管理布局的创建、修改、序列化等。
"""

from typing import Any, Dict, List, Optional, Set, Union
from pathlib import Path
import json
try:
    import yaml
except ImportError:
    yaml = None

from .base import LayoutElement, LayoutContainer, Canvas
from .constraints import ConstraintSolver, Constraint


class LayoutManager:
    """
    布局管理器
    
    提供布局的创建、修改、序列化等功能。
    """
    
    def __init__(self):
        """初始化布局管理器"""
        self._canvas: Optional[Canvas] = None
        self._constraint_solver = ConstraintSolver()
        self._selected_elements: Set[str] = []
        self._history: List[Dict[str, Any]] = []
        self._history_index: int = -1
        self._max_history: int = 50
    
    @property
    def canvas(self) -> Optional[Canvas]:
        """获取画布"""
        return self._canvas
    
    def create_canvas(
        self,
        width: float,
        height: float,
        unit: str = "in",
        dpi: float = 300.0,
        margin: Optional[Dict[str, float]] = None,
    ) -> Canvas:
        """
        创建画布
        
        Args:
            width: 宽度
            height: 高度
            unit: 单位
            dpi: 分辨率
            margin: 边距 {"left": 0, "top": 0, "right": 0, "bottom": 0}
            
        Returns:
            画布对象
        """
        from .base import Unit, Rect
        
        unit_enum = Unit(unit)
        
        if margin is None:
            margin_rect = Rect(0, 0, 0, 0, unit_enum)
        else:
            margin_rect = Rect(
                margin.get("left", 0),
                margin.get("top", 0),
                margin.get("right", 0),
                margin.get("bottom", 0),
                unit_enum
            )
        
        self._canvas = Canvas(
            width=width,
            height=height,
            unit=unit_enum,
            dpi=dpi,
            margin=margin_rect,
        )
        
        self._save_state()
        return self._canvas
    
    def add_element(
        self,
        element: LayoutElement,
        parent: Optional[LayoutContainer] = None,
    ) -> None:
        """
        添加元素
        
        Args:
            element: 元素
            parent: 父容器（None 表示添加到画布）
        """
        if parent is None:
            if self._canvas:
                self._canvas.add_child(element)
            else:
                raise ValueError("画布未创建")
        else:
            parent.add_child(element)
        
        self._save_state()
    
    def remove_element(self, element_id: str) -> bool:
        """
        移除元素
        
        Args:
            element_id: 元素 ID
            
        Returns:
            是否成功
        """
        element = self.get_element(element_id)
        if element and element.parent:
            success = element.parent.remove_child(element)
            if success:
                self._save_state()
            return success
        return False
    
    def get_element(self, element_id: str) -> Optional[LayoutElement]:
        """
        获取元素
        
        Args:
            element_id: 元素 ID
            
        Returns:
            元素对象
        """
        if self._canvas:
            return self._canvas.get_child_by_id(element_id)
        return None
    
    def select_element(self, element_id: str) -> None:
        """选择元素"""
        if element_id not in self._selected_elements:
            self._selected_elements.add(element_id)
    
    def deselect_element(self, element_id: str) -> None:
        """取消选择元素"""
        self._selected_elements.discard(element_id)
    
    def clear_selection(self) -> None:
        """清空选择"""
        self._selected_elements.clear()
    
    def get_selected_elements(self) -> List[LayoutElement]:
        """获取选中的元素"""
        elements = []
        for elem_id in self._selected_elements:
            elem = self.get_element(elem_id)
            if elem:
                elements.append(elem)
        return elements
    
    def group_elements(self, element_ids: List[str], group_name: str = "Group") -> Optional[LayoutContainer]:
        """
        分组元素
        
        Args:
            element_ids: 元素 ID 列表
            group_name: 组名
            
        Returns:
            组容器
        """
        from .containers import AbsoluteLayout
        
        elements = [self.get_element(eid) for eid in element_ids if self.get_element(eid)]
        if not elements:
            return None
        
        # 创建组容器
        group = AbsoluteLayout(name=group_name)
        
        # 计算组的边界
        if elements[0].bounds:
            min_x = min(e.bounds.x for e in elements if e.bounds)
            min_y = min(e.bounds.y for e in elements if e.bounds)
            max_x = max(e.bounds.right for e in elements if e.bounds)
            max_y = max(e.bounds.bottom for e in elements if e.bounds)
            
            group.bounds = elements[0].bounds.__class__(
                min_x, min_y, max_x - min_x, max_y - min_y, elements[0].bounds.unit
            )
        
        # 移动元素到组中
        for element in elements:
            if element.parent:
                element.parent.remove_child(element)
            group.add_child(element)
        
        # 添加到画布
        if self._canvas:
            self._canvas.add_child(group)
        
        self._save_state()
        return group
    
    def add_constraint(self, constraint: Constraint) -> None:
        """添加约束"""
        self._constraint_solver.add_constraint(constraint)
        self._save_state()
    
    def remove_constraint(self, constraint: Constraint) -> bool:
        """移除约束"""
        success = self._constraint_solver.remove_constraint(constraint)
        if success:
            self._save_state()
        return success
    
    def apply_constraints(self) -> None:
        """应用所有约束"""
        if not self._canvas:
            return
        
        # 递归应用约束到所有元素
        self._apply_constraints_recursive(self._canvas)
    
    def _apply_constraints_recursive(self, container: LayoutContainer) -> None:
        """递归应用约束"""
        for child in container.children:
            if child.bounds:
                available_rect = container.get_content_rect() if hasattr(container, 'get_content_rect') else container.bounds
                if available_rect:
                    child.bounds = self._constraint_solver.solve(child, available_rect)
            
            if isinstance(child, LayoutContainer):
                self._apply_constraints_recursive(child)
    
    def undo(self) -> bool:
        """撤销"""
        if self._history_index > 0:
            self._history_index -= 1
            self._restore_state(self._history[self._history_index])
            return True
        return False
    
    def redo(self) -> bool:
        """重做"""
        if self._history_index < len(self._history) - 1:
            self._history_index += 1
            self._restore_state(self._history[self._history_index])
            return True
        return False
    
    def _save_state(self) -> None:
        """保存状态到历史"""
        if self._canvas:
            state = self._canvas.to_dict()
            
            # 移除当前位置之后的历史
            if self._history_index < len(self._history) - 1:
                self._history = self._history[:self._history_index + 1]
            
            # 添加新状态
            self._history.append(state)
            self._history_index = len(self._history) - 1
            
            # 限制历史长度
            if len(self._history) > self._max_history:
                self._history.pop(0)
                self._history_index -= 1
    
    def _restore_state(self, state: Dict[str, Any]) -> None:
        """恢复状态"""
        from .containers import Canvas
        self._canvas = Canvas.from_dict(state)
    
    def export_json(self, path: Union[str, Path]) -> None:
        """导出为 JSON"""
        if not self._canvas:
            raise ValueError("画布未创建")
        
        data = {
            "canvas": self._canvas.to_dict(),
            "constraints": [
                c.to_dict() for c in self._constraint_solver._constraints
            ],
        }
        
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def export_yaml(self, path: Union[str, Path]) -> None:
        """导出为 YAML"""
        if yaml is None:
            raise ImportError("需要安装 PyYAML: pip install pyyaml")
        
        if not self._canvas:
            raise ValueError("画布未创建")
        
        data = {
            "canvas": self._canvas.to_dict(),
            "constraints": [
                c.to_dict() for c in self._constraint_solver._constraints
            ],
        }
        
        with open(path, "w", encoding="utf-8") as f:
            yaml.dump(data, f, allow_unicode=True, default_flow_style=False)
    
    def import_json(self, path: Union[str, Path]) -> None:
        """从 JSON 导入"""
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        from .containers import Canvas
        self._canvas = Canvas.from_dict(data["canvas"])
        
        # 恢复约束（需要元素已创建）
        # 这里简化处理
    
    def import_yaml(self, path: Union[str, Path]) -> None:
        """从 YAML 导入"""
        if yaml is None:
            raise ImportError("需要安装 PyYAML: pip install pyyaml")
        
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        
        from .containers import Canvas
        self._canvas = Canvas.from_dict(data["canvas"])
    
    def clear(self) -> None:
        """清空布局"""
        self._canvas = None
        self._constraint_solver.clear()
        self._selected_elements.clear()
        self._history.clear()
        self._history_index = -1

