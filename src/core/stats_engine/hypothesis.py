"""
假设检验
Hypothesis Testing

提供 t 检验、ANOVA、非参数检验等。
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple, Union

import numpy as np
from scipy import stats


@dataclass
class TestResult:
    """检验结果"""
    test_name: str
    statistic: float
    p_value: float
    effect_size: Optional[float] = None
    effect_size_name: Optional[str] = None
    degrees_of_freedom: Optional[Union[int, Tuple[int, int]]] = None
    confidence_interval: Optional[Tuple[float, float]] = None
    significant: bool = False
    alpha: float = 0.05
    
    def __post_init__(self):
        """判断是否显著"""
        self.significant = self.p_value < self.alpha
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "test_name": self.test_name,
            "statistic": self.statistic,
            "p_value": self.p_value,
            "effect_size": self.effect_size,
            "effect_size_name": self.effect_size_name,
            "degrees_of_freedom": self.degrees_of_freedom,
            "confidence_interval": self.confidence_interval,
            "significant": self.significant,
            "alpha": self.alpha,
        }


class HypothesisTest:
    """
    假设检验类
    
    提供各种假设检验方法。
    """
    
    def __init__(self, alpha: float = 0.05):
        """
        初始化
        
        Args:
            alpha: 显著性水平
        """
        self._alpha = alpha
    
    # ==================== t 检验 ====================
    
    def t_test_one_sample(
        self,
        data: np.ndarray,
        popmean: float = 0.0,
        alternative: str = "two-sided",
    ) -> TestResult:
        """
        单样本 t 检验
        
        Args:
            data: 样本数据
            popmean: 总体均值假设
            alternative: 备择假设 ("two-sided", "greater", "less")
        """
        statistic, p_value = stats.ttest_1samp(data, popmean)
        
        # 调整 p 值方向
        if alternative == "greater":
            p_value = p_value / 2 if statistic > 0 else 1 - p_value / 2
        elif alternative == "less":
            p_value = p_value / 2 if statistic < 0 else 1 - p_value / 2
        
        # 计算效应量（Cohen's d）
        cohens_d = self._cohens_d_one_sample(data, popmean)
        
        # 置信区间
        mean_val = np.mean(data)
        std_err = np.std(data, ddof=1) / np.sqrt(len(data))
        df = len(data) - 1
        t_critical = stats.t.ppf(1 - self._alpha/2, df)
        ci = (mean_val - t_critical * std_err, mean_val + t_critical * std_err)
        
        return TestResult(
            test_name="One-sample t-test",
            statistic=float(statistic),
            p_value=float(p_value),
            effect_size=cohens_d,
            effect_size_name="Cohen's d",
            degrees_of_freedom=df,
            confidence_interval=ci,
            alpha=self._alpha,
        )
    
    def t_test_independent(
        self,
        group1: np.ndarray,
        group2: np.ndarray,
        equal_var: bool = False,
        alternative: str = "two-sided",
    ) -> TestResult:
        """
        独立样本 t 检验
        
        Args:
            group1: 第一组数据
            group2: 第二组数据
            equal_var: 是否假设方差相等
            alternative: 备择假设
        """
        statistic, p_value = stats.ttest_ind(group1, group2, equal_var=equal_var)
        
        if alternative == "greater":
            p_value = p_value / 2 if statistic > 0 else 1 - p_value / 2
        elif alternative == "less":
            p_value = p_value / 2 if statistic < 0 else 1 - p_value / 2
        
        # 计算效应量
        cohens_d = self._cohens_d_independent(group1, group2)
        
        # 自由度
        if equal_var:
            df = len(group1) + len(group2) - 2
        else:
            # Welch's t-test
            var1, var2 = np.var(group1, ddof=1), np.var(group2, ddof=1)
            n1, n2 = len(group1), len(group2)
            df = (var1/n1 + var2/n2)**2 / ((var1/n1)**2/(n1-1) + (var2/n2)**2/(n2-1))
        
        return TestResult(
            test_name="Independent samples t-test",
            statistic=float(statistic),
            p_value=float(p_value),
            effect_size=cohens_d,
            effect_size_name="Cohen's d",
            degrees_of_freedom=int(df),
            alpha=self._alpha,
        )
    
    def t_test_paired(
        self,
        before: np.ndarray,
        after: np.ndarray,
        alternative: str = "two-sided",
    ) -> TestResult:
        """
        配对样本 t 检验
        
        Args:
            before: 处理前数据
            after: 处理后数据
            alternative: 备择假设
        """
        if len(before) != len(after):
            raise ValueError("配对数据长度必须相同")
        
        differences = after - before
        statistic, p_value = stats.ttest_1samp(differences, 0)
        
        if alternative == "greater":
            p_value = p_value / 2 if statistic > 0 else 1 - p_value / 2
        elif alternative == "less":
            p_value = p_value / 2 if statistic < 0 else 1 - p_value / 2
        
        cohens_d = np.mean(differences) / np.std(differences, ddof=1)
        
        df = len(differences) - 1
        
        return TestResult(
            test_name="Paired samples t-test",
            statistic=float(statistic),
            p_value=float(p_value),
            effect_size=float(cohens_d),
            effect_size_name="Cohen's d",
            degrees_of_freedom=df,
            alpha=self._alpha,
        )
    
    # ==================== 方差分析 ====================
    
    def anova_one_way(
        self,
        groups: List[np.ndarray],
    ) -> TestResult:
        """
        单因素方差分析（ANOVA）
        
        Args:
            groups: 多组数据列表
        """
        statistic, p_value = stats.f_oneway(*groups)
        
        # 计算效应量（η²）
        all_data = np.concatenate(groups)
        grand_mean = np.mean(all_data)
        
        ss_between = sum(len(g) * (np.mean(g) - grand_mean)**2 for g in groups)
        ss_total = np.sum((all_data - grand_mean)**2)
        eta_squared = ss_between / ss_total
        
        df_between = len(groups) - 1
        df_within = sum(len(g) - 1 for g in groups)
        
        return TestResult(
            test_name="One-way ANOVA",
            statistic=float(statistic),
            p_value=float(p_value),
            effect_size=float(eta_squared),
            effect_size_name="η² (eta-squared)",
            degrees_of_freedom=(df_between, df_within),
            alpha=self._alpha,
        )
    
    # ==================== 非参数检验 ====================
    
    def mann_whitney(
        self,
        group1: np.ndarray,
        group2: np.ndarray,
        alternative: str = "two-sided",
    ) -> TestResult:
        """
        Mann-Whitney U 检验（非参数双样本）
        
        Args:
            group1: 第一组数据
            group2: 第二组数据
            alternative: 备择假设
        """
        statistic, p_value = stats.mannwhitneyu(group1, group2, alternative=alternative)
        
        # 计算效应量（r = Z / sqrt(N)）
        n1, n2 = len(group1), len(group2)
        u = statistic
        mu = n1 * n2 / 2
        sigma = np.sqrt(n1 * n2 * (n1 + n2 + 1) / 12)
        z = (u - mu) / sigma
        r = abs(z) / np.sqrt(n1 + n2)
        
        return TestResult(
            test_name="Mann-Whitney U test",
            statistic=float(statistic),
            p_value=float(p_value),
            effect_size=float(r),
            effect_size_name="r (effect size)",
            alpha=self._alpha,
        )
    
    def wilcoxon(
        self,
        before: np.ndarray,
        after: np.ndarray,
        alternative: str = "two-sided",
    ) -> TestResult:
        """
        Wilcoxon 符号秩检验（非参数配对）
        
        Args:
            before: 处理前数据
            after: 处理后数据
            alternative: 备择假设
        """
        if len(before) != len(after):
            raise ValueError("配对数据长度必须相同")
        
        statistic, p_value = stats.wilcoxon(before, after, alternative=alternative)
        
        differences = after - before
        n = len(differences)
        z = stats.norm.ppf(p_value / 2) if p_value > 0 else 0
        r = abs(z) / np.sqrt(n)
        
        return TestResult(
            test_name="Wilcoxon signed-rank test",
            statistic=float(statistic),
            p_value=float(p_value),
            effect_size=float(r),
            effect_size_name="r (effect size)",
            alpha=self._alpha,
        )
    
    def kruskal_wallis(
        self,
        groups: List[np.ndarray],
    ) -> TestResult:
        """
        Kruskal-Wallis H 检验（非参数多组）
        
        Args:
            groups: 多组数据列表
        """
        statistic, p_value = stats.kruskal(*groups)
        
        # 计算效应量（ε²）
        all_data = np.concatenate(groups)
        n_total = len(all_data)
        ranks = stats.rankdata(all_data)
        
        start = 0
        rank_sums = []
        for g in groups:
            end = start + len(g)
            rank_sums.append(np.sum(ranks[start:end]))
            start = end
        
        h = statistic
        epsilon_squared = (h - len(groups) + 1) / (n_total - len(groups))
        
        return TestResult(
            test_name="Kruskal-Wallis H test",
            statistic=float(statistic),
            p_value=float(p_value),
            effect_size=float(epsilon_squared),
            effect_size_name="ε² (epsilon-squared)",
            degrees_of_freedom=len(groups) - 1,
            alpha=self._alpha,
        )
    
    # ==================== 卡方检验 ====================
    
    def chi_square(
        self,
        observed: np.ndarray,
        expected: Optional[np.ndarray] = None,
    ) -> TestResult:
        """
        卡方检验
        
        Args:
            observed: 观测频数
            expected: 期望频数（None 表示均匀分布）
        """
        if expected is None:
            expected = np.full_like(observed, np.sum(observed) / len(observed))
        
        statistic, p_value = stats.chisquare(observed, expected)
        
        # 计算效应量（Cramér's V）
        n = np.sum(observed)
        min_dim = min(observed.shape)
        cramers_v = np.sqrt(statistic / (n * (min_dim - 1)))
        
        df = len(observed) - 1
        
        return TestResult(
            test_name="Chi-square test",
            statistic=float(statistic),
            p_value=float(p_value),
            effect_size=float(cramers_v),
            effect_size_name="Cramér's V",
            degrees_of_freedom=df,
            alpha=self._alpha,
        )
    
    # ==================== 多重比较校正 ====================
    
    def bonferroni_correction(
        self,
        p_values: np.ndarray,
        alpha: Optional[float] = None,
    ) -> Dict[str, np.ndarray]:
        """
        Bonferroni 校正
        
        Args:
            p_values: p 值数组
            alpha: 显著性水平（None 使用默认值）
            
        Returns:
            校正后的 p 值和显著性
        """
        alpha = alpha or self._alpha
        n = len(p_values)
        corrected_alpha = alpha / n
        corrected_p = np.minimum(p_values * n, 1.0)
        significant = corrected_p < alpha
        
        return {
            "corrected_p_values": corrected_p,
            "corrected_alpha": corrected_alpha,
            "significant": significant,
        }
    
    def fdr_correction(
        self,
        p_values: np.ndarray,
        alpha: Optional[float] = None,
        method: str = "bh",
    ) -> Dict[str, np.ndarray]:
        """
        FDR (False Discovery Rate) 校正
        
        Args:
            p_values: p 值数组
            alpha: 显著性水平
            method: 方法 ("bh" Benjamini-Hochberg, "by" Benjamini-Yekutieli)
            
        Returns:
            校正后的 p 值和显著性
        """
        try:
            from statsmodels.stats.multitest import multipletests
            
            alpha = alpha or self._alpha
            
            if method == "bh":
                method_str = "fdr_bh"
            else:
                method_str = "fdr_by"
            
            rejected, corrected_p, _, _ = multipletests(p_values, alpha=alpha, method=method_str)
            
            return {
                "corrected_p_values": corrected_p,
                "significant": rejected,
            }
        except ImportError:
            # 如果没有 statsmodels，回退到简化的 Benjamini-Hochberg 方法
            alpha = alpha or self._alpha
            n = len(p_values)
            sorted_indices = np.argsort(p_values)
            sorted_p = p_values[sorted_indices]
            
            corrected_p = np.zeros_like(p_values)
            for i, idx in enumerate(sorted_indices):
                corrected_p[idx] = min(sorted_p[i] * n / (i + 1), 1.0)
            
            rejected = corrected_p < alpha
            
            return {
                "corrected_p_values": corrected_p,
                "significant": rejected,
            }
    
    # ==================== 效应量计算 ====================
    
    def _cohens_d_one_sample(self, data: np.ndarray, popmean: float) -> float:
        """计算 Cohen's d（单样本）"""
        mean_val = np.mean(data)
        std_val = np.std(data, ddof=1)
        return (mean_val - popmean) / std_val if std_val > 0 else 0.0
    
    def _cohens_d_independent(self, group1: np.ndarray, group2: np.ndarray) -> float:
        """计算 Cohen's d（独立样本）"""
        mean1, mean2 = np.mean(group1), np.mean(group2)
        var1, var2 = np.var(group1, ddof=1), np.var(group2, ddof=1)
        n1, n2 = len(group1), len(group2)
        
        pooled_std = np.sqrt(((n1 - 1) * var1 + (n2 - 1) * var2) / (n1 + n2 - 2))
        return (mean1 - mean2) / pooled_std if pooled_std > 0 else 0.0
    
    def effect_size_eta_squared(
        self,
        groups: List[np.ndarray],
    ) -> float:
        """
        计算 η² 效应量
        
        Args:
            groups: 多组数据
            
        Returns:
            η² 值
        """
        all_data = np.concatenate(groups)
        grand_mean = np.mean(all_data)
        
        ss_between = sum(len(g) * (np.mean(g) - grand_mean)**2 for g in groups)
        ss_total = np.sum((all_data - grand_mean)**2)
        
        return ss_between / ss_total if ss_total > 0 else 0.0

