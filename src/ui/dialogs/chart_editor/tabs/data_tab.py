"""
数据配置标签页
Data Tab

配置图表数据
"""

from typing import Dict, Any, List, Optional
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QComboBox, QGroupBox,
    QLabel, QLineEdit, QCheckBox, QSpinBox, QListWidget,
    QListWidgetItem, QFileDialog
)
from PyQt6.QtCore import Qt, pyqtSignal

from src.utils.logger import get_logger

logger = get_logger(__name__)


class DataTab(QWidget):
    """数据配置标签页"""
    
    # 信号
    config_changed = pyqtSignal(dict)  # config update
    
    def __init__(self, parent=None):
        """初始化数据标签页"""
        super().__init__(parent)
        
        self._config: Dict[str, Any] = {}
        self._data_source = "manual"  # manual, file, imported
        
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 数据源选择
        source_group = QGroupBox("数据源", self)
        source_layout = QVBoxLayout()
        
        self._source_combo = QComboBox(self)
        self._source_combo.addItems(["手动输入", "从文件导入", "已导入数据"])
        self._source_combo.currentTextChanged.connect(self._on_source_changed)
        source_layout.addWidget(self._source_combo)
        
        # 文件选择（文件模式）
        file_layout = QHBoxLayout()
        self._file_edit = QLineEdit(self)
        self._file_edit.setPlaceholderText("选择数据文件...")
        self._file_edit.setEnabled(False)
        file_layout.addWidget(self._file_edit)
        
        self._browse_btn = QPushButton("浏览...", self)
        self._browse_btn.setEnabled(False)
        self._browse_btn.clicked.connect(self._on_browse_file)
        file_layout.addWidget(self._browse_btn)
        
        source_layout.addLayout(file_layout)
        
        # 已导入数据选择（导入模式）
        self._imported_combo = QComboBox(self)
        self._imported_combo.setEnabled(False)
        self._imported_combo.currentTextChanged.connect(self._on_imported_selected)
        source_layout.addWidget(QLabel("已导入数据:"))
        source_layout.addWidget(self._imported_combo)
        
        source_group.setLayout(source_layout)
        layout.addWidget(source_group)
        
        # 数据表格编辑器
        table_group = QGroupBox("数据表格", self)
        table_layout = QVBoxLayout()
        
        # 工具栏
        toolbar_layout = QHBoxLayout()
        
        self._add_row_btn = QPushButton("添加行", self)
        self._add_row_btn.clicked.connect(self._on_add_row)
        toolbar_layout.addWidget(self._add_row_btn)
        
        self._add_col_btn = QPushButton("添加列", self)
        self._add_col_btn.clicked.connect(self._on_add_col)
        toolbar_layout.addWidget(self._add_col_btn)
        
        self._delete_row_btn = QPushButton("删除行", self)
        self._delete_row_btn.clicked.connect(self._on_delete_row)
        toolbar_layout.addWidget(self._delete_row_btn)
        
        toolbar_layout.addStretch()
        
        table_layout.addLayout(toolbar_layout)
        
        # 数据表格
        self._data_table = QTableWidget(self)
        self._data_table.setColumnCount(2)
        self._data_table.setHorizontalHeaderLabels(["X", "Y"])
        self._data_table.itemChanged.connect(self._on_data_changed)
        self._data_table.setMaximumHeight(300)
        table_layout.addWidget(self._data_table)
        
        table_group.setLayout(table_layout)
        layout.addWidget(table_group)
        
        # 轴映射
        mapping_group = QGroupBox("轴映射", self)
        mapping_layout = QVBoxLayout()
        
        mapping_layout.addWidget(QLabel("X 轴数据列:"))
        self._x_column_combo = QComboBox(self)
        self._x_column_combo.currentTextChanged.connect(self._on_mapping_changed)
        mapping_layout.addWidget(self._x_column_combo)
        
        mapping_layout.addWidget(QLabel("Y 轴数据列:"))
        self._y_column_combo = QComboBox(self)
        self._y_column_combo.currentTextChanged.connect(self._on_mapping_changed)
        mapping_layout.addWidget(self._y_column_combo)
        
        mapping_group.setLayout(mapping_layout)
        layout.addWidget(mapping_group)
        
        # 系列管理
        series_group = QGroupBox("系列管理", self)
        series_layout = QVBoxLayout()
        
        self._series_list = QListWidget(self)
        self._series_list.setMaximumHeight(150)
        series_layout.addWidget(self._series_list)
        
        btn_layout = QHBoxLayout()
        
        self._add_series_btn = QPushButton("添加系列", self)
        self._add_series_btn.clicked.connect(self._on_add_series)
        btn_layout.addWidget(self._add_series_btn)
        
        self._delete_series_btn = QPushButton("删除系列", self)
        self._delete_series_btn.clicked.connect(self._on_delete_series)
        btn_layout.addWidget(self._delete_series_btn)
        
        series_layout.addLayout(btn_layout)
        
        series_group.setLayout(series_layout)
        layout.addWidget(series_group)
        
        # 数据预处理
        preprocess_group = QGroupBox("数据预处理", self)
        preprocess_layout = QVBoxLayout()
        
        self._filter_check = QCheckBox("启用过滤", self)
        preprocess_layout.addWidget(self._filter_check)
        
        self._sample_check = QCheckBox("采样", self)
        preprocess_layout.addWidget(self._sample_check)
        
        self._sample_size = QSpinBox(self)
        self._sample_size.setRange(10, 10000)
        self._sample_size.setValue(100)
        self._sample_size.setEnabled(False)
        self._sample_check.toggled.connect(self._sample_size.setEnabled)
        preprocess_layout.addWidget(QLabel("采样数量:"))
        preprocess_layout.addWidget(self._sample_size)
        
        preprocess_group.setLayout(preprocess_layout)
        layout.addWidget(preprocess_group)
        
        layout.addStretch()
    
    def _on_source_changed(self, text: str) -> None:
        """数据源改变"""
        if text == "从文件导入":
            self._file_edit.setEnabled(True)
            self._browse_btn.setEnabled(True)
            self._imported_combo.setEnabled(False)
            self._data_source = "file"
        elif text == "已导入数据":
            self._file_edit.setEnabled(False)
            self._browse_btn.setEnabled(False)
            self._imported_combo.setEnabled(True)
            self._data_source = "imported"
        else:
            self._file_edit.setEnabled(False)
            self._browse_btn.setEnabled(False)
            self._imported_combo.setEnabled(False)
            self._data_source = "manual"
    
    def _on_browse_file(self) -> None:
        """浏览文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择数据文件", "", "CSV 文件 (*.csv);;Excel 文件 (*.xlsx);;所有文件 (*.*)"
        )
        if file_path:
            self._file_edit.setText(file_path)
            self._load_from_file(file_path)
    
    def _load_from_file(self, file_path: str) -> None:
        """从文件加载数据"""
        try:
            import pandas as pd
            from pathlib import Path
            
            path = Path(file_path)
            if path.suffix.lower() == '.csv':
                df = pd.read_csv(file_path)
            elif path.suffix.lower() in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path)
            else:
                return
            
            # 填充表格
            self._data_table.setRowCount(len(df))
            self._data_table.setColumnCount(len(df.columns))
            self._data_table.setHorizontalHeaderLabels([str(col) for col in df.columns])
            
            for i, row in df.iterrows():
                for j, value in enumerate(row):
                    item = QTableWidgetItem(str(value) if pd.notna(value) else "")
                    self._data_table.setItem(i, j, item)
            
            # 更新列选择
            self._update_column_combos()
            
        except Exception as e:
            logger.error(f"加载文件失败: {file_path}, {e}")
    
    def _on_imported_selected(self, name: str) -> None:
        """已导入数据选择"""
        # TODO: 从数据管理器加载数据
        pass
    
    def _on_data_changed(self) -> None:
        """数据改变"""
        self._update_column_combos()
        self._emit_config_changed()
    
    def _update_column_combos(self) -> None:
        """更新列选择下拉框"""
        cols = [self._data_table.horizontalHeaderItem(i).text() 
                for i in range(self._data_table.columnCount())]
        
        self._x_column_combo.clear()
        self._x_column_combo.addItems(cols)
        
        self._y_column_combo.clear()
        self._y_column_combo.addItems(cols)
    
    def _on_mapping_changed(self) -> None:
        """映射改变"""
        self._emit_config_changed()
    
    def _on_add_row(self) -> None:
        """添加行"""
        row = self._data_table.rowCount()
        self._data_table.insertRow(row)
    
    def _on_add_col(self) -> None:
        """添加列"""
        col = self._data_table.columnCount()
        self._data_table.insertColumn(col)
        self._data_table.setHorizontalHeaderItem(col, QTableWidgetItem(f"列{col+1}"))
        self._update_column_combos()
    
    def _on_delete_row(self) -> None:
        """删除行"""
        current_row = self._data_table.currentRow()
        if current_row >= 0:
            self._data_table.removeRow(current_row)
            self._on_data_changed()
    
    def _on_add_series(self) -> None:
        """添加系列"""
        item = QListWidgetItem(f"系列 {self._series_list.count() + 1}")
        item.setData(Qt.ItemDataRole.UserRole, {"x": 0, "y": 1})
        self._series_list.addItem(item)
        self._emit_config_changed()
    
    def _on_delete_series(self) -> None:
        """删除系列"""
        current_item = self._series_list.currentItem()
        if current_item:
            row = self._series_list.row(current_item)
            self._series_list.takeItem(row)
            self._emit_config_changed()
    
    def _emit_config_changed(self) -> None:
        """发射配置改变信号"""
        config = self.get_config()
        self.config_changed.emit(config)
    
    def set_config(self, config: Dict[str, Any]) -> None:
        """设置配置"""
        self._config = config
        
        # 更新数据表格
        data = config.get("data", {})
        series_list = config.get("series", [])
        
        if series_list:
            # 使用第一个系列的数据
            series = series_list[0]
            x_data = series.get("x", [])
            y_data = series.get("y", [])
            
            max_len = max(len(x_data), len(y_data))
            self._data_table.setRowCount(max_len)
            
            for i in range(max_len):
                if i < len(x_data):
                    self._data_table.setItem(i, 0, QTableWidgetItem(str(x_data[i])))
                if i < len(y_data):
                    self._data_table.setItem(i, 1, QTableWidgetItem(str(y_data[i])))
    
    def get_config(self) -> Dict[str, Any]:
        """获取配置"""
        # 从表格读取数据
        data = {"x": [], "y": []}
        
        x_col = self._x_column_combo.currentIndex()
        y_col = self._y_column_combo.currentIndex()
        
        for row in range(self._data_table.rowCount()):
            x_item = self._data_table.item(row, x_col)
            y_item = self._data_table.item(row, y_col)
            
            if x_item and y_item:
                try:
                    x_val = float(x_item.text())
                    y_val = float(y_item.text())
                    data["x"].append(x_val)
                    data["y"].append(y_val)
                except ValueError:
                    pass
        
        # 系列列表
        series_list = []
        for i in range(self._series_list.count()):
            item = self._series_list.item(i)
            series_data = item.data(Qt.ItemDataRole.UserRole) or {"x": 0, "y": 1}
            series_list.append({
                "name": item.text(),
                "x": data["x"],
                "y": data["y"],
            })
        
        return {
            "data": data,
            "series": series_list,
        }

