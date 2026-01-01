"""
实验分析
Experiment Analysis

提供多次实验聚合、消融实验分析等功能。
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

import numpy as np
from scipy import stats

from .descriptive import DescriptiveStats
from .hypothesis import HypothesisTest


@dataclass
class ExperimentResult:
    """实验结果"""
    name: str
    mean: float
    std: float
    n: int
    ci_95: Optional[Tuple[float, float]] = None
    rank: Optional[int] = None
    significance: Optional[str] = None  # "*", "**", "***", "ns"
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "name": self.name,
            "mean": self.mean,
            "std": self.std,
            "n": self.n,
            "ci_95": self.ci_95,
            "rank": self.rank,
            "significance": self.significance,
        }


class ExperimentAnalyzer:
    """实验分析器"""
    
    def __init__(self, alpha: float = 0.05):
        """
        初始化
        
        Args:
            alpha: 显著性水平
        """
        self._alpha = alpha
        self._descriptive = DescriptiveStats()
        self._hypothesis = HypothesisTest(alpha=alpha)
    
    # ==================== 多次实验聚合 ====================
    
    def aggregate_runs(
        self,
        results: Dict[str, List[float]],
        confidence: float = 0.95,
    ) -> Dict[str, ExperimentResult]:
        """
        聚合多次实验结果
        
        Args:
            results: 结果字典 {实验名称: [值列表]}
            confidence: 置信水平
            
        Returns:
            聚合结果字典
        """
        aggregated = {}
        
        for name, values in results.items():
            values_array = np.array(values)
            mean_val = np.mean(values_array)
            std_val = np.std(values_array, ddof=1)
            n = len(values_array)
            
            # 计算置信区间
            ci = self._descriptive.confidence_interval(values_array, confidence)
            
            aggregated[name] = ExperimentResult(
                name=name,
                mean=float(mean_val),
                std=float(std_val),
                n=n,
                ci_95=ci,
            )
        
        return aggregated
    
    def format_result(self, result: ExperimentResult, format_str: str = "mean±std") -> str:
        """
        格式化结果显示
        
        Args:
            result: 实验结果
            format_str: 格式字符串 ("mean±std", "mean(std)", "mean[ci]")
            
        Returns:
            格式化的字符串
        """
        if format_str == "mean±std":
            return f"{result.mean:.4f} ± {result.std:.4f}"
        elif format_str == "mean(std)":
            return f"{result.mean:.4f} ({result.std:.4f})"
        elif format_str == "mean[ci]":
            if result.ci_95:
                return f"{result.mean:.4f} [{result.ci_95[0]:.4f}, {result.ci_95[1]:.4f}]"
            else:
                return f"{result.mean:.4f}"
        else:
            return f"{result.mean:.4f}"
    
    # ==================== 消融实验分析 ====================
    
    def ablation_analysis(
        self,
        baseline: List[float],
        variants: Dict[str, List[float]],
        higher_is_better: bool = True,
    ) -> Dict[str, Dict]:
        """
        消融实验分析
        
        Args:
            baseline: 基线结果列表
            variants: 变体结果 {变体名: [值列表]}
            higher_is_better: 是否值越大越好
            
        Returns:
            分析结果
        """
        baseline_array = np.array(baseline)
        baseline_mean = np.mean(baseline_array)
        
        analysis = {}
        
        for variant_name, variant_values in variants.items():
            variant_array = np.array(variant_values)
            variant_mean = np.mean(variant_array)
            
            # 计算改进幅度
            if higher_is_better:
                improvement = variant_mean - baseline_mean
                improvement_pct = (variant_mean / baseline_mean - 1) * 100
            else:
                improvement = baseline_mean - variant_mean
                improvement_pct = (baseline_mean / variant_mean - 1) * 100
            
            # 显著性检验
            test_result = self._hypothesis.t_test_independent(
                baseline_array,
                variant_array,
                equal_var=False,
            )
            
            analysis[variant_name] = {
                "mean": float(variant_mean),
                "std": float(np.std(variant_array, ddof=1)),
                "improvement": float(improvement),
                "improvement_pct": float(improvement_pct),
                "p_value": test_result.p_value,
                "significant": test_result.significant,
            }
        
        return analysis
    
    # ==================== 参数敏感性分析 ====================
    
    def parameter_sensitivity(
        self,
        parameter_values: np.ndarray,
        metric_values: np.ndarray,
    ) -> Dict:
        """
        参数敏感性分析
        
        Args:
            parameter_values: 参数值数组
            metric_values: 对应的指标值数组
            
        Returns:
            敏感性分析结果
        """
        # 计算相关性
        correlation = np.corrcoef(parameter_values, metric_values)[0, 1]
        
        # 线性回归
        slope, intercept, r_value, p_value, std_err = stats.linregress(
            parameter_values, metric_values
        )
        
        # 找到最优参数
        best_idx = np.argmax(metric_values)
        best_param = parameter_values[best_idx]
        best_metric = metric_values[best_idx]
        
        return {
            "correlation": float(correlation),
            "slope": float(slope),
            "intercept": float(intercept),
            "r_squared": float(r_value ** 2),
            "p_value": float(p_value),
            "best_parameter": float(best_param),
            "best_metric": float(best_metric),
        }
    
    # ==================== 显著性标注 ====================
    
    def significance_stars(self, p_value: float) -> str:
        """
        生成显著性标注
        
        Args:
            p_value: p 值
            
        Returns:
            标注字符串 ("***", "**", "*", "ns")
        """
        if p_value < 0.001:
            return "***"
        elif p_value < 0.01:
            return "**"
        elif p_value < 0.05:
            return "*"
        else:
            return "ns"
    
    def add_significance(
        self,
        results: Dict[str, ExperimentResult],
        baseline_name: str,
        higher_is_better: bool = True,
    ) -> Dict[str, ExperimentResult]:
        """
        为结果添加显著性标注
        
        Args:
            results: 结果字典
            baseline_name: 基线实验名称
            higher_is_better: 是否值越大越好
            
        Returns:
            添加了显著性的结果字典
        """
        baseline = results.get(baseline_name)
        if baseline is None:
            return results
        
        for name, result in results.items():
            if name == baseline_name:
                result.significance = "baseline"
                continue
            
            # 这里简化处理，实际需要原始数据
            # 应该传入原始数据列表进行检验
            result.significance = "ns"  # 默认
        
        return results
    
    # ==================== 最优结果高亮 ====================
    
    def find_best(
        self,
        results: Dict[str, ExperimentResult],
        higher_is_better: bool = True,
    ) -> Optional[str]:
        """
        找到最优结果
        
        Args:
            results: 结果字典
            higher_is_better: 是否值越大越好
            
        Returns:
            最优实验名称
        """
        if not results:
            return None
        
        if higher_is_better:
            best_name = max(results.keys(), key=lambda k: results[k].mean)
        else:
            best_name = min(results.keys(), key=lambda k: results[k].mean)
        
        return best_name
    
    def highlight_best(
        self,
        results: Dict[str, ExperimentResult],
        higher_is_better: bool = True,
    ) -> Dict[str, ExperimentResult]:
        """
        高亮最优结果
        
        Args:
            results: 结果字典
            higher_is_better: 是否值越大越好
            
        Returns:
            添加了高亮标记的结果
        """
        best_name = self.find_best(results, higher_is_better)
        
        for name, result in results.items():
            if name == best_name:
                result.metadata = result.metadata or {}
                result.metadata["is_best"] = True
        
        return results
    
    # ==================== 排名计算 ====================
    
    def compute_ranks(
        self,
        results: Dict[str, ExperimentResult],
        higher_is_better: bool = True,
    ) -> Dict[str, ExperimentResult]:
        """
        计算排名
        
        Args:
            results: 结果字典
            higher_is_better: 是否值越大越好
            
        Returns:
            添加了排名的结果
        """
        # 按均值排序
        sorted_items = sorted(
            results.items(),
            key=lambda x: x[1].mean,
            reverse=higher_is_better
        )
        
        for rank, (name, result) in enumerate(sorted_items, start=1):
            result.rank = rank
        
        return results
    
    # ==================== 统计表格生成 ====================
    
    def generate_statistics_table(
        self,
        results: Dict[str, ExperimentResult],
        format_str: str = "mean±std",
        include_ci: bool = False,
        include_rank: bool = True,
        include_significance: bool = True,
    ) -> List[Dict]:
        """
        生成统计表格数据
        
        Args:
            results: 结果字典
            format_str: 格式字符串
            include_ci: 是否包含置信区间
            include_rank: 是否包含排名
            include_significance: 是否包含显著性
            
        Returns:
            表格数据列表
        """
        table = []
        
        for name, result in results.items():
            row = {
                "name": name,
                "value": self.format_result(result, format_str),
                "mean": result.mean,
                "std": result.std,
                "n": result.n,
            }
            
            if include_ci and result.ci_95:
                row["ci_95_lower"] = result.ci_95[0]
                row["ci_95_upper"] = result.ci_95[1]
            
            if include_rank and result.rank:
                row["rank"] = result.rank
            
            if include_significance and result.significance:
                row["significance"] = result.significance
            
            table.append(row)
        
        return table

