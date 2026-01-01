"""
项目模型
Project Model

定义项目的数据结构和序列化
"""

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
import json


@dataclass
class ProjectInfo:
    """项目元信息"""
    name: str = "未命名项目"
    description: str = ""
    author: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    modified_at: datetime = field(default_factory=datetime.now)
    version: str = "1.0.0"
    tags: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "name": self.name,
            "description": self.description,
            "author": self.author,
            "created_at": self.created_at.isoformat(),
            "modified_at": self.modified_at.isoformat(),
            "version": self.version,
            "tags": self.tags,
        }
        
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ProjectInfo":
        """从字典创建"""
        return cls(
            name=data.get("name", "未命名项目"),
            description=data.get("description", ""),
            author=data.get("author", ""),
            created_at=datetime.fromisoformat(data.get("created_at", datetime.now().isoformat())),
            modified_at=datetime.fromisoformat(data.get("modified_at", datetime.now().isoformat())),
            version=data.get("version", "1.0.0"),
            tags=data.get("tags", []),
        )


@dataclass
class Project:
    """
    项目模型
    
    表示一个完整的 SciVis Pro 项目
    """
    
    # 项目信息
    info: ProjectInfo = field(default_factory=ProjectInfo)
    
    # 项目文件路径
    file_path: Optional[Path] = None
    
    # 数据集引用（数据集名称列表）
    datasets: List[str] = field(default_factory=list)
    
    # 图表列表（图表 ID 列表）
    charts: List[str] = field(default_factory=list)
    
    # 项目设置
    settings: Dict[str, Any] = field(default_factory=dict)
    
    # 是否已修改
    _is_modified: bool = field(default=False, repr=False)
    
    @property
    def is_modified(self) -> bool:
        """是否已修改"""
        return self._is_modified
        
    @property
    def is_new(self) -> bool:
        """是否为新项目（未保存）"""
        return self.file_path is None
        
    def mark_modified(self) -> None:
        """标记为已修改"""
        self._is_modified = True
        self.info.modified_at = datetime.now()
        
    def mark_saved(self) -> None:
        """标记为已保存"""
        self._is_modified = False
        
    def add_dataset(self, name: str) -> None:
        """添加数据集引用"""
        if name not in self.datasets:
            self.datasets.append(name)
            self.mark_modified()
            
    def remove_dataset(self, name: str) -> None:
        """移除数据集引用"""
        if name in self.datasets:
            self.datasets.remove(name)
            self.mark_modified()
            
    def add_chart(self, chart_id: str) -> None:
        """添加图表"""
        if chart_id not in self.charts:
            self.charts.append(chart_id)
            self.mark_modified()
            
    def remove_chart(self, chart_id: str) -> None:
        """移除图表"""
        if chart_id in self.charts:
            self.charts.remove(chart_id)
            self.mark_modified()
            
    def to_dict(self) -> Dict[str, Any]:
        """序列化为字典"""
        return {
            "version": "1.0",
            "info": self.info.to_dict(),
            "datasets": self.datasets,
            "charts": self.charts,
            "settings": self.settings,
        }
        
    @classmethod
    def from_dict(cls, data: Dict[str, Any], file_path: Optional[Path] = None) -> "Project":
        """从字典反序列化"""
        return cls(
            info=ProjectInfo.from_dict(data.get("info", {})),
            file_path=file_path,
            datasets=data.get("datasets", []),
            charts=data.get("charts", []),
            settings=data.get("settings", {}),
        )
        
    def save(self, path: Optional[Path] = None) -> None:
        """
        保存项目到文件
        
        Args:
            path: 保存路径，默认使用项目当前路径
        """
        if path:
            self.file_path = path
            
        if not self.file_path:
            raise ValueError("未指定保存路径")
            
        data = self.to_dict()
        
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            
        self.mark_saved()
        
    @classmethod
    def load(cls, path: Path) -> "Project":
        """
        从文件加载项目
        
        Args:
            path: 项目文件路径
            
        Returns:
            加载的项目对象
        """
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        return cls.from_dict(data, path)
        
    @classmethod
    def create_new(cls, name: str = "未命名项目") -> "Project":
        """
        创建新项目
        
        Args:
            name: 项目名称
            
        Returns:
            新项目对象
        """
        return cls(
            info=ProjectInfo(name=name),
        )

