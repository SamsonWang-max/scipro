"""
分析服务
Analysis Service

提供数据分析和统计功能
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd
from scipy import stats

from src.utils.logger import get_logger, LoggerMixin
from src.core.compute_engine import ComputeEngine, StatisticsResult

logger = get_logger(__name__)


@dataclass
class CorrelationResult:
    """相关性分析结果"""
    correlation_matrix: np.ndarray
    p_values: np.ndarray
    columns: List[str]
    
    def to_dataframe(self) -> pd.DataFrame:
        """转换为 DataFrame"""
        return pd.DataFrame(
            self.correlation_matrix,
            index=self.columns,
            columns=self.columns,
        )


@dataclass
class RegressionResult:
    """回归分析结果"""
    slope: float
    intercept: float
    r_value: float
    p_value: float
    std_err: float
    equation: str
    
    def predict(self, x: np.ndarray) -> np.ndarray:
        """预测"""
        return self.slope * x + self.intercept


@dataclass
class TTestResult:
    """t检验结果"""
    statistic: float
    p_value: float
    degrees_of_freedom: float
    mean_diff: Optional[float] = None
    confidence_interval: Optional[Tuple[float, float]] = None


@dataclass
class AnovaResult:
    """方差分析结果"""
    f_statistic: float
    p_value: float
    between_group_var: float
    within_group_var: float
    groups: int


class AnalysisService(LoggerMixin):
    """
    分析服务
    
    提供各种统计分析功能
    """
    
    def __init__(self, compute_engine: Optional[ComputeEngine] = None):
        """
        初始化分析服务
        
        Args:
            compute_engine: 计算引擎
        """
        self._compute_engine = compute_engine or ComputeEngine()
        
    def descriptive_statistics(
        self,
        data: Union[pd.DataFrame, np.ndarray, pd.Series],
        columns: Optional[List[str]] = None,
    ) -> Dict[str, StatisticsResult]:
        """
        描述性统计分析
        
        Args:
            data: 数据
            columns: 要分析的列
            
        Returns:
            每列的统计结果
        """
        self.logger.info("执行描述性统计分析")
        
        results = {}
        
        if isinstance(data, pd.DataFrame):
            if columns is None:
                columns = data.select_dtypes(include=[np.number]).columns.tolist()
            for col in columns:
                results[col] = self._compute_engine.statistics(data[col].values)
                
        elif isinstance(data, pd.Series):
            results[data.name or "data"] = self._compute_engine.statistics(data.values)
            
        elif isinstance(data, np.ndarray):
            if data.ndim == 1:
                results["data"] = self._compute_engine.statistics(data)
            else:
                for i in range(data.shape[1]):
                    col_name = columns[i] if columns and i < len(columns) else f"col_{i}"
                    results[col_name] = self._compute_engine.statistics(data[:, i])
                    
        return results
        
    def correlation_analysis(
        self,
        data: pd.DataFrame,
        columns: Optional[List[str]] = None,
        method: str = "pearson",
    ) -> CorrelationResult:
        """
        相关性分析
        
        Args:
            data: 数据
            columns: 要分析的列
            method: 相关系数方法 (pearson, spearman, kendall)
            
        Returns:
            相关性分析结果
        """
        self.logger.info(f"执行相关性分析，方法: {method}")
        
        if columns:
            data = data[columns]
        else:
            data = data.select_dtypes(include=[np.number])
            columns = data.columns.tolist()
            
        n = len(columns)
        corr_matrix = np.zeros((n, n))
        p_matrix = np.zeros((n, n))
        
        for i in range(n):
            for j in range(n):
                if i == j:
                    corr_matrix[i, j] = 1.0
                    p_matrix[i, j] = 0.0
                else:
                    x = data.iloc[:, i].dropna()
                    y = data.iloc[:, j].dropna()
                    
                    # 对齐数据
                    common_idx = x.index.intersection(y.index)
                    x = x.loc[common_idx]
                    y = y.loc[common_idx]
                    
                    if len(x) > 2:
                        if method == "pearson":
                            r, p = stats.pearsonr(x, y)
                        elif method == "spearman":
                            r, p = stats.spearmanr(x, y)
                        elif method == "kendall":
                            r, p = stats.kendalltau(x, y)
                        else:
                            raise ValueError(f"不支持的相关系数方法: {method}")
                            
                        corr_matrix[i, j] = r
                        p_matrix[i, j] = p
                        
        return CorrelationResult(
            correlation_matrix=corr_matrix,
            p_values=p_matrix,
            columns=columns,
        )
        
    def linear_regression(
        self,
        x: np.ndarray,
        y: np.ndarray,
    ) -> RegressionResult:
        """
        线性回归分析
        
        Args:
            x: 自变量
            y: 因变量
            
        Returns:
            回归结果
        """
        self.logger.info("执行线性回归分析")
        
        x = np.asarray(x).flatten()
        y = np.asarray(y).flatten()
        
        # 移除 NaN
        mask = ~(np.isnan(x) | np.isnan(y))
        x = x[mask]
        y = y[mask]
        
        slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
        
        # 生成方程字符串
        sign = "+" if intercept >= 0 else "-"
        equation = f"y = {slope:.4f}x {sign} {abs(intercept):.4f}"
        
        return RegressionResult(
            slope=slope,
            intercept=intercept,
            r_value=r_value,
            p_value=p_value,
            std_err=std_err,
            equation=equation,
        )
        
    def t_test(
        self,
        group1: np.ndarray,
        group2: Optional[np.ndarray] = None,
        paired: bool = False,
        alternative: str = "two-sided",
    ) -> TTestResult:
        """
        t检验
        
        Args:
            group1: 第一组数据
            group2: 第二组数据（单样本检验时为 None）
            paired: 是否配对检验
            alternative: 备择假设 (two-sided, less, greater)
            
        Returns:
            t检验结果
        """
        self.logger.info("执行t检验")
        
        group1 = np.asarray(group1).flatten()
        group1 = group1[~np.isnan(group1)]
        
        if group2 is None:
            # 单样本 t 检验
            result = stats.ttest_1samp(group1, 0, alternative=alternative)
            df = len(group1) - 1
        else:
            group2 = np.asarray(group2).flatten()
            group2 = group2[~np.isnan(group2)]
            
            if paired:
                # 配对 t 检验
                result = stats.ttest_rel(group1, group2, alternative=alternative)
                df = len(group1) - 1
            else:
                # 独立样本 t 检验
                result = stats.ttest_ind(group1, group2, alternative=alternative)
                df = len(group1) + len(group2) - 2
                
        mean_diff = np.mean(group1) - (np.mean(group2) if group2 is not None else 0)
        
        return TTestResult(
            statistic=result.statistic,
            p_value=result.pvalue,
            degrees_of_freedom=df,
            mean_diff=mean_diff,
        )
        
    def anova(self, *groups: np.ndarray) -> AnovaResult:
        """
        单因素方差分析
        
        Args:
            *groups: 各组数据
            
        Returns:
            方差分析结果
        """
        self.logger.info("执行方差分析")
        
        # 清理数据
        cleaned_groups = []
        for group in groups:
            group = np.asarray(group).flatten()
            group = group[~np.isnan(group)]
            if len(group) > 0:
                cleaned_groups.append(group)
                
        if len(cleaned_groups) < 2:
            raise ValueError("方差分析至少需要两组数据")
            
        # 执行 ANOVA
        f_stat, p_value = stats.f_oneway(*cleaned_groups)
        
        # 计算组间和组内方差
        grand_mean = np.mean(np.concatenate(cleaned_groups))
        between_var = sum(
            len(g) * (np.mean(g) - grand_mean) ** 2 
            for g in cleaned_groups
        ) / (len(cleaned_groups) - 1)
        
        within_var = sum(
            np.sum((g - np.mean(g)) ** 2) 
            for g in cleaned_groups
        ) / (sum(len(g) for g in cleaned_groups) - len(cleaned_groups))
        
        return AnovaResult(
            f_statistic=f_stat,
            p_value=p_value,
            between_group_var=between_var,
            within_group_var=within_var,
            groups=len(cleaned_groups),
        )
        
    def normality_test(
        self,
        data: np.ndarray,
        method: str = "shapiro",
    ) -> Tuple[float, float]:
        """
        正态性检验
        
        Args:
            data: 数据
            method: 检验方法 (shapiro, kstest, normaltest)
            
        Returns:
            (统计量, p值)
        """
        self.logger.info(f"执行正态性检验，方法: {method}")
        
        data = np.asarray(data).flatten()
        data = data[~np.isnan(data)]
        
        if method == "shapiro":
            stat, p = stats.shapiro(data)
        elif method == "kstest":
            stat, p = stats.kstest(data, "norm")
        elif method == "normaltest":
            stat, p = stats.normaltest(data)
        else:
            raise ValueError(f"不支持的检验方法: {method}")
            
        return stat, p
        
    def histogram(
        self,
        data: np.ndarray,
        bins: Union[int, str] = "auto",
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        计算直方图
        
        Args:
            data: 数据
            bins: 分箱数或方法
            
        Returns:
            (频数, 边界)
        """
        data = np.asarray(data).flatten()
        data = data[~np.isnan(data)]
        
        return np.histogram(data, bins=bins)

