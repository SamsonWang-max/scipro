"""
医学影像导入页
Medical Import Page

配置医学影像导入选项
"""

from typing import List, Optional
from pathlib import Path
from PyQt6.QtWidgets import (
    QWizardPage, QVBoxLayout, QHBoxLayout, QTreeWidget,
    QTreeWidgetItem, QGroupBox, QComboBox, QSpinBox,
    QLabel, QCheckBox, QPushButton
)
from PyQt6.QtCore import Qt

from src.utils.logger import get_logger

logger = get_logger(__name__)


class MedicalImportPage(QWizardPage):
    """医学影像导入页"""
    
    def __init__(self, parent=None):
        """初始化医学影像导入页"""
        super().__init__(parent)
        self.setTitle("医学影像导入配置")
        self.setSubTitle("配置 DICOM 或 NIfTI 影像的导入选项")
        
        self._file_paths: List[Path] = []
        self._dicom_series: Dict = {}
        
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # DICOM 序列树
        dicom_group = QGroupBox("DICOM 序列", self)
        dicom_layout = QVBoxLayout()
        
        self._dicom_tree = QTreeWidget(self)
        self._dicom_tree.setHeaderLabels(["Patient", "Study", "Series", "文件数"])
        self._dicom_tree.setMaximumHeight(250)
        dicom_layout.addWidget(self._dicom_tree)
        
        self._scan_btn = QPushButton("扫描 DICOM 序列", self)
        self._scan_btn.clicked.connect(self._on_scan_dicom)
        dicom_layout.addWidget(self._scan_btn)
        
        dicom_group.setLayout(dicom_layout)
        layout.addWidget(dicom_group)
        
        # 窗宽窗位预设
        window_group = QGroupBox("窗宽窗位预设", self)
        window_layout = QVBoxLayout()
        
        self._window_preset = QComboBox(self)
        self._window_preset.addItems(["自动", "脑组织", "肺", "骨", "软组织", "自定义"])
        window_layout.addWidget(QLabel("预设:"))
        window_layout.addWidget(self._window_preset)
        
        window_layout.addWidget(QLabel("窗宽:"))
        self._window_width = QSpinBox(self)
        self._window_width.setRange(0, 4096)
        self._window_width.setValue(400)
        window_layout.addWidget(self._window_width)
        
        window_layout.addWidget(QLabel("窗位:"))
        self._window_center = QSpinBox(self)
        self._window_center.setRange(-1024, 3072)
        self._window_center.setValue(40)
        window_layout.addWidget(self._window_center)
        
        window_group.setLayout(window_layout)
        layout.addWidget(window_group)
        
        # 匿名化选项
        anonymize_group = QGroupBox("匿名化选项", self)
        anonymize_layout = QVBoxLayout()
        
        self._anonymize_check = QCheckBox("启用匿名化", self)
        anonymize_layout.addWidget(self._anonymize_check)
        
        self._remove_patient_id = QCheckBox("移除 Patient ID", self)
        anonymize_layout.addWidget(self._remove_patient_id)
        
        self._remove_name = QCheckBox("移除患者姓名", self)
        anonymize_layout.addWidget(self._remove_name)
        
        anonymize_group.setLayout(anonymize_layout)
        layout.addWidget(anonymize_group)
    
    def initializePage(self) -> None:
        """初始化页面"""
        wizard = self.wizard()
        if wizard:
            file_paths = wizard.property("filePaths")
            if file_paths:
                self._file_paths = file_paths
    
    def _on_scan_dicom(self) -> None:
        """扫描 DICOM 序列"""
        if not self._file_paths:
            return
        
        try:
            import pydicom
            
            # 收集所有 DICOM 文件
            dicom_files = []
            for file_path in self._file_paths:
                if file_path.suffix.lower() == '.dcm':
                    dicom_files.append(file_path)
                else:
                    # 递归搜索
                    for dcm_file in file_path.rglob("*.dcm"):
                        dicom_files.append(dcm_file)
            
            # 按 Patient/Study/Series 组织
            self._dicom_series = self._organize_dicom(dicom_files)
            
            # 显示在树中
            self._dicom_tree.clear()
            for patient_id, studies in self._dicom_series.items():
                patient_item = QTreeWidgetItem(self._dicom_tree, [patient_id, "", "", ""])
                
                for study_uid, series in studies.items():
                    study_item = QTreeWidgetItem(patient_item, [study_uid, "", ""])
                    
                    for series_uid, files in series.items():
                        series_item = QTreeWidgetItem(study_item, [series_uid, str(len(files))])
                        
                        patient_item.addChild(study_item)
                        study_item.addChild(series_item)
                    
                    patient_item.addChild(study_item)
                
                self._dicom_tree.addTopLevelItem(patient_item)
            
        except ImportError:
            logger.warning("pydicom 未安装，无法解析 DICOM")
        except Exception as e:
            logger.error(f"扫描 DICOM 失败: {e}")
    
    def _organize_dicom(self, dicom_files: List[Path]) -> Dict:
        """组织 DICOM 文件"""
        # TODO: 实现完整的 DICOM 组织逻辑
        # 简化版返回示例结构
        return {
            "Patient1": {
                "Study1": {
                    "Series1": dicom_files
                }
            }
        }

