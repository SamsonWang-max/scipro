"""
期刊预设面板
Preset Panel

管理和应用期刊预设
"""

from typing import Dict, Any, List
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QGroupBox, QPushButton,
    QListWidget, QListWidgetItem, QHBoxLayout,
    QInputDialog, QMessageBox
)
from PyQt6.QtCore import pyqtSignal
import json
from pathlib import Path

from src.utils.logger import get_logger

logger = get_logger(__name__)


class PresetPanel(QWidget):
    """期刊预设面板"""
    
    # 信号
    preset_applied = pyqtSignal(dict)  # preset config
    
    def __init__(self, parent=None):
        """初始化预设面板"""
        super().__init__(parent)
        
        self._presets: Dict[str, Dict[str, Any]] = {}
        
        self._init_ui()
        self._load_default_presets()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 预设列表
        preset_group = QGroupBox("期刊预设", self)
        preset_layout = QVBoxLayout()
        
        self._preset_list = QListWidget(self)
        self._preset_list.setMaximumHeight(200)
        self._preset_list.itemDoubleClicked.connect(self._on_preset_double_clicked)
        preset_layout.addWidget(self._preset_list)
        
        # 应用按钮
        self._apply_btn = QPushButton("应用预设", self)
        self._apply_btn.clicked.connect(self._on_apply_preset)
        preset_layout.addWidget(self._apply_btn)
        
        preset_group.setLayout(preset_layout)
        layout.addWidget(preset_group)
        
        # 预设管理
        manage_group = QGroupBox("预设管理", self)
        manage_layout = QVBoxLayout()
        
        btn_layout = QHBoxLayout()
        
        self._save_btn = QPushButton("保存当前为预设", self)
        self._save_btn.clicked.connect(self._on_save_preset)
        btn_layout.addWidget(self._save_btn)
        
        self._delete_btn = QPushButton("删除预设", self)
        self._delete_btn.clicked.connect(self._on_delete_preset)
        btn_layout.addWidget(self._delete_btn)
        
        manage_layout.addLayout(btn_layout)
        manage_group.setLayout(manage_layout)
        layout.addWidget(manage_group)
        
        layout.addStretch()
    
    def _load_default_presets(self) -> None:
        """加载默认预设"""
        self._presets = {
            "IEEE": {
                "format": "pdf",
                "size": {"width": 3.5, "height": None, "unit": "inch", "lock_aspect": True},
                "dpi": 300,
                "font_mode": "嵌入字体",
                "color_mode": "rgb",
            },
            "Elsevier": {
                "format": "pdf",
                "size": {"width": 3.5, "height": None, "unit": "inch", "lock_aspect": True},
                "dpi": 300,
                "font_mode": "嵌入字体",
                "color_mode": "rgb",
            },
            "Springer": {
                "format": "pdf",
                "size": {"width": 3.5, "height": None, "unit": "inch", "lock_aspect": True},
                "dpi": 300,
                "font_mode": "嵌入字体",
                "color_mode": "rgb",
            },
            "Nature": {
                "format": "pdf",
                "size": {"width": 3.5, "height": None, "unit": "inch", "lock_aspect": True},
                "dpi": 300,
                "font_mode": "嵌入字体",
                "color_mode": "rgb",
            },
        }
        
        self._update_preset_list()
    
    def _update_preset_list(self) -> None:
        """更新预设列表"""
        self._preset_list.clear()
        for name in sorted(self._presets.keys()):
            self._preset_list.addItem(name)
    
    def _on_preset_double_clicked(self, item: QListWidgetItem) -> None:
        """预设双击"""
        self._on_apply_preset()
    
    def _on_apply_preset(self) -> None:
        """应用预设"""
        current_item = self._preset_list.currentItem()
        if not current_item:
            return
        
        preset_name = current_item.text()
        if preset_name in self._presets:
            self.preset_applied.emit(self._presets[preset_name].copy())
    
    def _on_save_preset(self) -> None:
        """保存预设"""
        name, ok = QInputDialog.getText(self, "保存预设", "预设名称:")
        if ok and name:
            # TODO: 从对话框获取当前配置
            config = {
                "format": "pdf",
                "size": {"width": 6.0, "height": 4.5, "unit": "inch"},
                "dpi": 300,
            }
            self._presets[name] = config
            self._update_preset_list()
            self._save_presets()
    
    def _on_delete_preset(self) -> None:
        """删除预设"""
        current_item = self._preset_list.currentItem()
        if not current_item:
            return
        
        preset_name = current_item.text()
        
        # 不允许删除默认预设
        if preset_name in ["IEEE", "Elsevier", "Springer", "Nature"]:
            QMessageBox.warning(self, "提示", "无法删除默认预设")
            return
        
        reply = QMessageBox.question(
            self, "确认删除", f"确定要删除预设 '{preset_name}' 吗？"
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            del self._presets[preset_name]
            self._update_preset_list()
            self._save_presets()
    
    def _save_presets(self) -> None:
        """保存预设到文件"""
        try:
            preset_file = Path.home() / ".scivis" / "export_presets.json"
            preset_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(preset_file, 'w', encoding='utf-8') as f:
                json.dump(self._presets, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"保存预设失败: {e}")
    
    def _load_presets(self) -> None:
        """从文件加载预设"""
        try:
            preset_file = Path.home() / ".scivis" / "export_presets.json"
            if preset_file.exists():
                with open(preset_file, 'r', encoding='utf-8') as f:
                    custom_presets = json.load(f)
                    self._presets.update(custom_presets)
                    self._update_preset_list()
        except Exception as e:
            logger.warning(f"加载预设失败: {e}")

