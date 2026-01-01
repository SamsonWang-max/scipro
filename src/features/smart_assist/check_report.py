"""
检查报告生成器
Check Report Generator

汇总检查结果并生成报告
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from pathlib import Path
from datetime import datetime

from .quality_checker import CheckResult, CheckSeverity

from src.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class CheckSummary:
    """检查摘要"""
    total_checks: int
    critical_count: int
    high_count: int
    medium_count: int
    low_count: int
    auto_fixable_count: int


class CheckReportGenerator:
    """检查报告生成器"""
    
    def __init__(self):
        """初始化报告生成器"""
        pass
    
    def generate_report(
        self,
        check_results: List[CheckResult],
        title: str = "质量检查报告"
    ) -> Dict[str, Any]:
        """
        生成检查报告
        
        Args:
            check_results: 检查结果列表
            title: 报告标题
            
        Returns:
            报告字典
        """
        # 统计摘要
        summary = self._generate_summary(check_results)
        
        # 按类型分组
        grouped_results = self._group_by_type(check_results)
        
        # 按严重性分组
        severity_results = self._group_by_severity(check_results)
        
        report = {
            "title": title,
            "timestamp": datetime.now().isoformat(),
            "summary": {
                "total": summary.total_checks,
                "critical": summary.critical_count,
                "high": summary.high_count,
                "medium": summary.medium_count,
                "low": summary.low_count,
                "auto_fixable": summary.auto_fixable_count,
            },
            "results_by_type": grouped_results,
            "results_by_severity": severity_results,
            "all_results": [
                {
                    "type": r.check_type,
                    "severity": r.severity.value,
                    "message": r.message,
                    "element_id": r.element_id,
                    "suggestion": r.suggestion,
                    "can_auto_fix": r.can_auto_fix,
                }
                for r in check_results
            ]
        }
        
        return report
    
    def generate_text_report(
        self,
        check_results: List[CheckResult],
        title: str = "质量检查报告"
    ) -> str:
        """
        生成文本格式报告
        
        Args:
            check_results: 检查结果列表
            title: 报告标题
            
        Returns:
            文本报告
        """
        summary = self._generate_summary(check_results)
        
        lines = [
            "=" * 60,
            title,
            "=" * 60,
            "",
            f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "检查摘要:",
            f"  总计: {summary.total_checks}",
            f"  严重: {summary.critical_count}",
            f"  高: {summary.high_count}",
            f"  中: {summary.medium_count}",
            f"  低: {summary.low_count}",
            f"  可自动修复: {summary.auto_fixable_count}",
            "",
            "详细信息:",
            "",
        ]
        
        # 按严重性排序
        severity_order = [
            CheckSeverity.CRITICAL,
            CheckSeverity.HIGH,
            CheckSeverity.MEDIUM,
            CheckSeverity.LOW
        ]
        
        for severity in severity_order:
            severity_results = [r for r in check_results if r.severity == severity]
            if severity_results:
                lines.append(f"[{severity.value.upper()}]")
                for result in severity_results:
                    lines.append(f"  • {result.check_type}: {result.message}")
                    if result.suggestion:
                        lines.append(f"    建议: {result.suggestion}")
                    if result.element_id:
                        lines.append(f"    元素: {result.element_id}")
                    if result.can_auto_fix:
                        lines.append(f"    [可自动修复]")
                    lines.append("")
        
        return "\n".join(lines)
    
    def generate_html_report(
        self,
        check_results: List[CheckResult],
        title: str = "质量检查报告"
    ) -> str:
        """
        生成 HTML 格式报告
        
        Args:
            check_results: 检查结果列表
            title: 报告标题
            
        Returns:
            HTML 报告
        """
        summary = self._generate_summary(check_results)
        
        severity_colors = {
            CheckSeverity.CRITICAL: "#FF0000",
            CheckSeverity.HIGH: "#FF6B6B",
            CheckSeverity.MEDIUM: "#FFA500",
            CheckSeverity.LOW: "#FFD700",
        }
        
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>{title}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        h1 {{ color: #333; }}
        .summary {{ background: #f5f5f5; padding: 15px; border-radius: 5px; margin: 20px 0; }}
        .summary-item {{ display: inline-block; margin: 5px 15px; }}
        .result {{ margin: 10px 0; padding: 10px; border-left: 4px solid #ccc; }}
        .severity-critical {{ border-left-color: {severity_colors[CheckSeverity.CRITICAL]}; }}
        .severity-high {{ border-left-color: {severity_colors[CheckSeverity.HIGH]}; }}
        .severity-medium {{ border-left-color: {severity_colors[CheckSeverity.MEDIUM]}; }}
        .severity-low {{ border-left-color: {severity_colors[CheckSeverity.LOW]}; }}
        .auto-fix {{ color: #008000; font-weight: bold; }}
    </style>
</head>
<body>
    <h1>{title}</h1>
    <p>生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    
    <div class="summary">
        <h2>检查摘要</h2>
        <div class="summary-item">总计: {summary.total_checks}</div>
        <div class="summary-item">严重: {summary.critical_count}</div>
        <div class="summary-item">高: {summary.high_count}</div>
        <div class="summary-item">中: {summary.medium_count}</div>
        <div class="summary-item">低: {summary.low_count}</div>
        <div class="summary-item">可自动修复: {summary.auto_fixable_count}</div>
    </div>
    
    <h2>详细信息</h2>
"""
        
        for result in check_results:
            severity_class = f"severity-{result.severity.value}"
            auto_fix_marker = '<span class="auto-fix">[可自动修复]</span>' if result.can_auto_fix else ''
            
            html += f"""
    <div class="result {severity_class}">
        <h3>{result.check_type} [{result.severity.value.upper()}]</h3>
        <p><strong>问题:</strong> {result.message}</p>
        {f'<p><strong>建议:</strong> {result.suggestion}</p>' if result.suggestion else ''}
        {f'<p><strong>元素 ID:</strong> {result.element_id}</p>' if result.element_id else ''}
        <p>{auto_fix_marker}</p>
    </div>
"""
        
        html += """
</body>
</html>
"""
        
        return html
    
    def export_report(
        self,
        check_results: List[CheckResult],
        output_path: Path,
        format: str = "text"
    ) -> bool:
        """
        导出报告到文件
        
        Args:
            check_results: 检查结果列表
            output_path: 输出路径
            format: 格式（text, html, json）
            
        Returns:
            是否成功
        """
        try:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            if format == "text":
                content = self.generate_text_report(check_results)
                output_path = output_path.with_suffix(".txt")
            elif format == "html":
                content = self.generate_html_report(check_results)
                output_path = output_path.with_suffix(".html")
            elif format == "json":
                import json
                report = self.generate_report(check_results)
                content = json.dumps(report, indent=2, ensure_ascii=False)
                output_path = output_path.with_suffix(".json")
            else:
                logger.error(f"不支持的格式: {format}")
                return False
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            logger.info(f"报告已导出: {output_path}")
            return True
        
        except Exception as e:
            logger.error(f"导出报告失败: {e}")
            return False
    
    def batch_fix(
        self,
        check_results: List[CheckResult],
        elements: List[Dict[str, Any]]
    ) -> tuple[List[CheckResult], List[CheckResult]]:
        """
        批量修复可自动修复的问题
        
        Args:
            check_results: 检查结果列表
            elements: 元素列表（会被修改）
            
        Returns:
            (成功修复的列表, 失败修复的列表)
        """
        from .quality_checker import QualityChecker
        
        checker = QualityChecker()
        fixed = []
        failed = []
        
        for result in check_results:
            if result.can_auto_fix:
                success = checker.auto_fix(result, elements)
                if success:
                    fixed.append(result)
                else:
                    failed.append(result)
        
        return fixed, failed
    
    def _generate_summary(self, check_results: List[CheckResult]) -> CheckSummary:
        """生成摘要"""
        return CheckSummary(
            total_checks=len(check_results),
            critical_count=sum(1 for r in check_results if r.severity == CheckSeverity.CRITICAL),
            high_count=sum(1 for r in check_results if r.severity == CheckSeverity.HIGH),
            medium_count=sum(1 for r in check_results if r.severity == CheckSeverity.MEDIUM),
            low_count=sum(1 for r in check_results if r.severity == CheckSeverity.LOW),
            auto_fixable_count=sum(1 for r in check_results if r.can_auto_fix),
        )
    
    def _group_by_type(self, check_results: List[CheckResult]) -> Dict[str, List[CheckResult]]:
        """按类型分组"""
        grouped = {}
        for result in check_results:
            if result.check_type not in grouped:
                grouped[result.check_type] = []
            grouped[result.check_type].append(result)
        return grouped
    
    def _group_by_severity(self, check_results: List[CheckResult]) -> Dict[str, List[CheckResult]]:
        """按严重性分组"""
        grouped = {}
        for result in check_results:
            severity = result.severity.value
            if severity not in grouped:
                grouped[severity] = []
            grouped[severity].append(result)
        return grouped

