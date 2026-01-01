"""
表格导出
Table Export

导出表格为多种格式
"""

from typing import Optional
from pathlib import Path
from PyQt6.QtGui import QPixmap, QPainter, QColor, QFont, QPen, QBrush
from PyQt6.QtCore import Qt

from .table_model import Table, Alignment

from src.utils.logger import get_logger

logger = get_logger(__name__)


class TableExporter:
    """表格导出器"""
    
    def __init__(self, table: Table):
        """
        初始化导出器
        
        Args:
            table: 表格对象
        """
        self._table = table
    
    def export_latex(
        self,
        output_path: Path,
        use_booktabs: bool = True,
        use_longtable: bool = False
    ) -> bool:
        """
        导出为 LaTeX 表格代码
        
        Args:
            output_path: 输出路径
            use_booktabs: 使用 booktabs 包
            use_longtable: 使用 longtable 环境
            
        Returns:
            是否成功
        """
        try:
            latex_code = self._generate_latex(use_booktabs, use_longtable)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(latex_code)
            
            logger.info(f"LaTeX 表格已导出: {output_path}")
            return True
        
        except Exception as e:
            logger.error(f"导出 LaTeX 失败: {e}")
            return False
    
    def export_html(self, output_path: Path) -> bool:
        """导出为 HTML 表格"""
        try:
            html_code = self._generate_html()
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_code)
            
            logger.info(f"HTML 表格已导出: {output_path}")
            return True
        
        except Exception as e:
            logger.error(f"导出 HTML 失败: {e}")
            return False
    
    def export_markdown(self, output_path: Path) -> bool:
        """导出为 Markdown 表格"""
        try:
            md_code = self._generate_markdown()
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(md_code)
            
            logger.info(f"Markdown 表格已导出: {output_path}")
            return True
        
        except Exception as e:
            logger.error(f"导出 Markdown 失败: {e}")
            return False
    
    def export_image(
        self,
        output_path: Path,
        format: str = "png",
        dpi: int = 300
    ) -> bool:
        """导出为图像"""
        try:
            pixmap = self._render_to_image(dpi)
            
            success = pixmap.save(str(output_path), format.upper())
            if success:
                logger.info(f"表格图像已导出: {output_path}")
            return success
        
        except Exception as e:
            logger.error(f"导出图像失败: {e}")
            return False
    
    def export_excel(self, output_path: Path) -> bool:
        """导出为 Excel"""
        try:
            import pandas as pd
            
            # 转换为 DataFrame
            df = self._to_dataframe()
            
            df.to_excel(output_path, index=False, header=False)
            
            logger.info(f"Excel 表格已导出: {output_path}")
            return True
        
        except ImportError:
            logger.error("pandas 或 openpyxl 未安装，无法导出 Excel")
            return False
        except Exception as e:
            logger.error(f"导出 Excel 失败: {e}")
            return False
    
    def export_csv(self, output_path: Path, delimiter: str = ",") -> bool:
        """导出为 CSV"""
        try:
            import csv
            
            with open(output_path, 'w', encoding='utf-8', newline='') as f:
                writer = csv.writer(f, delimiter=delimiter)
                
                for row in self._table.rows:
                    row_data = []
                    for col_idx in range(self._table.get_column_count()):
                        cell = row.get_cell(col_idx)
                        if cell:
                            row_data.append(str(cell.content))
                        else:
                            row_data.append("")
                    writer.writerow(row_data)
            
            logger.info(f"CSV 表格已导出: {output_path}")
            return True
        
        except Exception as e:
            logger.error(f"导出 CSV 失败: {e}")
            return False
    
    def _generate_latex(self, use_booktabs: bool, use_longtable: bool) -> str:
        """生成 LaTeX 代码"""
        lines = []
        
        # 包声明
        if use_booktabs:
            lines.append("\\usepackage{booktabs}")
        if use_longtable:
            lines.append("\\usepackage{longtable}")
        lines.append("")
        
        # 表格环境
        if use_longtable:
            lines.append("\\begin{longtable}")
        else:
            lines.append("\\begin{table}")
            lines.append("  \\centering")
        
        # 表头
        header_row_count = self._table.get_header_row_count()
        
        # 列对齐定义
        col_aligns = []
        for col in self._table.columns:
            if col.alignment == Alignment.LEFT:
                col_aligns.append("l")
            elif col.alignment == Alignment.RIGHT:
                col_aligns.append("r")
            else:
                col_aligns.append("c")
        
        col_spec = "".join(col_aligns)
        lines.append(f"  \\begin{{tabular}}{{{col_spec}}}")
        
        if use_booktabs:
            lines.append("    \\toprule")
        else:
            lines.append("    \\hline")
        
        # 表头行
        for row_idx in range(header_row_count):
            if row_idx < len(self._table.rows):
                row_data = self._format_latex_row(self._table.rows[row_idx])
                lines.append(f"    {row_data} \\\\")
                
                if use_booktabs and row_idx == header_row_count - 1:
                    lines.append("    \\midrule")
                elif not use_booktabs:
                    lines.append("    \\hline")
        
        # 数据行
        for row_idx in range(header_row_count, len(self._table.rows)):
            row_data = self._format_latex_row(self._table.rows[row_idx])
            lines.append(f"    {row_data} \\\\")
        
        # 表尾
        if use_booktabs:
            lines.append("    \\bottomrule")
        else:
            lines.append("    \\hline")
        
        lines.append("  \\end{tabular}")
        
        if use_longtable:
            lines.append("\\end{longtable}")
        else:
            lines.append("\\end{table}")
        
        return "\n".join(lines)
    
    def _format_latex_row(self, row) -> str:
        """格式化 LaTeX 行"""
        cells_data = []
        
        for col_idx in range(self._table.get_column_count()):
            cell = row.get_cell(col_idx)
            if cell and not cell.is_spanned():  # 跳过合并单元格的子单元格
                content = str(cell.content).replace("&", "\\&").replace("%", "\\%")
                cells_data.append(content)
            elif not cell:
                cells_data.append("")
        
        return " & ".join(cells_data)
    
    def _generate_html(self) -> str:
        """生成 HTML 代码"""
        lines = ["<table border='1' style='border-collapse: collapse;'>"]
        
        header_row_count = self._table.get_header_row_count()
        
        # 表头
        for row_idx in range(header_row_count):
            if row_idx < len(self._table.rows):
                lines.append("  <tr>")
                for cell in self._table.rows[row_idx].cells:
                    tag = "th" if row_idx < header_row_count else "td"
                    content = str(cell.content).replace("<", "&lt;").replace(">", "&gt;")
                    style = self._get_html_style(cell)
                    lines.append(f"    <{tag} style='{style}' rowspan='{cell.rowspan}' colspan='{cell.colspan}'>{content}</{tag}>")
                lines.append("  </tr>")
        
        # 数据行
        for row_idx in range(header_row_count, len(self._table.rows)):
            lines.append("  <tr>")
            for cell in self._table.rows[row_idx].cells:
                if not cell.is_spanned():  # 跳过合并单元格的子单元格
                    content = str(cell.content).replace("<", "&lt;").replace(">", "&gt;")
                    style = self._get_html_style(cell)
                    lines.append(f"    <td style='{style}' rowspan='{cell.rowspan}' colspan='{cell.colspan}'>{content}</td>")
            lines.append("  </tr>")
        
        lines.append("</table>")
        
        return "\n".join(lines)
    
    def _get_html_style(self, cell) -> str:
        """获取 HTML 样式"""
        styles = []
        
        if cell.style:
            if cell.style.font_bold:
                styles.append("font-weight: bold")
            if cell.style.font_color != "#000000":
                styles.append(f"color: {cell.style.font_color}")
            if cell.style.background_color != "#FFFFFF":
                styles.append(f"background-color: {cell.style.background_color}")
            
            align = cell.style.alignment_horizontal.value
            styles.append(f"text-align: {align}")
        
        return "; ".join(styles)
    
    def _generate_markdown(self) -> str:
        """生成 Markdown 表格"""
        lines = []
        
        header_row_count = self._table.get_header_row_count()
        
        # 表头
        if header_row_count > 0 and len(self._table.rows) > 0:
            header_row = self._table.rows[0]
            header_cells = []
            for col_idx in range(self._table.get_column_count()):
                cell = header_row.get_cell(col_idx)
                content = str(cell.content) if cell else ""
                header_cells.append(content)
            lines.append("| " + " | ".join(header_cells) + " |")
            
            # 分隔符
            separator = "| " + " | ".join(["---"] * len(header_cells)) + " |"
            lines.append(separator)
        
        # 数据行
        for row_idx in range(header_row_count, len(self._table.rows)):
            row_cells = []
            for col_idx in range(self._table.get_column_count()):
                cell = self._table.rows[row_idx].get_cell(col_idx)
                content = str(cell.content) if cell else ""
                row_cells.append(content)
            lines.append("| " + " | ".join(row_cells) + " |")
        
        return "\n".join(lines)
    
    def _render_to_image(self, dpi: int) -> QPixmap:
        """渲染为图像"""
        # 计算尺寸
        total_width = sum(col.width for col in self._table.columns) + 100
        total_height = sum(row.height for row in self._table.rows) + 100
        
        pixmap = QPixmap(int(total_width), int(total_height))
        pixmap.fill(QColor(255, 255, 255))
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 绘制表格
        current_y = 50
        for row in self._table.rows:
            current_x = 50
            row_height = row.height
            
            for col_idx in range(self._table.get_column_count()):
                cell = row.get_cell(col_idx)
                col_width = self._table.columns[col_idx].width if col_idx < len(self._table.columns) else 80
                
                if cell:
                    # 绘制单元格
                    self._draw_cell(painter, cell, current_x, current_y, col_width, row_height)
                
                current_x += col_width
            
            current_y += row_height
        
        painter.end()
        
        return pixmap
    
    def _draw_cell(self, painter: QPainter, cell, x: float, y: float, width: float, height: float) -> None:
        """绘制单元格"""
        if cell.style:
            style = cell.style
            
            # 背景
            if style.background_color != "#FFFFFF":
                painter.fillRect(int(x), int(y), int(width), int(height), QColor(style.background_color))
            
            # 边框
            pen = QPen(QColor(style.border_color), style.border_width)
            painter.setPen(pen)
            
            if style.border_top:
                painter.drawLine(int(x), int(y), int(x + width), int(y))
            if style.border_bottom:
                painter.drawLine(int(x), int(y + height), int(x + width), int(y + height))
            if style.border_left:
                painter.drawLine(int(x), int(y), int(x), int(y + height))
            if style.border_right:
                painter.drawLine(int(x + width), int(y), int(x + width), int(y + height))
        
        # 文本
        font = QFont("Arial", 10)
        if cell.style and cell.style.font_bold:
            font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor(cell.style.font_color if cell.style else "#000000"))
        
        text = str(cell.content)
        painter.drawText(int(x + 5), int(y + height / 2), text)
    
    def _to_dataframe(self):
        """转换为 pandas DataFrame"""
        import pandas as pd
        
        data = []
        for row in self._table.rows:
            row_data = []
            for col_idx in range(self._table.get_column_count()):
                cell = row.get_cell(col_idx)
                row_data.append(str(cell.content) if cell else "")
            data.append(row_data)
        
        return pd.DataFrame(data)

