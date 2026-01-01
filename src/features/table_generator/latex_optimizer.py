"""
LaTeX 优化器
LaTeX Optimizer

优化 LaTeX 表格输出
"""

from typing import List, Dict, Any, Tuple, Optional
from .table_model import Table, Alignment

from src.utils.logger import get_logger

logger = get_logger(__name__)


class LaTeXOptimizer:
    """LaTeX 优化器"""
    
    def __init__(self, table: Table):
        """
        初始化优化器
        
        Args:
            table: 表格对象
        """
        self._table = table
    
    def optimize_column_widths(self, total_width: str = "\\textwidth") -> str:
        """
        自动计算列宽
        
        Args:
            total_width: 总宽度（LaTeX 长度）
            
        Returns:
            列宽定义字符串
        """
        col_count = self._table.get_column_count()
        if col_count == 0:
            return ""
        
        # 计算每列的最大内容宽度（估算）
        col_widths = []
        for col_idx in range(col_count):
            max_width = 0
            for row in self._table.rows:
                cell = row.get_cell(col_idx)
                if cell:
                    content_len = len(str(cell.content))
                    max_width = max(max_width, content_len)
            
            # 根据内容长度估算宽度
            estimated_width = max(10, max_width * 0.6)  # 简化估算
            col_widths.append(estimated_width)
        
        # 归一化
        total_estimated = sum(col_widths)
        col_specs = []
        
        for width in col_widths:
            ratio = width / total_estimated if total_estimated > 0 else 1.0 / col_count
            # 使用 p{} 列类型
            col_specs.append(f"p{{{ratio:.3f}{total_width}}}")
        
        return "".join(col_specs)
    
    def generate_longtable(
        self,
        caption: str = "",
        label: str = ""
    ) -> str:
        """
        生成长表格（longtable 环境）
        
        Args:
            caption: 标题
            label: 标签
            
        Returns:
            LaTeX 代码
        """
        lines = []
        lines.append("\\usepackage{longtable}")
        lines.append("")
        lines.append("\\begin{longtable}")
        
        # 列对齐
        col_aligns = self._get_column_alignments()
        col_spec = "".join(col_aligns)
        lines.append(f"  {{{col_spec}}}")
        lines.append("")
        
        # 标题和标签
        if caption:
            lines.append(f"  \\caption{{{caption}}}\\\\")
        if label:
            lines.append(f"  \\label{{{label}}}\\\\")
        lines.append("  \\toprule")
        lines.append("  \\endfirsthead")
        lines.append("")
        lines.append("  \\multicolumn{" + str(self._table.get_column_count()) + "}{c}{\\tablename\\ \\thetable\\ -- \\textit{Continued from previous page}} \\\\")
        lines.append("  \\toprule")
        lines.append("  \\endhead")
        lines.append("")
        lines.append("  \\bottomrule")
        lines.append("  \\multicolumn{" + str(self._table.get_column_count()) + "}{r}{\\textit{Continued on next page}} \\\\")
        lines.append("  \\endfoot")
        lines.append("")
        lines.append("  \\bottomrule")
        lines.append("  \\endlastfoot")
        lines.append("")
        
        # 表头
        header_row_count = self._table.get_header_row_count()
        for row_idx in range(header_row_count):
            if row_idx < len(self._table.rows):
                row_data = self._format_latex_row(self._table.rows[row_idx])
                lines.append(f"  {row_data} \\\\")
                if row_idx == header_row_count - 1:
                    lines.append("  \\midrule")
        
        # 数据行
        for row_idx in range(header_row_count, len(self._table.rows)):
            row_data = self._format_latex_row(self._table.rows[row_idx])
            lines.append(f"  {row_data} \\\\")
        
        lines.append("\\end{longtable}")
        
        return "\n".join(lines)
    
    def generate_booktabs_style(self) -> str:
        """
        生成 booktabs 样式表格
        
        Returns:
            LaTeX 代码
        """
        lines = []
        lines.append("\\usepackage{booktabs}")
        lines.append("")
        lines.append("\\begin{table}")
        lines.append("  \\centering")
        
        col_aligns = self._get_column_alignments()
        col_spec = "".join(col_aligns)
        lines.append(f"  \\begin{{tabular}}{{{col_spec}}}")
        lines.append("    \\toprule")
        
        # 表头
        header_row_count = self._table.get_header_row_count()
        for row_idx in range(header_row_count):
            if row_idx < len(self._table.rows):
                row_data = self._format_latex_row(self._table.rows[row_idx])
                lines.append(f"    {row_data} \\\\")
                if row_idx == header_row_count - 1:
                    lines.append("    \\midrule")
        
        # 数据行
        for row_idx in range(header_row_count, len(self._table.rows)):
            row_data = self._format_latex_row(self._table.rows[row_idx])
            lines.append(f"    {row_data} \\\\")
        
        lines.append("    \\bottomrule")
        lines.append("  \\end{tabular}")
        lines.append("\\end{table}")
        
        return "\n".join(lines)
    
    def handle_multirow_multicolumn(self) -> str:
        """
        处理复杂的多行多列表头
        
        Returns:
            优化后的 LaTeX 代码
        """
        lines = []
        lines.append("\\usepackage{multirow}")
        lines.append("")
        lines.append("\\begin{table}")
        lines.append("  \\centering")
        
        col_aligns = self._get_column_alignments()
        col_spec = "".join(col_aligns)
        lines.append(f"  \\begin{{tabular}}{{{col_spec}}}")
        lines.append("    \\hline")
        
        # 处理合并单元格
        header_row_count = self._table.get_header_row_count()
        for row_idx in range(header_row_count):
            if row_idx < len(self._table.rows):
                row = self._table.rows[row_idx]
                row_parts = []
                
                for cell in row.cells:
                    content = str(cell.content).replace("&", "\\&")
                    
                    if cell.rowspan > 1 or cell.colspan > 1:
                        multirow_cmd = ""
                        if cell.rowspan > 1:
                            multirow_cmd = f"\\multirow{{{cell.rowspan}}}{{*}}"
                        
                        multicol_cmd = ""
                        if cell.colspan > 1:
                            multicol_cmd = f"\\multicolumn{{{cell.colspan}}}{{c}}"
                        
                        if multirow_cmd and multicol_cmd:
                            cell_cmd = f"{multirow_cmd}{{{multicol_cmd}{{{content}}}}}"
                        elif multirow_cmd:
                            cell_cmd = f"{multirow_cmd}{{{content}}}"
                        elif multicol_cmd:
                            cell_cmd = f"{multicol_cmd}{{{content}}}"
                        else:
                            cell_cmd = content
                        
                        row_parts.append(cell_cmd)
                    else:
                        row_parts.append(content)
                
                lines.append("    " + " & ".join(row_parts) + " \\\\")
                lines.append("    \\hline")
        
        # 数据行
        for row_idx in range(header_row_count, len(self._table.rows)):
            row_data = self._format_latex_row(self._table.rows[row_idx])
            lines.append(f"    {row_data} \\\\")
        
        lines.append("    \\hline")
        lines.append("  \\end{tabular}")
        lines.append("\\end{table}")
        
        return "\n".join(lines)
    
    def _get_column_alignments(self) -> List[str]:
        """获取列对齐方式"""
        aligns = []
        for col in self._table.columns:
            if col.alignment == Alignment.LEFT:
                aligns.append("l")
            elif col.alignment == Alignment.RIGHT:
                aligns.append("r")
            else:
                aligns.append("c")
        return aligns
    
    def _format_latex_row(self, row) -> str:
        """格式化 LaTeX 行"""
        cells_data = []
        
        for col_idx in range(self._table.get_column_count()):
            cell = row.get_cell(col_idx)
            if cell and not (cell.rowspan > 1 or cell.colspan > 1):  # 简单单元格
                content = str(cell.content).replace("&", "\\&").replace("%", "\\%")
                cells_data.append(content)
            elif not cell:
                cells_data.append("")
        
        return " & ".join(cells_data)

