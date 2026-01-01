"""
导出服务
Export Service

处理图表和数据的导出功能
"""

from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import numpy as np
from matplotlib.figure import Figure

from src.utils.logger import get_logger, LoggerMixin

logger = get_logger(__name__)


class ExportFormat(Enum):
    """导出格式"""
    PNG = "png"
    JPEG = "jpeg"
    SVG = "svg"
    PDF = "pdf"
    EPS = "eps"
    TIFF = "tiff"


@dataclass
class ExportOptions:
    """导出选项"""
    format: ExportFormat = ExportFormat.PNG
    width: int = 800
    height: int = 600
    dpi: int = 300
    quality: int = 95
    transparent: bool = False
    embed_fonts: bool = True
    
    # PDF 特定选项
    pdf_metadata: Optional[Dict[str, str]] = None
    
    # SVG 特定选项
    svg_fonttype: str = "path"  # "path" 或 "none"


class ExportService(LoggerMixin):
    """
    导出服务
    
    提供图表和数据的导出功能
    """
    
    def __init__(self):
        """初始化导出服务"""
        self._default_options = ExportOptions()
        
    @property
    def default_options(self) -> ExportOptions:
        """获取默认导出选项"""
        return self._default_options
        
    @default_options.setter
    def default_options(self, options: ExportOptions) -> None:
        """设置默认导出选项"""
        self._default_options = options
        
    def export_figure(
        self,
        figure: Figure,
        file_path: Union[str, Path],
        options: Optional[ExportOptions] = None,
    ) -> None:
        """
        导出 matplotlib 图形
        
        Args:
            figure: matplotlib Figure 对象
            file_path: 导出路径
            options: 导出选项
        """
        file_path = Path(file_path)
        options = options or self._default_options
        
        self.logger.info(f"导出图形: {file_path}")
        
        # 设置图形大小
        figure.set_size_inches(options.width / options.dpi, options.height / options.dpi)
        
        # 准备保存参数
        save_kwargs = {
            "dpi": options.dpi,
            "facecolor": figure.get_facecolor(),
            "edgecolor": "none",
            "bbox_inches": "tight",
            "pad_inches": 0.1,
        }
        
        # 透明背景
        if options.transparent:
            save_kwargs["transparent"] = True
            save_kwargs["facecolor"] = "none"
            
        # 格式特定选项
        if options.format == ExportFormat.JPEG:
            save_kwargs["quality"] = options.quality
        elif options.format == ExportFormat.SVG:
            import matplotlib
            matplotlib.rcParams["svg.fonttype"] = options.svg_fonttype
        elif options.format == ExportFormat.PDF:
            if options.pdf_metadata:
                save_kwargs["metadata"] = options.pdf_metadata
                
        # 保存图形
        figure.savefig(file_path, format=options.format.value, **save_kwargs)
        
        self.logger.info(f"图形已导出: {file_path}")
        
    def export_image(
        self,
        image: np.ndarray,
        file_path: Union[str, Path],
        options: Optional[ExportOptions] = None,
    ) -> None:
        """
        导出图像数组
        
        Args:
            image: 图像数组
            file_path: 导出路径
            options: 导出选项
        """
        from PIL import Image
        
        file_path = Path(file_path)
        options = options or self._default_options
        
        self.logger.info(f"导出图像: {file_path}")
        
        # 创建 PIL Image
        img = Image.fromarray(image)
        
        # 调整大小
        if img.size != (options.width, options.height):
            img = img.resize((options.width, options.height), Image.Resampling.LANCZOS)
            
        # 保存
        save_kwargs = {}
        
        if options.format == ExportFormat.JPEG:
            save_kwargs["quality"] = options.quality
        elif options.format == ExportFormat.TIFF:
            save_kwargs["compression"] = "tiff_deflate"
            
        img.save(file_path, **save_kwargs)
        
        self.logger.info(f"图像已导出: {file_path}")
        
    def export_data(
        self,
        data: Any,
        file_path: Union[str, Path],
        format: str = "csv",
    ) -> None:
        """
        导出数据
        
        Args:
            data: 数据
            file_path: 导出路径
            format: 导出格式
        """
        import pandas as pd
        
        file_path = Path(file_path)
        
        self.logger.info(f"导出数据: {file_path}")
        
        # 转换为 DataFrame
        if not isinstance(data, pd.DataFrame):
            if isinstance(data, np.ndarray):
                data = pd.DataFrame(data)
            elif isinstance(data, dict):
                data = pd.DataFrame(data)
            else:
                raise ValueError(f"不支持的数据类型: {type(data)}")
                
        # 根据格式导出
        if format == "csv":
            data.to_csv(file_path, index=False)
        elif format in ["xlsx", "excel"]:
            data.to_excel(file_path, index=False)
        elif format == "json":
            data.to_json(file_path, orient="records", force_ascii=False, indent=2)
        else:
            raise ValueError(f"不支持的导出格式: {format}")
            
        self.logger.info(f"数据已导出: {file_path}")
        
    def batch_export(
        self,
        items: List[Dict[str, Any]],
        output_dir: Union[str, Path],
        options: Optional[ExportOptions] = None,
    ) -> List[Path]:
        """
        批量导出
        
        Args:
            items: 导出项目列表，每项包含 {type, data, name}
            output_dir: 输出目录
            options: 导出选项
            
        Returns:
            导出的文件路径列表
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        options = options or self._default_options
        exported = []
        
        self.logger.info(f"批量导出 {len(items)} 个项目到 {output_dir}")
        
        for item in items:
            item_type = item.get("type", "image")
            data = item["data"]
            name = item.get("name", f"export_{len(exported)}")
            
            extension = options.format.value
            file_path = output_dir / f"{name}.{extension}"
            
            try:
                if item_type == "figure":
                    self.export_figure(data, file_path, options)
                elif item_type == "image":
                    self.export_image(data, file_path, options)
                elif item_type == "data":
                    self.export_data(data, file_path)
                else:
                    self.logger.warning(f"未知的导出类型: {item_type}")
                    continue
                    
                exported.append(file_path)
                
            except Exception as e:
                self.logger.error(f"导出失败 {name}: {e}")
                
        self.logger.info(f"批量导出完成，成功 {len(exported)}/{len(items)} 个")
        
        return exported
        
    @staticmethod
    def get_supported_formats() -> List[str]:
        """获取支持的导出格式列表"""
        return [f.value for f in ExportFormat]
        
    @staticmethod
    def get_format_filter(format: ExportFormat) -> str:
        """获取格式的文件过滤器"""
        filter_map = {
            ExportFormat.PNG: "PNG 图像 (*.png)",
            ExportFormat.JPEG: "JPEG 图像 (*.jpg *.jpeg)",
            ExportFormat.SVG: "SVG 矢量图 (*.svg)",
            ExportFormat.PDF: "PDF 文档 (*.pdf)",
            ExportFormat.EPS: "EPS 文件 (*.eps)",
            ExportFormat.TIFF: "TIFF 图像 (*.tiff *.tif)",
        }
        return filter_map.get(format, "所有文件 (*.*)")

