"""
文件选择页
File Select Page

选择要导入的文件
"""

from typing import List, Optional
from pathlib import Path
from PyQt6.QtWidgets import (
    QWizardPage, QVBoxLayout, QHBoxLayout, QPushButton,
    QFileDialog, QListWidget, QListWidgetItem, QCheckBox,
    QLabel, QLineEdit, QGroupBox, QRadioButton, QButtonGroup,
    QMessageBox, QComboBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QDragEnterEvent, QDropEvent

from src.utils.logger import get_logger

logger = get_logger(__name__)


class FileSelectPage(QWizardPage):
    """文件选择页"""
    
    def __init__(self, parent=None):
        """初始化文件选择页"""
        super().__init__(parent)
        self.setTitle("选择文件")
        self.setSubTitle("选择要导入的文件或文件夹")
        
        self._file_paths: List[Path] = []
        self._recent_paths: List[str] = []
        
        self._init_ui()
        self._load_recent_paths()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 选择模式
        mode_group = QGroupBox("选择模式", self)
        mode_layout = QVBoxLayout()
        
        self._mode_group = QButtonGroup(self)
        self._single_file_radio = QRadioButton("单文件", self)
        self._multi_file_radio = QRadioButton("多文件", self)
        self._folder_radio = QRadioButton("文件夹", self)
        
        self._mode_group.addButton(self._single_file_radio, 0)
        self._mode_group.addButton(self._multi_file_radio, 1)
        self._mode_group.addButton(self._folder_radio, 2)
        
        mode_layout.addWidget(self._single_file_radio)
        mode_layout.addWidget(self._multi_file_radio)
        mode_layout.addWidget(self._folder_radio)
        self._single_file_radio.setChecked(True)
        
        mode_group.setLayout(mode_layout)
        layout.addWidget(mode_group)
        
        # 文件类型过滤
        filter_group = QGroupBox("文件类型", self)
        filter_layout = QVBoxLayout()
        
        self._filter_combo = QComboBox(self)
        self._filter_combo.addItems([
            "所有文件 (*.*)",
            "图像文件 (*.png *.jpg *.jpeg *.tiff *.tif *.bmp)",
            "CSV 文件 (*.csv)",
            "Excel 文件 (*.xlsx *.xls)",
            "HDF5 文件 (*.h5 *.hdf5)",
            "NIfTI 文件 (*.nii *.nii.gz)",
            "DICOM 文件 (*.dcm)",
            "NumPy 文件 (*.npy *.npz)",
            "MATLAB 文件 (*.mat)",
        ])
        filter_layout.addWidget(self._filter_combo)
        
        filter_group.setLayout(filter_layout)
        layout.addWidget(filter_group)
        
        # 文件夹选项
        folder_group = QGroupBox("文件夹选项", self)
        folder_layout = QVBoxLayout()
        
        self._recursive_check = QCheckBox("递归扫描子文件夹", self)
        self._regex_check = QCheckBox("使用正则表达式匹配文件名", self)
        self._regex_edit = QLineEdit(self)
        self._regex_edit.setPlaceholderText("例如: .*\\.(png|jpg)$")
        self._regex_edit.setEnabled(False)
        
        self._regex_check.toggled.connect(self._regex_edit.setEnabled)
        
        folder_layout.addWidget(self._recursive_check)
        folder_layout.addWidget(self._regex_check)
        folder_layout.addWidget(self._regex_edit)
        
        folder_group.setLayout(folder_layout)
        layout.addWidget(folder_group)
        
        # 选择按钮
        button_layout = QHBoxLayout()
        
        self._select_btn = QPushButton("选择文件...", self)
        self._select_btn.clicked.connect(self._on_select_clicked)
        button_layout.addWidget(self._select_btn)
        
        self._clear_btn = QPushButton("清空", self)
        self._clear_btn.clicked.connect(self._on_clear_clicked)
        button_layout.addWidget(self._clear_btn)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        # 文件列表
        list_label = QLabel("已选择的文件:", self)
        layout.addWidget(list_label)
        
        self._file_list = QListWidget(self)
        self._file_list.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        layout.addWidget(self._file_list)
        
        # 最近路径
        recent_label = QLabel("最近使用的路径:", self)
        layout.addWidget(recent_label)
        
        self._recent_combo = QComboBox(self)
        self._recent_combo.currentTextChanged.connect(self._on_recent_selected)
        layout.addWidget(self._recent_combo)
        
        # 启用拖拽
        self.setAcceptDrops(True)
        
        # 注册字段
        self.registerField("filePaths", self._file_list)
    
    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        """拖拽进入事件"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
    
    def dropEvent(self, event: QDropEvent) -> None:
        """拖拽放下事件"""
        urls = event.mimeData().urls()
        paths = [Path(url.toLocalFile()) for url in urls]
        
        mode = self._mode_group.checkedId()
        
        if mode == 0:  # 单文件
            if paths:
                self._add_file(paths[0])
        elif mode == 1:  # 多文件
            for path in paths:
                if path.is_file():
                    self._add_file(path)
        elif mode == 2:  # 文件夹
            for path in paths:
                if path.is_dir():
                    self._scan_folder(path)
        
        event.acceptProposedAction()
    
    def _on_select_clicked(self) -> None:
        """选择按钮点击"""
        mode = self._mode_group.checkedId()
        filter_text = self._filter_combo.currentText()
        
        if mode == 0:  # 单文件
            file_path, _ = QFileDialog.getOpenFileName(
                self, "选择文件", "", filter_text
            )
            if file_path:
                self._add_file(Path(file_path))
        
        elif mode == 1:  # 多文件
            file_paths, _ = QFileDialog.getOpenFileNames(
                self, "选择文件", "", filter_text
            )
            for file_path in file_paths:
                self._add_file(Path(file_path))
        
        elif mode == 2:  # 文件夹
            folder_path = QFileDialog.getExistingDirectory(self, "选择文件夹")
            if folder_path:
                self._scan_folder(Path(folder_path))
    
    def _add_file(self, path: Path) -> None:
        """添加文件"""
        if path not in self._file_paths and path.exists():
            self._file_paths.append(path)
            item = QListWidgetItem(str(path))
            self._file_list.addItem(item)
            
            # 保存到最近路径
            self._add_recent_path(str(path.parent))
    
    def _scan_folder(self, folder_path: Path) -> None:
        """扫描文件夹"""
        if not folder_path.is_dir():
            return
        
        recursive = self._recursive_check.isChecked()
        use_regex = self._regex_check.isChecked()
        regex_pattern = self._regex_edit.text() if use_regex else None
        
        import re
        if use_regex and regex_pattern:
            try:
                pattern = re.compile(regex_pattern)
            except re.error as e:
                QMessageBox.warning(self, "正则表达式错误", f"无效的正则表达式: {e}")
                return
        else:
            pattern = None
        
        if recursive:
            paths = list(folder_path.rglob("*"))
        else:
            paths = list(folder_path.iterdir())
        
        count = 0
        for path in paths:
            if path.is_file():
                if pattern:
                    if pattern.match(path.name):
                        self._add_file(path)
                        count += 1
                else:
                    self._add_file(path)
                    count += 1
        
        QMessageBox.information(self, "扫描完成", f"找到 {count} 个文件")
        self._add_recent_path(str(folder_path))
    
    def _on_clear_clicked(self) -> None:
        """清空列表"""
        self._file_paths.clear()
        self._file_list.clear()
    
    def _on_recent_selected(self, path: str) -> None:
        """最近路径选择"""
        if path:
            p = Path(path)
            if p.is_dir():
                self._scan_folder(p)
            elif p.is_file():
                self._add_file(p)
    
    def _load_recent_paths(self) -> None:
        """加载最近路径"""
        # TODO: 从配置文件加载
        self._recent_paths = []
        self._update_recent_combo()
    
    def _add_recent_path(self, path: str) -> None:
        """添加到最近路径"""
        if path in self._recent_paths:
            self._recent_paths.remove(path)
        self._recent_paths.insert(0, path)
        
        # 限制数量
        if len(self._recent_paths) > 10:
            self._recent_paths = self._recent_paths[:10]
        
        self._update_recent_combo()
        # TODO: 保存到配置文件
    
    def _update_recent_combo(self) -> None:
        """更新最近路径下拉框"""
        self._recent_combo.clear()
        self._recent_combo.addItems([""] + self._recent_paths)
    
    def get_file_paths(self) -> List[Path]:
        """获取文件路径列表"""
        return self._file_paths.copy()
    
    def validatePage(self) -> bool:
        """验证页面"""
        if not self._file_paths:
            QMessageBox.warning(self, "错误", "请至少选择一个文件")
            return False
        return True
    
    def nextId(self) -> int:
        """下一个页面 ID"""
        # 根据文件类型判断下一个页面
        if not self._file_paths:
            return -1
        
        # 简化：根据第一个文件判断类型
        first_file = self._file_paths[0]
        ext = first_file.suffix.lower()
        
        if ext in ['.png', '.jpg', '.jpeg', '.tiff', '.tif', '.bmp']:
            return 1  # 图像导入页
        elif ext in ['.csv', '.tsv']:
            return 2  # 表格导入页
        elif ext in ['.xlsx', '.xls']:
            return 2  # 表格导入页
        elif ext in ['.nii', '.gz']:
            return 4  # 医学影像导入页
        elif ext in ['.dcm']:
            return 4  # 医学影像导入页
        else:
            return 3  # 配置页（默认）

