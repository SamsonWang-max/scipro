"""
实验数据导入页
Experiment Import Page

配置实验数据导入选项
"""

from typing import List, Optional
from pathlib import Path
from PyQt6.QtWidgets import (
    QWizardPage, QVBoxLayout, QHBoxLayout, QListWidget,
    QGroupBox, QCheckBox, QLineEdit, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem
)
from PyQt6.QtCore import Qt

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ExperimentImportPage(QWizardPage):
    """实验数据导入页"""
    
    def __init__(self, parent=None):
        """初始化实验数据导入页"""
        super().__init__(parent)
        self.setTitle("实验数据导入配置")
        self.setSubTitle("配置 TensorBoard 日志或其他实验数据的导入选项")
        
        self._file_paths: List[Path] = []
        self._metrics: List[str] = []
        
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # TensorBoard 日志预览
        tb_group = QGroupBox("TensorBoard 日志", self)
        tb_layout = QVBoxLayout()
        
        self._log_path_label = QLabel("日志路径:", self)
        tb_layout.addWidget(self._log_path_label)
        
        self._parse_btn = QPushButton("解析日志", self)
        self._parse_btn.clicked.connect(self._on_parse_logs)
        tb_layout.addWidget(self._parse_btn)
        
        # 指标列表
        self._metrics_table = QTableWidget(self)
        self._metrics_table.setColumnCount(2)
        self._metrics_table.setHorizontalHeaderLabels(["指标名", "选择"])
        self._metrics_table.setMaximumHeight(200)
        tb_layout.addWidget(self._metrics_table)
        
        tb_group.setLayout(tb_layout)
        layout.addWidget(tb_group)
        
        # 实验命名
        name_group = QGroupBox("实验命名", self)
        name_layout = QVBoxLayout()
        
        self._name_pattern = QLineEdit(self)
        self._name_pattern.setPlaceholderText("命名模式，例如: exp_{index}")
        name_layout.addWidget(QLabel("命名模式:"))
        name_layout.addWidget(self._name_pattern)
        
        name_group.setLayout(name_layout)
        layout.addWidget(name_group)
        
        # 合并选项
        merge_group = QGroupBox("多实验合并", self)
        merge_layout = QVBoxLayout()
        
        self._merge_check = QCheckBox("合并多个实验", self)
        self._merge_mode = QComboBox(self)
        self._merge_mode.addItems(["平均值", "中位数", "标准差", "所有值"])
        self._merge_mode.setEnabled(False)
        
        self._merge_check.toggled.connect(self._merge_mode.setEnabled)
        
        merge_layout.addWidget(self._merge_check)
        merge_layout.addWidget(QLabel("合并方式:"))
        merge_layout.addWidget(self._merge_mode)
        
        merge_group.setLayout(merge_layout)
        layout.addWidget(merge_group)
    
    def initializePage(self) -> None:
        """初始化页面"""
        wizard = self.wizard()
        if wizard:
            file_paths = wizard.property("filePaths")
            if file_paths:
                self._file_paths = file_paths
                if file_paths:
                    self._log_path_label.setText(f"日志路径: {file_paths[0].parent}")
    
    def _on_parse_logs(self) -> None:
        """解析日志"""
        if not self._file_paths:
            return
        
        try:
            # 查找 TensorBoard 事件文件
            event_files = []
            for file_path in self._file_paths:
                if file_path.name.startswith("events.out.tfevents"):
                    event_files.append(file_path)
                else:
                    # 递归搜索
                    for event_file in file_path.rglob("events.out.tfevents.*"):
                        event_files.append(event_file)
            
            if not event_files:
                logger.warning("未找到 TensorBoard 事件文件")
                return
            
            # 解析指标
            self._metrics = self._parse_metrics(event_files)
            
            # 显示指标
            self._metrics_table.setRowCount(len(self._metrics))
            for i, metric in enumerate(self._metrics):
                # 指标名
                name_item = QTableWidgetItem(metric)
                name_item.setFlags(name_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self._metrics_table.setItem(i, 0, name_item)
                
                # 复选框
                check_item = QTableWidgetItem()
                check_item.setCheckState(Qt.CheckState.Checked)
                self._metrics_table.setItem(i, 1, check_item)
                
        except Exception as e:
            logger.error(f"解析日志失败: {e}")
    
    def _parse_metrics(self, event_files: List[Path]) -> List[str]:
        """解析指标（简化版）"""
        # TODO: 使用 tensorboard 库解析
        # 这里返回示例指标
        return ["loss", "accuracy", "learning_rate", "epoch"]
    
    def get_selected_metrics(self) -> List[str]:
        """获取选中的指标"""
        selected = []
        for i in range(self._metrics_table.rowCount()):
            check_item = self._metrics_table.item(i, 1)
            if check_item and check_item.checkState() == Qt.CheckState.Checked:
                name_item = self._metrics_table.item(i, 0)
                if name_item:
                    selected.append(name_item.text())
        return selected

