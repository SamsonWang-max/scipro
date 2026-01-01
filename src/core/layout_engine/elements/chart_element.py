"""图表元素"""
from ..base import LayoutElement, Size

class ChartElement(LayoutElement):
    """图表元素"""
    def __init__(self, chart_data, chart_type="line", element_id=None, name="ChartElement"):
        super().__init__(element_id, name)
        self._chart_data = chart_data
        self._chart_type = chart_type
    
    def get_preferred_size(self, available_size: Size) -> Size:
        return available_size
    
    def render(self) -> Any:
        return {"data": self._chart_data, "type": self._chart_type}

