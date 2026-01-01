"""
表格导入页
Table Import Page

配置表格导入选项
"""

from typing import List, Optional
from pathlib import Path
from PyQt6.QtWidgets import (
    QWizardPage, QVBoxLayout, QHBoxLayout, QTableWidget,
    QTableWidgetItem, QGroupBox, QComboBox, QSpinBox,
    QLabel, QCheckBox, QLineEdit
)
from PyQt6.QtCore import Qt

from src.utils.logger import get_logger

logger = get_logger(__name__)


class TableImportPage(QWizardPage):
    """表格导入页"""
    
    def __init__(self, parent=None):
        """初始化表格导入页"""
        super().__init__(parent)
        self.setTitle("表格导入配置")
        self.setSubTitle("预览表格并配置导入选项")
        
        self._file_path: Optional[Path] = None
        self._preview_data = None
        
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 表格预览
        preview_group = QGroupBox("表格预览（前 10 行）", self)
        preview_layout = QVBoxLayout()
        
        self._preview_table = QTableWidget(self)
        self._preview_table.setMaximumHeight(300)
        preview_layout.addWidget(self._preview_table)
        
        preview_group.setLayout(preview_layout)
        layout.addWidget(preview_group)
        
        # 读取选项
        read_group = QGroupBox("读取选项", self)
        read_layout = QVBoxLayout()
        
        # 分隔符
        read_layout.addWidget(QLabel("分隔符:", self))
        self._delimiter_combo = QComboBox(self)
        self._delimiter_combo.addItems([", (逗号)", "; (分号)", "\\t (制表符)", "  (空格)", "自定义"])
        self._delimiter_combo.currentTextChanged.connect(self._on_delimiter_changed)
        read_layout.addWidget(self._delimiter_combo)
        
        self._delimiter_custom = QLineEdit(self)
        self._delimiter_custom.setPlaceholderText("自定义分隔符")
        self._delimiter_custom.setVisible(False)
        read_layout.addWidget(self._delimiter_custom)
        
        # 编码
        read_layout.addWidget(QLabel("编码:", self))
        self._encoding_combo = QComboBox(self)
        self._encoding_combo.addItems(["utf-8", "gbk", "gb2312", "latin-1", "iso-8859-1"])
        read_layout.addWidget(self._encoding_combo)
        
        # 表头
        self._header_check = QCheckBox("第一行作为表头", self)
        self._header_check.setChecked(True)
        read_layout.addWidget(self._header_check)
        
        self._header_row_spin = QSpinBox(self)
        self._header_row_spin.setRange(0, 10)
        self._header_row_spin.setValue(0)
        self._header_row_spin.setEnabled(False)
        
        self._header_check.toggled.connect(lambda checked: self._header_row_spin.setEnabled(not checked))
        read_layout.addWidget(QLabel("表头行号:"))
        read_layout.addWidget(self._header_row_spin)
        
        read_group.setLayout(read_layout)
        layout.addWidget(read_group)
        
        # 列类型
        type_group = QGroupBox("列类型（双击列标题修改）", self)
        type_layout = QVBoxLayout()
        
        self._type_table = QTableWidget(self)
        self._type_table.setColumnCount(2)
        self._type_table.setHorizontalHeaderLabels(["列名", "类型"])
        self._type_table.setMaximumHeight(200)
        type_layout.addWidget(self._type_table)
        
        type_group.setLayout(type_layout)
        layout.addWidget(type_group)
        
        # 缺失值处理
        missing_group = QGroupBox("缺失值处理", self)
        missing_layout = QVBoxLayout()
        
        self._missing_strategy = QComboBox(self)
        self._missing_strategy.addItems(["保持为空", "填充为 0", "填充为均值", "填充为前值", "删除行"])
        missing_layout.addWidget(self._missing_strategy)
        
        missing_group.setLayout(missing_layout)
        layout.addWidget(missing_group)
    
    def initializePage(self) -> None:
        """初始化页面"""
        wizard = self.wizard()
        if wizard:
            file_paths = wizard.property("filePaths")
            if file_paths:
                self._file_path = file_paths[0]
                self._load_preview()
    
    def _on_delimiter_changed(self, text: str) -> None:
        """分隔符改变"""
        self._delimiter_custom.setVisible(text == "自定义")
        if text != "自定义":
            self._load_preview()
    
    def _load_preview(self) -> None:
        """加载预览"""
        if not self._file_path:
            return
        
        try:
            import pandas as pd
            
            # 获取分隔符
            delimiter = self._get_delimiter()
            encoding = self._encoding_combo.currentText()
            header = 0 if self._header_check.isChecked() else None
            
            # 读取前 10 行
            df = pd.read_csv(
                self._file_path,
                delimiter=delimiter,
                encoding=encoding,
                header=header,
                nrows=10
            )
            
            self._preview_data = df
            
            # 显示预览
            self._preview_table.setRowCount(len(df))
            self._preview_table.setColumnCount(len(df.columns))
            self._preview_table.setHorizontalHeaderLabels([str(col) for col in df.columns])
            
            for i, row in df.iterrows():
                for j, value in enumerate(row):
                    item = QTableWidgetItem(str(value) if pd.notna(value) else "")
                    self._preview_table.setItem(i, j, item)
            
            # 更新类型表
            self._type_table.setRowCount(len(df.columns))
            for j, col in enumerate(df.columns):
                # 列名
                name_item = QTableWidgetItem(str(col))
                name_item.setFlags(name_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self._type_table.setItem(j, 0, name_item)
                
                # 类型
                dtype = df[col].dtype
                type_str = self._infer_type(dtype)
                type_combo = QComboBox()
                type_combo.addItems(["auto", "int", "float", "str", "datetime", "bool"])
                type_combo.setCurrentText(type_str)
                self._type_table.setCellWidget(j, 1, type_combo)
            
        except Exception as e:
            logger.error(f"加载预览失败: {e}")
    
    def _get_delimiter(self) -> str:
        """获取分隔符"""
        text = self._delimiter_combo.currentText()
        if text == ", (逗号)":
            return ","
        elif text == "; (分号)":
            return ";"
        elif text == "\\t (制表符)":
            return "\t"
        elif text == "  (空格)":
            return " "
        elif text == "自定义":
            return self._delimiter_custom.text() or ","
        return ","
    
    def _infer_type(self, dtype) -> str:
        """推断类型"""
        import pandas as pd
        
        if pd.api.types.is_integer_dtype(dtype):
            return "int"
        elif pd.api.types.is_float_dtype(dtype):
            return "float"
        elif pd.api.types.is_datetime64_any_dtype(dtype):
            return "datetime"
        elif pd.api.types.is_bool_dtype(dtype):
            return "bool"
        else:
            return "str"
    
    def validatePage(self) -> bool:
        """验证页面"""
        if self._preview_data is None:
            return False
        return True

