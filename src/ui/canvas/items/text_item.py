"""文本项"""
from typing import Optional
from PyQt6.QtWidgets import QGraphicsItem, QStyleOptionGraphicsItem, QWidget, QTextEdit
from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QPainter, QFont, QColor, QTextDocument, QTextCharFormat

from .base_item import BaseItem

from src.utils.logger import get_logger

logger = get_logger(__name__)


class TextItem(BaseItem):
    """富文本项（支持 LaTeX）"""
    
    def __init__(self, text: str = "", parent: Optional[QGraphicsItem] = None):
        """初始化文本项"""
        super().__init__(parent)
        
        self._text = text
        self._font = QFont("Arial", 12)
        self._color = QColor(0, 0, 0)
        self._rect = QRectF(0, 0, 200, 100)
        self._alignment = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop
        
        # LaTeX 支持（简化版）
        self._use_latex = False
        
        # 文本文档
        self._document = QTextDocument(self)
        self._update_document()
    
    def set_text(self, text: str) -> None:
        """设置文本"""
        self._text = text
        self._update_document()
        self.update()
        self.prepareGeometryChange()
    
    def get_text(self) -> str:
        """获取文本"""
        return self._text
    
    def set_font(self, font: QFont) -> None:
        """设置字体"""
        self._font = font
        self._update_document()
        self.update()
        self.prepareGeometryChange()
    
    def set_color(self, color: QColor) -> None:
        """设置颜色"""
        self._color = color
        self._update_document()
        self.update()
    
    def set_rect(self, rect: QRectF) -> None:
        """设置文本矩形"""
        self._rect = rect
        self._document.setTextWidth(rect.width())
        self.update()
        self.prepareGeometryChange()
    
    def set_latex(self, use_latex: bool) -> None:
        """启用/禁用 LaTeX"""
        self._use_latex = use_latex
        self._update_document()
        self.update()
    
    def _update_document(self) -> None:
        """更新文本文档"""
        self._document.setDefaultFont(self._font)
        self._document.setDefaultTextOption(self._get_text_option())
        
        if self._use_latex:
            # TODO: 集成 LaTeX 渲染（如使用 matplotlib 或其他库）
            self._document.setHtml(f"<span style='color: {self._color.name()};'>{self._escape_html(self._text)}</span>")
        else:
            self._document.setPlainText(self._text)
            self._document.setDefaultTextOption(self._get_text_option())
    
    def _get_text_option(self):
        """获取文本选项"""
        from PyQt6.QtGui import QTextOption
        option = QTextOption(self._alignment)
        option.setWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
        return option
    
    def _escape_html(self, text: str) -> str:
        """转义 HTML"""
        return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    
    def boundingRect(self) -> QRectF:
        """边界矩形"""
        doc_size = self._document.size()
        return QRectF(self._rect.topLeft(), doc_size)
    
    def draw_item(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget: Optional[QWidget] = None) -> None:
        """绘制文本"""
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        
        # 设置绘制区域
        painter.translate(self._rect.topLeft())
        self._document.drawContents(painter, QRectF(0, 0, self._rect.width(), self._rect.height()))

