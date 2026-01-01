"""
项目模型
Project Model

定义项目和页面的数据模型
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path
import uuid


@dataclass
class ElementRef:
    """元素引用"""
    element_id: str
    element_type: str  # image, chart, text, shape, etc.
    properties: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Layer:
    """图层"""
    layer_id: str
    name: str
    visible: bool = True
    locked: bool = False
    opacity: float = 1.0
    element_ids: List[str] = field(default_factory=list)


@dataclass
class GuideLine:
    """参考线"""
    guide_id: str
    orientation: str  # horizontal, vertical
    position: float
    color: str = "#FF0000"
    style: str = "dashed"  # solid, dashed, dotted


@dataclass
class Page:
    """页面/画布"""
    page_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = "Page 1"
    
    # 页面尺寸
    width: float = 800.0  # 像素
    height: float = 600.0  # 像素
    dpi: int = 72
    
    # 元素
    elements: List[ElementRef] = field(default_factory=list)
    
    # 图层
    layers: List[Layer] = field(default_factory=list)
    
    # 参考线
    guide_lines: List[GuideLine] = field(default_factory=list)
    
    # 背景
    background_color: str = "#FFFFFF"
    grid_enabled: bool = True
    grid_size: int = 20
    snap_to_grid: bool = False
    
    # 元数据
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    modified_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def add_element(self, element: ElementRef) -> None:
        """添加元素"""
        self.elements.append(element)
        self.modified_at = datetime.now().isoformat()
    
    def remove_element(self, element_id: str) -> bool:
        """删除元素"""
        for i, element in enumerate(self.elements):
            if element.element_id == element_id:
                self.elements.pop(i)
                self.modified_at = datetime.now().isoformat()
                return True
        return False
    
    def get_element(self, element_id: str) -> Optional[ElementRef]:
        """获取元素"""
        for element in self.elements:
            if element.element_id == element_id:
                return element
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "page_id": self.page_id,
            "name": self.name,
            "width": self.width,
            "height": self.height,
            "dpi": self.dpi,
            "elements": [
                {
                    "element_id": e.element_id,
                    "element_type": e.element_type,
                    "properties": e.properties,
                }
                for e in self.elements
            ],
            "layers": [
                {
                    "layer_id": l.layer_id,
                    "name": l.name,
                    "visible": l.visible,
                    "locked": l.locked,
                    "opacity": l.opacity,
                    "element_ids": l.element_ids,
                }
                for l in self.layers
            ],
            "guide_lines": [
                {
                    "guide_id": g.guide_id,
                    "orientation": g.orientation,
                    "position": g.position,
                    "color": g.color,
                    "style": g.style,
                }
                for g in self.guide_lines
            ],
            "background_color": self.background_color,
            "grid_enabled": self.grid_enabled,
            "grid_size": self.grid_size,
            "snap_to_grid": self.snap_to_grid,
            "created_at": self.created_at,
            "modified_at": self.modified_at,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Page':
        """从字典创建"""
        page = cls(
            page_id=data.get("page_id", str(uuid.uuid4())),
            name=data.get("name", "Page 1"),
            width=data.get("width", 800.0),
            height=data.get("height", 600.0),
            dpi=data.get("dpi", 72),
            background_color=data.get("background_color", "#FFFFFF"),
            grid_enabled=data.get("grid_enabled", True),
            grid_size=data.get("grid_size", 20),
            snap_to_grid=data.get("snap_to_grid", False),
            created_at=data.get("created_at", datetime.now().isoformat()),
            modified_at=data.get("modified_at", datetime.now().isoformat()),
        )
        
        # 加载元素
        for elem_data in data.get("elements", []):
            element = ElementRef(
                element_id=elem_data["element_id"],
                element_type=elem_data["element_type"],
                properties=elem_data.get("properties", {}),
            )
            page.elements.append(element)
        
        # 加载图层
        for layer_data in data.get("layers", []):
            layer = Layer(
                layer_id=layer_data["layer_id"],
                name=layer_data["name"],
                visible=layer_data.get("visible", True),
                locked=layer_data.get("locked", False),
                opacity=layer_data.get("opacity", 1.0),
                element_ids=layer_data.get("element_ids", []),
            )
            page.layers.append(layer)
        
        # 加载参考线
        for guide_data in data.get("guide_lines", []):
            guide = GuideLine(
                guide_id=guide_data["guide_id"],
                orientation=guide_data["orientation"],
                position=guide_data["position"],
                color=guide_data.get("color", "#FF0000"),
                style=guide_data.get("style", "dashed"),
            )
            page.guide_lines.append(guide)
        
        return page


@dataclass
class DataReference:
    """数据引用"""
    data_id: str
    name: str
    file_path: Optional[str] = None  # 相对路径或绝对路径
    data_type: str = "unknown"  # image, table, volume, etc.
    embedded: bool = False  # 是否嵌入到项目中
    checksum: Optional[str] = None  # 文件校验和


@dataclass
class Project:
    """项目"""
    project_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = "Untitled"
    version: str = "1.0.0"
    
    # 元数据
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    modified_at: str = field(default_factory=lambda: datetime.now().isoformat())
    author: str = ""
    description: str = ""
    
    # 页面
    pages: List[Page] = field(default_factory=list)
    current_page_id: Optional[str] = None
    
    # 数据引用
    data_references: List[DataReference] = field(default_factory=list)
    
    # 样式配置
    style_config: Dict[str, Any] = field(default_factory=dict)
    
    # 项目设置
    project_settings: Dict[str, Any] = field(default_factory=dict)
    
    # 文件路径（不序列化）
    file_path: Optional[Path] = field(default=None, repr=False)
    
    def add_page(self, page: Page) -> None:
        """添加页面"""
        self.pages.append(page)
        if not self.current_page_id:
            self.current_page_id = page.page_id
        self.modified_at = datetime.now().isoformat()
    
    def remove_page(self, page_id: str) -> bool:
        """删除页面"""
        for i, page in enumerate(self.pages):
            if page.page_id == page_id:
                self.pages.pop(i)
                if self.current_page_id == page_id:
                    self.current_page_id = self.pages[0].page_id if self.pages else None
                self.modified_at = datetime.now().isoformat()
                return True
        return False
    
    def get_current_page(self) -> Optional[Page]:
        """获取当前页面"""
        if not self.current_page_id:
            return self.pages[0] if self.pages else None
        
        for page in self.pages:
            if page.page_id == self.current_page_id:
                return page
        return None
    
    def set_current_page(self, page_id: str) -> bool:
        """设置当前页面"""
        for page in self.pages:
            if page.page_id == page_id:
                self.current_page_id = page_id
                return True
        return False
    
    def add_data_reference(self, data_ref: DataReference) -> None:
        """添加数据引用"""
        # 检查是否已存在
        for existing in self.data_references:
            if existing.data_id == data_ref.data_id:
                return
        self.data_references.append(data_ref)
        self.modified_at = datetime.now().isoformat()
    
    def remove_data_reference(self, data_id: str) -> bool:
        """删除数据引用"""
        for i, ref in enumerate(self.data_references):
            if ref.data_id == data_id:
                self.data_references.pop(i)
                self.modified_at = datetime.now().isoformat()
                return True
        return False
    
    def is_modified(self) -> bool:
        """检查是否已修改"""
        # 简单检查：如果文件路径存在，比较修改时间
        # 实际实现中可以通过标记来判断
        return True  # TODO: 实现更精确的修改检测
    
    def mark_saved(self) -> None:
        """标记为已保存"""
        # TODO: 重置修改标记
        pass
    
    def to_dict(self, include_data: bool = False) -> Dict[str, Any]:
        """
        转换为字典
        
        Args:
            include_data: 是否包含嵌入的数据
        """
        return {
            "project_id": self.project_id,
            "name": self.name,
            "version": self.version,
            "created_at": self.created_at,
            "modified_at": self.modified_at,
            "author": self.author,
            "description": self.description,
            "pages": [page.to_dict() for page in self.pages],
            "current_page_id": self.current_page_id,
            "data_references": [
                {
                    "data_id": ref.data_id,
                    "name": ref.name,
                    "file_path": ref.file_path,
                    "data_type": ref.data_type,
                    "embedded": ref.embedded,
                    "checksum": ref.checksum,
                }
                for ref in self.data_references
            ],
            "style_config": self.style_config,
            "project_settings": self.project_settings,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Project':
        """从字典创建"""
        project = cls(
            project_id=data.get("project_id", str(uuid.uuid4())),
            name=data.get("name", "Untitled"),
            version=data.get("version", "1.0.0"),
            created_at=data.get("created_at", datetime.now().isoformat()),
            modified_at=data.get("modified_at", datetime.now().isoformat()),
            author=data.get("author", ""),
            description=data.get("description", ""),
            current_page_id=data.get("current_page_id"),
            style_config=data.get("style_config", {}),
            project_settings=data.get("project_settings", {}),
        )
        
        # 加载页面
        for page_data in data.get("pages", []):
            page = Page.from_dict(page_data)
            project.pages.append(page)
        
        # 加载数据引用
        for ref_data in data.get("data_references", []):
            ref = DataReference(
                data_id=ref_data["data_id"],
                name=ref_data["name"],
                file_path=ref_data.get("file_path"),
                data_type=ref_data.get("data_type", "unknown"),
                embedded=ref_data.get("embedded", False),
                checksum=ref_data.get("checksum"),
            )
            project.data_references.append(ref)
        
        return project

