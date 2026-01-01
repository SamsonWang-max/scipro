"""
图像导入页
Image Import Page

配置图像导入选项
"""

from typing import List, Dict, Optional
from pathlib import Path
from PyQt6.QtWidgets import (
    QWizardPage, QVBoxLayout, QHBoxLayout, QPushButton,
    QListWidget, QLabel, QGroupBox, QCheckBox, QComboBox,
    QLineEdit, QSpinBox, QGridLayout
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QPixmap, QIcon

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ImageImportPage(QWizardPage):
    """图像导入页"""
    
    def __init__(self, parent=None):
        """初始化图像导入页"""
        super().__init__(parent)
        self.setTitle("图像导入配置")
        self.setSubTitle("预览图像并配置导入选项")
        
        self._file_paths: List[Path] = []
        self._thumbnails: Dict[Path, QPixmap] = {}
        
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 图像预览
        preview_group = QGroupBox("图像预览", self)
        preview_layout = QVBoxLayout()
        
        self._image_list = QListWidget(self)
        self._image_list.setViewMode(QListWidget.ViewMode.IconMode)
        self._image_list.setIconSize(QSize(128, 128))
        self._image_list.setResizeMode(QListWidget.ResizeMode.Adjust)
        preview_layout.addWidget(self._image_list)
        
        preview_group.setLayout(preview_layout)
        layout.addWidget(preview_group)
        
        # 分组选项
        group_group = QGroupBox("分组选项", self)
        group_layout = QVBoxLayout()
        
        self._group_enabled = QCheckBox("启用分组", self)
        self._group_mode = QComboBox(self)
        self._group_mode.addItems(["按文件夹", "按名称模式", "按创建时间"])
        self._group_mode.setEnabled(False)
        
        self._group_pattern = QLineEdit(self)
        self._group_pattern.setPlaceholderText("名称模式，例如: (.*)_(\\d+)")
        self._group_pattern.setEnabled(False)
        
        self._group_enabled.toggled.connect(self._group_mode.setEnabled)
        self._group_enabled.toggled.connect(self._group_pattern.setEnabled)
        
        group_layout.addWidget(self._group_enabled)
        group_layout.addWidget(QLabel("分组方式:", self))
        group_layout.addWidget(self._group_mode)
        group_layout.addWidget(QLabel("名称模式:", self))
        group_layout.addWidget(self._group_pattern)
        
        group_group.setLayout(group_layout)
        layout.addWidget(group_group)
        
        # 配对选项
        pair_group = QGroupBox("配对选项", self)
        pair_layout = QVBoxLayout()
        
        self._pair_enabled = QCheckBox("启用配对", self)
        self._pair_mode = QComboBox(self)
        self._pair_mode.addItems(["输入-输出", "图像-标签", "图像-掩码"])
        self._pair_mode.setEnabled(False)
        
        self._pair_suffix = QLineEdit(self)
        self._pair_suffix.setPlaceholderText("配对文件后缀，例如: _label.png")
        self._pair_suffix.setEnabled(False)
        
        self._pair_enabled.toggled.connect(self._pair_mode.setEnabled)
        self._pair_enabled.toggled.connect(self._pair_suffix.setEnabled)
        
        pair_layout.addWidget(self._pair_enabled)
        pair_layout.addWidget(QLabel("配对类型:", self))
        pair_layout.addWidget(self._pair_mode)
        pair_layout.addWidget(QLabel("配对后缀:", self))
        pair_layout.addWidget(self._pair_suffix)
        
        pair_group.setLayout(pair_layout)
        layout.addWidget(pair_group)
        
        # 批量重命名
        rename_group = QGroupBox("批量重命名", self)
        rename_layout = QVBoxLayout()
        
        self._rename_enabled = QCheckBox("启用重命名", self)
        self._rename_pattern = QLineEdit(self)
        self._rename_pattern.setPlaceholderText("命名模式，例如: image_{index:04d}")
        self._rename_pattern.setEnabled(False)
        self._rename_start = QSpinBox(self)
        self._rename_start.setRange(0, 99999)
        self._rename_start.setValue(1)
        self._rename_start.setEnabled(False)
        
        self._rename_enabled.toggled.connect(self._rename_pattern.setEnabled)
        self._rename_enabled.toggled.connect(self._rename_start.setEnabled)
        
        rename_layout.addWidget(self._rename_enabled)
        rename_layout.addWidget(QLabel("命名模式:", self))
        rename_layout.addWidget(self._rename_pattern)
        rename_layout.addWidget(QLabel("起始编号:", self))
        rename_layout.addWidget(self._rename_start)
        
        rename_group.setLayout(rename_layout)
        layout.addWidget(rename_group)
        
        # 元数据显示
        meta_group = QGroupBox("元数据", self)
        meta_layout = QGridLayout()
        
        meta_layout.addWidget(QLabel("总文件数:"), 0, 0)
        self._file_count_label = QLabel("0", self)
        meta_layout.addWidget(self._file_count_label, 0, 1)
        
        meta_layout.addWidget(QLabel("图像格式:"), 1, 0)
        self._format_label = QLabel("-", self)
        meta_layout.addWidget(self._format_label, 1, 1)
        
        meta_layout.addWidget(QLabel("平均尺寸:"), 2, 0)
        self._size_label = QLabel("-", self)
        meta_layout.addWidget(self._size_label, 2, 1)
        
        meta_group.setLayout(meta_layout)
        layout.addWidget(meta_group)
    
    def initializePage(self) -> None:
        """初始化页面"""
        wizard = self.wizard()
        if wizard:
            file_paths = wizard.property("filePaths")
            if file_paths:
                self._file_paths = file_paths
                self._load_thumbnails()
                self._update_metadata()
    
    def _load_thumbnails(self) -> None:
        """加载缩略图"""
        self._image_list.clear()
        self._thumbnails.clear()
        
        try:
            from PIL import Image
            from PyQt6.QtGui import QImage
            import io
            
            for file_path in self._file_paths[:50]:  # 限制预览数量
                try:
                    # 加载图像
                    img = Image.open(file_path)
                    img.thumbnail((128, 128))
                    
                    # 转换为 QPixmap
                    if img.mode == 'RGB':
                        qimg = QImage(img.tobytes(), img.width, img.height, QImage.Format.Format_RGB888)
                    else:
                        img = img.convert('RGB')
                        qimg = QImage(img.tobytes(), img.width, img.height, QImage.Format.Format_RGB888)
                    
                    pixmap = QPixmap.fromImage(qimg)
                    self._thumbnails[file_path] = pixmap
        except ImportError:
            logger.warning("PIL 未安装，无法加载图像预览")
                
                # 添加到列表
                item = QListWidgetItem(QIcon(pixmap), file_path.name)
                item.setData(Qt.ItemDataRole.UserRole, str(file_path))
                self._image_list.addItem(item)
                
            except Exception as e:
                logger.error(f"加载缩略图失败: {file_path}, {e}")
                item = QListWidgetItem(file_path.name + " (错误)")
                item.setData(Qt.ItemDataRole.UserRole, str(file_path))
                self._image_list.addItem(item)
    
    def _update_metadata(self) -> None:
        """更新元数据"""
        self._file_count_label.setText(str(len(self._file_paths)))
        
        if self._file_paths:
            # 统计格式
            formats = set()
            sizes = []
            
            from PIL import Image
            
            for file_path in self._file_paths[:10]:  # 采样
                try:
                    img = Image.open(file_path)
                    formats.add(img.format)
                    sizes.append(img.size)
                except Exception:
                    pass
            
            self._format_label.setText(", ".join(formats) if formats else "-")
            
            if sizes:
                avg_width = sum(s[0] for s in sizes) / len(sizes)
                avg_height = sum(s[1] for s in sizes) / len(sizes)
                self._size_label.setText(f"{int(avg_width)} × {int(avg_height)}")
            else:
                self._size_label.setText("-")

