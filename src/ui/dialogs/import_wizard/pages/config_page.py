"""
导入配置页
Config Page

配置导入选项和后续操作
"""

from typing import Optional
from PyQt6.QtWidgets import (
    QWizardPage, QVBoxLayout, QGroupBox, QCheckBox,
    QComboBox, QSpinBox, QLabel, QLineEdit
)

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ConfigPage(QWizardPage):
    """导入配置页"""
    
    def __init__(self, parent=None):
        """初始化导入配置页"""
        super().__init__(parent)
        self.setTitle("导入配置")
        self.setSubTitle("配置内存管理、缓存策略和后续操作")
        
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 内存管理
        memory_group = QGroupBox("内存管理", self)
        memory_layout = QVBoxLayout()
        
        self._lazy_load = QCheckBox("延迟加载（按需加载数据）", self)
        memory_layout.addWidget(self._lazy_load)
        
        self._cache_size = QSpinBox(self)
        self._cache_size.setRange(100, 10000)
        self._cache_size.setValue(1000)
        self._cache_size.setSuffix(" MB")
        memory_layout.addWidget(QLabel("缓存大小:"))
        memory_layout.addWidget(self._cache_size)
        
        self._memory_strategy = QComboBox(self)
        self._memory_strategy.addItems(["LRU", "FIFO", "LFU"])
        memory_layout.addWidget(QLabel("缓存策略:"))
        memory_layout.addWidget(self._memory_strategy)
        
        memory_group.setLayout(memory_layout)
        layout.addWidget(memory_group)
        
        # 预处理流水线
        pipeline_group = QGroupBox("预处理流水线", self)
        pipeline_layout = QVBoxLayout()
        
        self._normalize = QCheckBox("归一化到 [0, 1]")
        pipeline_layout.addWidget(self._normalize)
        
        self._resize = QCheckBox("调整大小")
        pipeline_layout.addWidget(self._resize)
        
        self._resize_width = QSpinBox(self)
        self._resize_width.setRange(1, 10000)
        self._resize_width.setValue(512)
        self._resize_width.setEnabled(False)
        self._resize.toggled.connect(self._resize_width.setEnabled)
        pipeline_layout.addWidget(QLabel("目标宽度:"))
        pipeline_layout.addWidget(self._resize_width)
        
        self._resize_height = QSpinBox(self)
        self._resize_height.setRange(1, 10000)
        self._resize_height.setValue(512)
        self._resize_height.setEnabled(False)
        self._resize.toggled.connect(self._resize_height.setEnabled)
        pipeline_layout.addWidget(QLabel("目标高度:"))
        pipeline_layout.addWidget(self._resize_height)
        
        pipeline_group.setLayout(pipeline_layout)
        layout.addWidget(pipeline_group)
        
        # 导入后操作
        after_group = QGroupBox("导入后操作", self)
        after_layout = QVBoxLayout()
        
        self._auto_visualize = QCheckBox("自动可视化")
        after_layout.addWidget(self._auto_visualize)
        
        self._auto_analyze = QCheckBox("自动分析")
        after_layout.addWidget(self._auto_analyze)
        
        self._save_preset = QCheckBox("保存为预设")
        after_layout.addWidget(self._save_preset)
        
        self._preset_name = QLineEdit(self)
        self._preset_name.setPlaceholderText("预设名称")
        self._preset_name.setEnabled(False)
        self._save_preset.toggled.connect(self._preset_name.setEnabled)
        after_layout.addWidget(QLabel("预设名称:"))
        after_layout.addWidget(self._preset_name)
        
        after_group.setLayout(after_layout)
        layout.addWidget(after_group)
        
        layout.addStretch()
    
    def get_config(self) -> dict:
        """获取配置"""
        return {
            "lazy_load": self._lazy_load.isChecked(),
            "cache_size_mb": self._cache_size.value(),
            "cache_strategy": self._memory_strategy.currentText(),
            "preprocess": {
                "normalize": self._normalize.isChecked(),
                "resize": self._resize.isChecked(),
                "resize_size": (self._resize_width.value(), self._resize_height.value()) if self._resize.isChecked() else None,
            },
            "after_import": {
                "auto_visualize": self._auto_visualize.isChecked(),
                "auto_analyze": self._auto_analyze.isChecked(),
                "save_preset": self._save_preset.isChecked(),
                "preset_name": self._preset_name.text() if self._save_preset.isChecked() else None,
            },
        }

