"""
质量检查器
Quality Checker

检查分辨率、字体大小、元素重叠等质量问题
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum
import math

from src.utils.logger import get_logger

logger = get_logger(__name__)


class CheckSeverity(Enum):
    """检查严重性"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class CheckResult:
    """检查结果"""
    check_type: str
    severity: CheckSeverity
    message: str
    element_id: Optional[str] = None
    suggestion: str = ""
    can_auto_fix: bool = False
    fix_data: Dict[str, Any] = None  # 自动修复所需数据


class QualityChecker:
    """质量检查器"""
    
    # 默认阈值
    MIN_DPI = 300
    MIN_FONT_SIZE = 8  # 点
    MIN_ELEMENT_SPACING = 5  # 像素
    MIN_CONTRAST_RATIO = 4.5  # WCAG AA
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        初始化质量检查器
        
        Args:
            config: 检查配置（可自定义阈值）
        """
        self._config = config or {}
        self._min_dpi = self._config.get("min_dpi", self.MIN_DPI)
        self._min_font_size = self._config.get("min_font_size", self.MIN_FONT_SIZE)
        self._min_element_spacing = self._config.get("min_element_spacing", self.MIN_ELEMENT_SPACING)
        self._min_contrast = self._config.get("min_contrast", self.MIN_CONTRAST_RATIO)
    
    def check_all(
        self,
        elements: List[Dict[str, Any]],
        canvas_info: Dict[str, Any]
    ) -> List[CheckResult]:
        """
        执行所有检查
        
        Args:
            elements: 元素列表
            canvas_info: 画布信息（width, height, dpi 等）
            
        Returns:
            检查结果列表
        """
        results = []
        
        # DPI 检查
        dpi_results = self.check_dpi(canvas_info)
        results.extend(dpi_results)
        
        # 字体大小检查
        font_results = self.check_font_sizes(elements)
        results.extend(font_results)
        
        # 元素重叠检查
        overlap_results = self.check_overlaps(elements)
        results.extend(overlap_results)
        
        # 对齐检查
        alignment_results = self.check_alignment(elements)
        results.extend(alignment_results)
        
        # 一致性检查
        consistency_results = self.check_consistency(elements)
        results.extend(consistency_results)
        
        # 期刊规范检查
        journal_results = self.check_journal_compliance(canvas_info, elements)
        results.extend(journal_results)
        
        return results
    
    def check_dpi(self, canvas_info: Dict[str, Any]) -> List[CheckResult]:
        """检查分辨率（DPI）"""
        results = []
        dpi = canvas_info.get("dpi", 72)
        
        if dpi < self._min_dpi:
            severity = CheckSeverity.HIGH if dpi < 150 else CheckSeverity.MEDIUM
            results.append(CheckResult(
                check_type="dpi",
                severity=severity,
                message=f"分辨率过低: {dpi} DPI (建议 ≥{self._min_dpi} DPI)",
                suggestion=f"将 DPI 设置为至少 {self._min_dpi}",
                can_auto_fix=True,
                fix_data={"target_dpi": self._min_dpi}
            ))
        
        return results
    
    def check_font_sizes(self, elements: List[Dict[str, Any]]) -> List[CheckResult]:
        """检查字体大小"""
        results = []
        
        for element in elements:
            if "font_size" not in element:
                continue
            
            font_size = element.get("font_size", 0)
            element_id = element.get("id", "unknown")
            
            if font_size < self._min_font_size:
                results.append(CheckResult(
                    check_type="font_size",
                    severity=CheckSeverity.MEDIUM,
                    message=f"字体过小: {font_size}pt (建议 ≥{self._min_font_size}pt)",
                    element_id=element_id,
                    suggestion=f"将字体大小调整为至少 {self._min_font_size}pt",
                    can_auto_fix=True,
                    fix_data={"target_font_size": self._min_font_size}
                ))
        
        return results
    
    def check_overlaps(self, elements: List[Dict[str, Any]]) -> List[CheckResult]:
        """检查元素重叠"""
        results = []
        
        for i, elem1 in enumerate(elements):
            for elem2 in elements[i+1:]:
                if self._elements_overlap(elem1, elem2):
                    results.append(CheckResult(
                        check_type="overlap",
                        severity=CheckSeverity.MEDIUM,
                        message=f"元素重叠: {elem1.get('id', 'unknown')} 与 {elem2.get('id', 'unknown')}",
                        element_id=elem1.get("id"),
                        suggestion="调整元素位置以避免重叠",
                        can_auto_fix=True,
                        fix_data={"element1": elem1, "element2": elem2}
                    ))
        
        return results
    
    def check_alignment(self, elements: List[Dict[str, Any]]) -> List[CheckResult]:
        """检查对齐"""
        results = []
        
        if len(elements) < 2:
            return results
        
        # 检查水平对齐
        x_coords = [e.get("x", 0) for e in elements if "x" in e]
        if x_coords:
            x_variance = self._variance(x_coords)
            if x_variance > 10:  # 阈值
                results.append(CheckResult(
                    check_type="alignment",
                    severity=CheckSeverity.LOW,
                    message="元素水平对齐不佳",
                    suggestion="对齐元素以便于阅读",
                    can_auto_fix=True,
                    fix_data={"alignment": "horizontal"}
                ))
        
        # 检查垂直对齐
        y_coords = [e.get("y", 0) for e in elements if "y" in e]
        if y_coords:
            y_variance = self._variance(y_coords)
            if y_variance > 10:
                results.append(CheckResult(
                    check_type="alignment",
                    severity=CheckSeverity.LOW,
                    message="元素垂直对齐不佳",
                    suggestion="对齐元素以便于阅读",
                    can_auto_fix=True,
                    fix_data={"alignment": "vertical"}
                ))
        
        return results
    
    def check_consistency(self, elements: List[Dict[str, Any]]) -> List[CheckResult]:
        """检查一致性（字体、颜色、线宽等）"""
        results = []
        
        # 检查字体一致性
        font_families = set()
        font_sizes = []
        
        for element in elements:
            if "font_family" in element:
                font_families.add(element["font_family"])
            if "font_size" in element:
                font_sizes.append(element["font_size"])
        
        if len(font_families) > 3:
            results.append(CheckResult(
                check_type="consistency",
                severity=CheckSeverity.LOW,
                message=f"字体种类过多: {len(font_families)} 种",
                suggestion="统一使用 1-2 种字体",
                can_auto_fix=False
            ))
        
        if font_sizes:
            size_variance = self._variance(font_sizes)
            if size_variance > 100:  # 阈值
                results.append(CheckResult(
                    check_type="consistency",
                    severity=CheckSeverity.LOW,
                    message="字体大小差异较大",
                    suggestion="统一字体大小或建立明确的层级",
                    can_auto_fix=False
                ))
        
        # 检查颜色一致性
        colors = [e.get("color") for e in elements if "color" in e]
        unique_colors = set(colors)
        if len(unique_colors) > 10:
            results.append(CheckResult(
                check_type="consistency",
                severity=CheckSeverity.LOW,
                message=f"颜色种类过多: {len(unique_colors)} 种",
                suggestion="使用统一的配色方案",
                can_auto_fix=False
            ))
        
        return results
    
    def check_journal_compliance(
        self,
        canvas_info: Dict[str, Any],
        elements: List[Dict[str, Any]]
    ) -> List[CheckResult]:
        """检查期刊规范合规性"""
        results = []
        
        journal_standard = canvas_info.get("journal_standard", "")
        
        if journal_standard == "IEEE":
            # IEEE 规范检查
            dpi = canvas_info.get("dpi", 72)
            if dpi < 300:
                results.append(CheckResult(
                    check_type="journal_compliance",
                    severity=CheckSeverity.HIGH,
                    message="IEEE 要求 DPI ≥ 300",
                    suggestion="调整 DPI 至 300 或更高",
                    can_auto_fix=True,
                    fix_data={"target_dpi": 300}
                ))
        
        elif journal_standard == "Nature":
            # Nature 规范检查
            width = canvas_info.get("width", 0)
            height = canvas_info.get("height", 0)
            # Nature 通常要求单栏宽度约 89mm
            if width < 89 * 3.779527559:  # mm to pixels at 72 DPI
                results.append(CheckResult(
                    check_type="journal_compliance",
                    severity=CheckSeverity.MEDIUM,
                    message="Nature 单栏宽度建议约 89mm",
                    suggestion="调整画布宽度",
                    can_auto_fix=False
                ))
        
        return results
    
    def _elements_overlap(
        self,
        elem1: Dict[str, Any],
        elem2: Dict[str, Any]
    ) -> bool:
        """检查两个元素是否重叠"""
        x1 = elem1.get("x", 0)
        y1 = elem1.get("y", 0)
        w1 = elem1.get("width", 0)
        h1 = elem1.get("height", 0)
        
        x2 = elem2.get("x", 0)
        y2 = elem2.get("y", 0)
        w2 = elem2.get("width", 0)
        h2 = elem2.get("height", 0)
        
        return not (x1 + w1 <= x2 or x2 + w2 <= x1 or y1 + h1 <= y2 or y2 + h2 <= y1)
    
    def _variance(self, values: List[float]) -> float:
        """计算方差"""
        if not values:
            return 0.0
        mean = sum(values) / len(values)
        return sum((x - mean) ** 2 for x in values) / len(values)
    
    def auto_fix(self, result: CheckResult, elements: List[Dict[str, Any]]) -> bool:
        """
        自动修复问题
        
        Args:
            result: 检查结果
            elements: 元素列表
            
        Returns:
            是否成功
        """
        if not result.can_auto_fix:
            return False
        
        try:
            if result.check_type == "dpi":
                # DPI 修复由上层处理
                return True
            
            elif result.check_type == "font_size":
                if result.element_id:
                    for element in elements:
                        if element.get("id") == result.element_id:
                            element["font_size"] = result.fix_data["target_font_size"]
                            return True
            
            elif result.check_type == "overlap":
                # 调整元素位置
                elem1 = result.fix_data.get("element1")
                elem2 = result.fix_data.get("element2")
                if elem1 and elem2:
                    # 简单修复：移动第二个元素
                    elem2["x"] = elem1.get("x", 0) + elem1.get("width", 0) + self._min_element_spacing
                    return True
            
            elif result.check_type == "alignment":
                alignment = result.fix_data.get("alignment")
                if alignment == "horizontal":
                    # 水平对齐：使用平均 X 坐标
                    x_coords = [e.get("x", 0) for e in elements if "x" in e]
                    if x_coords:
                        avg_x = sum(x_coords) / len(x_coords)
                        for element in elements:
                            if "x" in element:
                                element["x"] = avg_x
                        return True
                elif alignment == "vertical":
                    # 垂直对齐：使用平均 Y 坐标
                    y_coords = [e.get("y", 0) for e in elements if "y" in e]
                    if y_coords:
                        avg_y = sum(y_coords) / len(y_coords)
                        for element in elements:
                            if "y" in element:
                                element["y"] = avg_y
                        return True
            
        except Exception as e:
            logger.error(f"自动修复失败: {e}")
            return False
        
        return False

