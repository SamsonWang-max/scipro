"""
表格数据模型
Table Data Model

支持表格数据的存储和操作。
"""

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd

from .base import DataContainer, DataMetadata, DataType, DataValidationError


class ColumnType(Enum):
    """列数据类型"""
    NUMERIC = auto()       # 数值型
    INTEGER = auto()       # 整数型
    FLOAT = auto()         # 浮点型
    STRING = auto()        # 字符串
    CATEGORICAL = auto()   # 分类型
    DATETIME = auto()      # 日期时间
    BOOLEAN = auto()       # 布尔型
    OBJECT = auto()        # 对象型


@dataclass
class ColumnInfo:
    """
    列信息
    
    Attributes:
        name: 列名
        dtype: 数据类型
        column_type: 列类型
        count: 非空值数量
        null_count: 空值数量
        unique_count: 唯一值数量
        min_value: 最小值
        max_value: 最大值
        mean: 平均值
        std: 标准差
        categories: 分类值列表（仅分类型）
    """
    name: str
    dtype: str
    column_type: ColumnType
    count: int = 0
    null_count: int = 0
    unique_count: int = 0
    min_value: Optional[Any] = None
    max_value: Optional[Any] = None
    mean: Optional[float] = None
    std: Optional[float] = None
    categories: Optional[List[str]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "dtype": self.dtype,
            "column_type": self.column_type.name,
            "count": self.count,
            "null_count": self.null_count,
            "unique_count": self.unique_count,
            "min_value": self.min_value,
            "max_value": self.max_value,
            "mean": self.mean,
            "std": self.std,
            "categories": self.categories,
        }


@dataclass
class TableMetadata(DataMetadata):
    """
    表格特定元数据
    """
    num_rows: int = 0
    num_columns: int = 0
    index_column: Optional[str] = None
    column_info: List[ColumnInfo] = field(default_factory=list)
    has_header: bool = True
    encoding: str = "utf-8"
    delimiter: str = ","
    
    def to_dict(self) -> Dict[str, Any]:
        base_dict = super().to_dict()
        base_dict.update({
            "num_rows": self.num_rows,
            "num_columns": self.num_columns,
            "index_column": self.index_column,
            "column_info": [c.to_dict() for c in self.column_info],
            "has_header": self.has_header,
            "encoding": self.encoding,
            "delimiter": self.delimiter,
        })
        return base_dict


class TableData(DataContainer):
    """
    表格数据容器
    
    基于 Pandas DataFrame 的表格数据模型。
    
    Examples:
        >>> # 从字典创建
        >>> table = TableData(pd.DataFrame({
        ...     "x": [1, 2, 3],
        ...     "y": [4, 5, 6]
        ... }))
        >>> 
        >>> # 获取列
        >>> x_col = table.get_column("x")
        >>> 
        >>> # 过滤数据
        >>> filtered = table.filter(lambda row: row["x"] > 1)
    """
    
    def __init__(
        self,
        data: Optional[Union[pd.DataFrame, np.ndarray, Dict]] = None,
        metadata: Optional[TableMetadata] = None,
        columns: Optional[List[str]] = None,
    ):
        """
        初始化表格数据
        
        Args:
            data: 数据源（DataFrame、数组或字典）
            metadata: 元数据
            columns: 列名列表（当 data 为数组时使用）
        """
        # 转换数据为 DataFrame
        if data is not None:
            if isinstance(data, pd.DataFrame):
                df = data
            elif isinstance(data, np.ndarray):
                if columns:
                    df = pd.DataFrame(data, columns=columns)
                else:
                    df = pd.DataFrame(data)
            elif isinstance(data, dict):
                df = pd.DataFrame(data)
            else:
                raise DataValidationError(f"不支持的数据类型: {type(data)}")
        else:
            df = None
        
        super().__init__(
            data=df,
            metadata=metadata or TableMetadata(),
            data_type=DataType.TABLE,
        )
        
        if df is not None:
            self._init_from_dataframe(df)
    
    def _init_from_dataframe(self, df: pd.DataFrame) -> None:
        """从 DataFrame 初始化元信息"""
        if isinstance(self._metadata, TableMetadata):
            self._metadata.num_rows = len(df)
            self._metadata.num_columns = len(df.columns)
            self._metadata.column_info = self._analyze_columns(df)
    
    def _analyze_columns(self, df: pd.DataFrame) -> List[ColumnInfo]:
        """分析列信息"""
        columns_info = []
        
        for col_name in df.columns:
            col = df[col_name]
            dtype = str(col.dtype)
            
            # 确定列类型
            if pd.api.types.is_bool_dtype(col):
                col_type = ColumnType.BOOLEAN
            elif pd.api.types.is_integer_dtype(col):
                col_type = ColumnType.INTEGER
            elif pd.api.types.is_float_dtype(col):
                col_type = ColumnType.FLOAT
            elif pd.api.types.is_numeric_dtype(col):
                col_type = ColumnType.NUMERIC
            elif pd.api.types.is_datetime64_any_dtype(col):
                col_type = ColumnType.DATETIME
            elif pd.api.types.is_categorical_dtype(col):
                col_type = ColumnType.CATEGORICAL
            elif pd.api.types.is_string_dtype(col) or col.dtype == object:
                # 检查是否为分类型
                if col.nunique() / len(col) < 0.1 and col.nunique() < 50:
                    col_type = ColumnType.CATEGORICAL
                else:
                    col_type = ColumnType.STRING
            else:
                col_type = ColumnType.OBJECT
            
            info = ColumnInfo(
                name=str(col_name),
                dtype=dtype,
                column_type=col_type,
                count=col.count(),
                null_count=col.isna().sum(),
                unique_count=col.nunique(),
            )
            
            # 数值列统计
            if col_type in (ColumnType.NUMERIC, ColumnType.INTEGER, ColumnType.FLOAT):
                if not col.isna().all():
                    info.min_value = float(col.min())
                    info.max_value = float(col.max())
                    info.mean = float(col.mean())
                    info.std = float(col.std())
            
            # 分类列
            if col_type == ColumnType.CATEGORICAL:
                info.categories = col.unique().tolist()[:100]  # 限制数量
            
            columns_info.append(info)
        
        return columns_info
    
    # ==================== 属性 ====================
    
    @property
    def shape(self) -> Tuple[int, ...]:
        """获取表格形状 (rows, columns)"""
        if self._data is None:
            return (0, 0)
        return self._data.shape
    
    @property
    def dtype(self) -> np.dtype:
        """获取数据类型（返回第一列的类型）"""
        if self._data is None or len(self._data.columns) == 0:
            return np.dtype(object)
        return self._data.iloc[:, 0].dtype
    
    @property
    def size_bytes(self) -> int:
        """获取内存占用"""
        if self._data is None:
            return 0
        return self._data.memory_usage(deep=True).sum()
    
    @property
    def num_rows(self) -> int:
        """获取行数"""
        if self._data is None:
            return 0
        return len(self._data)
    
    @property
    def num_columns(self) -> int:
        """获取列数"""
        if self._data is None:
            return 0
        return len(self._data.columns)
    
    @property
    def columns(self) -> List[str]:
        """获取列名列表"""
        if self._data is None:
            return []
        return list(self._data.columns)
    
    @property
    def dtypes(self) -> Dict[str, str]:
        """获取各列数据类型"""
        if self._data is None:
            return {}
        return {col: str(dtype) for col, dtype in self._data.dtypes.items()}
    
    @property
    def dataframe(self) -> Optional[pd.DataFrame]:
        """获取 DataFrame"""
        return self._data
    
    # ==================== 实现抽象方法 ====================
    
    def validate(self) -> bool:
        """验证表格数据"""
        if self._data is None:
            return False
        
        if not isinstance(self._data, pd.DataFrame):
            return False
        
        return True
    
    def to_numpy(self) -> np.ndarray:
        """转换为 NumPy 数组"""
        if self._data is None:
            raise DataValidationError("表格数据未加载")
        return self._data.to_numpy()
    
    def copy(self) -> "TableData":
        """创建深拷贝"""
        new_data = self._data.copy() if self._data is not None else None
        new_metadata = TableMetadata(**self._metadata.to_dict()) if isinstance(self._metadata, TableMetadata) else None
        
        return TableData(data=new_data, metadata=new_metadata)
    
    def get_summary(self) -> Dict[str, Any]:
        """获取表格摘要"""
        return {
            "type": "TableData",
            "name": self.name,
            "rows": self.num_rows,
            "columns": self.num_columns,
            "column_names": self.columns[:10],  # 前10列
            "memory": f"{self.size_bytes / 1024:.2f} KB",
        }
    
    # ==================== 表格操作方法 ====================
    
    def get_column(self, name: str) -> pd.Series:
        """
        获取指定列
        
        Args:
            name: 列名
            
        Returns:
            列数据
        """
        if self._data is None:
            raise DataValidationError("表格数据未加载")
        
        if name not in self._data.columns:
            raise KeyError(f"列不存在: {name}")
        
        return self._data[name].copy()
    
    def get_row(self, index: int) -> pd.Series:
        """
        获取指定行
        
        Args:
            index: 行索引
            
        Returns:
            行数据
        """
        if self._data is None:
            raise DataValidationError("表格数据未加载")
        
        return self._data.iloc[index].copy()
    
    def get_value(self, row: int, column: Union[int, str]) -> Any:
        """
        获取指定单元格值
        
        Args:
            row: 行索引
            column: 列索引或列名
            
        Returns:
            单元格值
        """
        if self._data is None:
            raise DataValidationError("表格数据未加载")
        
        if isinstance(column, str):
            return self._data.loc[row, column]
        else:
            return self._data.iloc[row, column]
    
    def select_columns(self, columns: List[str]) -> "TableData":
        """
        选择指定列
        
        Args:
            columns: 列名列表
            
        Returns:
            新的表格数据
        """
        if self._data is None:
            raise DataValidationError("表格数据未加载")
        
        return TableData(self._data[columns].copy())
    
    def filter(self, condition: Union[pd.Series, callable]) -> "TableData":
        """
        过滤行
        
        Args:
            condition: 布尔 Series 或过滤函数
            
        Returns:
            过滤后的表格数据
        """
        if self._data is None:
            raise DataValidationError("表格数据未加载")
        
        if callable(condition):
            mask = self._data.apply(condition, axis=1)
        else:
            mask = condition
        
        return TableData(self._data[mask].copy())
    
    def sort(
        self,
        by: Union[str, List[str]],
        ascending: Union[bool, List[bool]] = True,
    ) -> "TableData":
        """
        排序
        
        Args:
            by: 排序列名
            ascending: 是否升序
            
        Returns:
            排序后的表格数据
        """
        if self._data is None:
            raise DataValidationError("表格数据未加载")
        
        return TableData(self._data.sort_values(by=by, ascending=ascending).copy())
    
    def groupby(
        self,
        by: Union[str, List[str]],
        agg: Dict[str, Union[str, List[str]]],
    ) -> "TableData":
        """
        分组聚合
        
        Args:
            by: 分组列名
            agg: 聚合方式 {column: aggregation}
            
        Returns:
            聚合后的表格数据
        """
        if self._data is None:
            raise DataValidationError("表格数据未加载")
        
        result = self._data.groupby(by).agg(agg).reset_index()
        return TableData(result)
    
    def describe(self) -> pd.DataFrame:
        """获取描述性统计"""
        if self._data is None:
            raise DataValidationError("表格数据未加载")
        
        return self._data.describe()
    
    def head(self, n: int = 5) -> pd.DataFrame:
        """获取前 n 行"""
        if self._data is None:
            return pd.DataFrame()
        return self._data.head(n)
    
    def tail(self, n: int = 5) -> pd.DataFrame:
        """获取后 n 行"""
        if self._data is None:
            return pd.DataFrame()
        return self._data.tail(n)
    
    def dropna(
        self,
        axis: int = 0,
        how: str = "any",
        subset: Optional[List[str]] = None,
    ) -> "TableData":
        """
        删除缺失值
        
        Args:
            axis: 0=行, 1=列
            how: "any" 或 "all"
            subset: 考虑的列子集
            
        Returns:
            删除缺失值后的表格数据
        """
        if self._data is None:
            raise DataValidationError("表格数据未加载")
        
        return TableData(self._data.dropna(axis=axis, how=how, subset=subset).copy())
    
    def fillna(
        self,
        value: Optional[Any] = None,
        method: Optional[str] = None,
    ) -> "TableData":
        """
        填充缺失值
        
        Args:
            value: 填充值
            method: 填充方法 ("ffill", "bfill")
            
        Returns:
            填充后的表格数据
        """
        if self._data is None:
            raise DataValidationError("表格数据未加载")
        
        if method:
            filled = self._data.fillna(method=method)
        else:
            filled = self._data.fillna(value=value)
        
        return TableData(filled.copy())
    
    def merge(
        self,
        other: "TableData",
        on: Optional[Union[str, List[str]]] = None,
        how: str = "inner",
    ) -> "TableData":
        """
        合并表格
        
        Args:
            other: 另一个表格
            on: 连接键
            how: 连接方式
            
        Returns:
            合并后的表格数据
        """
        if self._data is None or other._data is None:
            raise DataValidationError("表格数据未加载")
        
        merged = pd.merge(self._data, other._data, on=on, how=how)
        return TableData(merged)
    
    def to_csv(self, path: str, **kwargs) -> None:
        """导出为 CSV"""
        if self._data is None:
            raise DataValidationError("表格数据未加载")
        
        self._data.to_csv(path, **kwargs)
    
    def to_excel(self, path: str, **kwargs) -> None:
        """导出为 Excel"""
        if self._data is None:
            raise DataValidationError("表格数据未加载")
        
        self._data.to_excel(path, **kwargs)

