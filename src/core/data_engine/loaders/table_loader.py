"""
表格数据加载器
Table Loader

支持 CSV, Excel, TSV, JSON 等表格格式。
"""

import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import numpy as np
import pandas as pd

from .base import BaseLoader, LoadResult, LoaderError
from ..models.table_data import TableData, TableMetadata


class TableLoader(BaseLoader):
    """
    表格数据加载器
    
    支持:
        - CSV (.csv)
        - TSV (.tsv, .txt)
        - Excel (.xlsx, .xls)
        - JSON (.json)
        - Parquet (.parquet)
        - Feather (.feather)
    
    Examples:
        >>> loader = TableLoader()
        >>> 
        >>> # 加载 CSV
        >>> result = loader.load("data.csv")
        >>> 
        >>> # 加载 Excel（指定工作表）
        >>> result = loader.load("data.xlsx", sheet_name="Sheet1")
    """
    
    @property
    def supported_extensions(self) -> List[str]:
        return ["csv", "tsv", "txt", "xlsx", "xls", "json", "parquet", "feather"]
    
    def load(
        self,
        file_path: Union[str, Path],
        encoding: str = "utf-8",
        delimiter: Optional[str] = None,
        sheet_name: Optional[Union[str, int]] = 0,
        header: Optional[int] = 0,
        index_col: Optional[Union[int, str]] = None,
        nrows: Optional[int] = None,
        usecols: Optional[List[str]] = None,
        **kwargs
    ) -> LoadResult:
        """
        加载表格文件
        
        Args:
            file_path: 文件路径
            encoding: 文件编码
            delimiter: 分隔符（CSV/TSV）
            sheet_name: 工作表名称或索引（Excel）
            header: 标题行索引
            index_col: 索引列
            nrows: 读取行数限制
            usecols: 要读取的列
            **kwargs: 额外参数
            
        Returns:
            加载结果
        """
        start_time = time.time()
        
        try:
            path = self._check_file(file_path)
            ext = path.suffix.lower().lstrip(".")
            
            # 根据扩展名选择加载方法
            if ext == "csv":
                df = self._load_csv(path, encoding, delimiter, header, index_col, nrows, usecols, **kwargs)
            elif ext in ["tsv", "txt"]:
                df = self._load_csv(path, encoding, delimiter or "\t", header, index_col, nrows, usecols, **kwargs)
            elif ext in ["xlsx", "xls"]:
                df = self._load_excel(path, sheet_name, header, index_col, nrows, usecols, **kwargs)
            elif ext == "json":
                df = self._load_json(path, **kwargs)
            elif ext == "parquet":
                df = self._load_parquet(path, usecols, **kwargs)
            elif ext == "feather":
                df = self._load_feather(path, usecols, **kwargs)
            else:
                raise LoaderError(f"不支持的表格格式: {ext}")
            
            # 创建元数据
            metadata = TableMetadata(
                name=path.stem,
                source_path=str(path),
                file_size=path.stat().st_size,
                format=ext,
                num_rows=len(df),
                num_columns=len(df.columns),
                has_header=header is not None,
                encoding=encoding,
                delimiter=delimiter or ",",
            )
            
            # 创建表格数据对象
            table_data = TableData(
                data=df,
                metadata=metadata,
            )
            
            load_time = time.time() - start_time
            
            return self._create_result(
                success=True,
                data=table_data,
                file_path=path,
                load_time=load_time,
            )
            
        except Exception as e:
            load_time = time.time() - start_time
            return self._create_result(
                success=False,
                file_path=file_path,
                error=str(e),
                load_time=load_time,
            )
    
    def validate(self, file_path: Union[str, Path]) -> bool:
        """验证表格文件"""
        try:
            path = Path(file_path)
            if not path.exists():
                return False
            
            ext = path.suffix.lower().lstrip(".")
            
            if ext == "csv":
                # 检查是否为有效的 CSV
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    first_line = f.readline()
                    return len(first_line) > 0
            elif ext in ["xlsx", "xls"]:
                # Excel 文件以 PK 开头（ZIP）或有特定签名
                with open(path, "rb") as f:
                    header = f.read(4)
                    return header[:2] == b"PK" or header == b"\xd0\xcf\x11\xe0"
            elif ext == "json":
                with open(path, "r", encoding="utf-8") as f:
                    first_char = f.read(1)
                    return first_char in "[{"
            
            return True
            
        except Exception:
            return False
    
    def get_metadata(self, file_path: Union[str, Path]) -> TableMetadata:
        """提取表格元数据"""
        try:
            path = Path(file_path)
            ext = path.suffix.lower().lstrip(".")
            
            metadata = TableMetadata(
                name=path.stem,
                source_path=str(path),
                file_size=path.stat().st_size,
                format=ext,
            )
            
            # 尝试读取少量数据来获取结构
            try:
                if ext == "csv":
                    df = pd.read_csv(path, nrows=5)
                elif ext in ["tsv", "txt"]:
                    df = pd.read_csv(path, sep="\t", nrows=5)
                elif ext in ["xlsx", "xls"]:
                    df = pd.read_excel(path, nrows=5)
                elif ext == "json":
                    df = pd.read_json(path)
                    df = df.head(5)
                else:
                    return metadata
                
                metadata.num_columns = len(df.columns)
                # 估算总行数（对于大文件）
                if ext == "csv":
                    with open(path, "r", encoding="utf-8", errors="ignore") as f:
                        metadata.num_rows = sum(1 for _ in f) - 1
                else:
                    # 其他格式需要完全读取
                    pass
                    
            except Exception:
                pass
            
            return metadata
            
        except Exception:
            return TableMetadata(name=Path(file_path).stem)
    
    def _load_csv(
        self,
        path: Path,
        encoding: str,
        delimiter: Optional[str],
        header: Optional[int],
        index_col: Optional[Union[int, str]],
        nrows: Optional[int],
        usecols: Optional[List[str]],
        **kwargs
    ) -> pd.DataFrame:
        """加载 CSV 文件"""
        return pd.read_csv(
            path,
            encoding=encoding,
            sep=delimiter or ",",
            header=header,
            index_col=index_col,
            nrows=nrows,
            usecols=usecols,
            **kwargs
        )
    
    def _load_excel(
        self,
        path: Path,
        sheet_name: Optional[Union[str, int]],
        header: Optional[int],
        index_col: Optional[Union[int, str]],
        nrows: Optional[int],
        usecols: Optional[List[str]],
        **kwargs
    ) -> pd.DataFrame:
        """加载 Excel 文件"""
        return pd.read_excel(
            path,
            sheet_name=sheet_name,
            header=header,
            index_col=index_col,
            nrows=nrows,
            usecols=usecols,
            **kwargs
        )
    
    def _load_json(self, path: Path, **kwargs) -> pd.DataFrame:
        """加载 JSON 文件"""
        return pd.read_json(path, **kwargs)
    
    def _load_parquet(
        self,
        path: Path,
        usecols: Optional[List[str]],
        **kwargs
    ) -> pd.DataFrame:
        """加载 Parquet 文件"""
        return pd.read_parquet(path, columns=usecols, **kwargs)
    
    def _load_feather(
        self,
        path: Path,
        usecols: Optional[List[str]],
        **kwargs
    ) -> pd.DataFrame:
        """加载 Feather 文件"""
        return pd.read_feather(path, columns=usecols, **kwargs)

