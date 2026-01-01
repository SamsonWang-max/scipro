"""
导入向导
Import Wizard

主导入向导框架
"""

from typing import Optional, List
from pathlib import Path
from PyQt6.QtWidgets import QWizard, QWizardPage
from PyQt6.QtCore import pyqtSignal, Qt

from .pages import (
    FileSelectPage, ImageImportPage, TableImportPage,
    ExperimentImportPage, MedicalImportPage, ConfigPage
)
from .import_manager import ImportManager

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ImportWizard(QWizard):
    """导入向导"""
    
    # 信号
    import_finished = pyqtSignal(list)  # imported items
    import_failed = pyqtSignal(str)  # error message
    
    def __init__(self, parent=None):
        """初始化导入向导"""
        super().__init__(parent)
        
        self.setWindowTitle("数据导入向导")
        self.setWizardStyle(QWizard.WizardStyle.ModernStyle)
        
        # 导入管理器
        self._import_manager = ImportManager()
        self._import_manager.progress_updated.connect(self._on_progress_updated)
        self._import_manager.finished.connect(self._on_import_finished)
        self._import_manager.error_occurred.connect(self._on_import_error)
        
        # 添加页面
        self._init_pages()
        
        # 注册字段
        self.setProperty("filePaths", [])
    
    def _init_pages(self) -> None:
        """初始化页面"""
        # 页面 0: 文件选择
        self._file_select_page = FileSelectPage(self)
        self.addPage(self._file_select_page)
        
        # 页面 1: 图像导入
        self._image_page = ImageImportPage(self)
        self.addPage(self._image_page)
        
        # 页面 2: 表格导入
        self._table_page = TableImportPage(self)
        self.addPage(self._table_page)
        
        # 页面 3: 实验数据导入
        self._experiment_page = ExperimentImportPage(self)
        self.addPage(self._experiment_page)
        
        # 页面 4: 医学影像导入
        self._medical_page = MedicalImportPage(self)
        self.addPage(self._medical_page)
        
        # 页面 5: 配置
        self._config_page = ConfigPage(self)
        self.addPage(self._config_page)
    
    def nextId(self) -> int:
        """下一个页面 ID"""
        current_id = self.currentId()
        
        # 文件选择页：根据文件类型跳转
        if current_id == 0:
            file_paths = self._file_select_page.get_file_paths()
            if not file_paths:
                return -1
            
            # 更新属性
            self.setProperty("filePaths", file_paths)
            
            # 根据文件类型判断
            first_file = file_paths[0]
            ext = first_file.suffix.lower()
            
            if ext in ['.png', '.jpg', '.jpeg', '.tiff', '.tif', '.bmp']:
                return 1  # 图像导入页
            elif ext in ['.csv', '.tsv', '.xlsx', '.xls']:
                return 2  # 表格导入页
            elif ext in ['.nii', '.gz'] or 'events.out.tfevents' in first_file.name:
                return 4  # 医学影像或实验数据
            elif ext in ['.dcm']:
                return 4  # 医学影像导入页
            else:
                return 5  # 直接跳到配置页
        
        # 其他页面：下一个是配置页
        elif current_id in [1, 2, 3, 4]:
            return 5
        
        # 配置页：完成
        else:
            return -1
    
    def validateCurrentPage(self) -> bool:
        """验证当前页面"""
        page = self.currentPage()
        if isinstance(page, QWizardPage):
            return page.validatePage()
        return True
    
    def accept(self) -> None:
        """接受向导（开始导入）"""
        # 获取所有配置
        file_paths = self._file_select_page.get_file_paths()
        if not file_paths:
            super().accept()
            return
        
        # 获取导入配置
        config = self._config_page.get_config()
        
        # 获取文件类型特定配置
        file_type_config = self._get_file_type_config()
        
        # 合并配置
        import_config = {**config, **file_type_config}
        
        # 开始异步导入
        self._import_manager.start_import(file_paths, import_config)
        
        # 显示进度对话框
        self._show_progress_dialog()
    
    def _get_file_type_config(self) -> dict:
        """获取文件类型特定配置"""
        current_id = self.currentId()
        
        if current_id == 1:  # 图像导入页
            return {
                "type": "image",
                "group_enabled": self._image_page._group_enabled.isChecked(),
                "group_mode": self._image_page._group_mode.currentText(),
                "pair_enabled": self._image_page._pair_enabled.isChecked(),
                "pair_mode": self._image_page._pair_mode.currentText(),
            }
        elif current_id == 2:  # 表格导入页
            return {
                "type": "table",
                "delimiter": self._table_page._get_delimiter(),
                "encoding": self._table_page._encoding_combo.currentText(),
                "header": self._table_page._header_check.isChecked(),
            }
        elif current_id == 3:  # 实验数据导入页
            return {
                "type": "experiment",
                "metrics": self._experiment_page.get_selected_metrics(),
                "name_pattern": self._experiment_page._name_pattern.text(),
            }
        elif current_id == 4:  # 医学影像导入页
            return {
                "type": "medical",
                "window_width": self._medical_page._window_width.value(),
                "window_center": self._medical_page._window_center.value(),
                "anonymize": self._medical_page._anonymize_check.isChecked(),
            }
        else:
            return {"type": "auto"}
    
    def _show_progress_dialog(self) -> None:
        """显示进度对话框"""
        from PyQt6.QtWidgets import QProgressDialog, QLabel
        
        self._progress_dialog = QProgressDialog("正在导入数据...", "取消", 0, 100, self)
        self._progress_dialog.setWindowModality(Qt.WindowModality.WindowModal)
        self._progress_dialog.setAutoClose(False)
        self._progress_dialog.show()
    
    def _on_progress_updated(self, progress: int, message: str) -> None:
        """进度更新"""
        if hasattr(self, '_progress_dialog'):
            self._progress_dialog.setValue(progress)
            self._progress_dialog.setLabelText(message)
    
    def _on_import_finished(self, results: List) -> None:
        """导入完成"""
        if hasattr(self, '_progress_dialog'):
            self._progress_dialog.close()
        
        self.import_finished.emit(results)
        
        # 保存导入历史
        file_paths = self._file_select_page.get_file_paths()
        self._import_manager.save_import_history(file_paths)
        
        super().accept()
    
    def _on_import_error(self, error: str) -> None:
        """导入错误"""
        if hasattr(self, '_progress_dialog'):
            self._progress_dialog.close()
        
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.critical(self, "导入失败", f"导入数据时发生错误:\n{error}")
        
        self.import_failed.emit(error)

