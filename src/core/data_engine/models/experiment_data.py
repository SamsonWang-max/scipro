"""
实验数据模型
Experiment Data Model

支持多次实验、多指标的实验结果数据存储和分析。
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd

from .base import DataContainer, DataMetadata, DataType, DataValidationError


class MetricType(Enum):
    """指标类型"""
    SCALAR = auto()       # 标量指标
    VECTOR = auto()       # 向量指标
    MATRIX = auto()       # 矩阵指标
    CURVE = auto()        # 曲线指标（如 loss 曲线）
    CONFUSION = auto()    # 混淆矩阵
    HISTOGRAM = auto()    # 直方图
    CUSTOM = auto()       # 自定义


class AggregationType(Enum):
    """聚合方式"""
    MEAN = "mean"
    MEDIAN = "median"
    SUM = "sum"
    MIN = "min"
    MAX = "max"
    STD = "std"
    VAR = "var"
    COUNT = "count"


@dataclass
class MetricResult:
    """
    指标结果
    
    Attributes:
        name: 指标名称
        value: 指标值
        metric_type: 指标类型
        unit: 单位
        higher_better: 是否越高越好
        metadata: 额外元数据
    """
    name: str
    value: Any
    metric_type: MetricType = MetricType.SCALAR
    unit: str = ""
    higher_better: bool = True
    timestamp: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        # 处理 numpy 数组
        if isinstance(self.value, np.ndarray):
            value = self.value.tolist()
        else:
            value = self.value
            
        return {
            "name": self.name,
            "value": value,
            "metric_type": self.metric_type.name,
            "unit": self.unit,
            "higher_better": self.higher_better,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "metadata": self.metadata,
        }
    
    def __repr__(self) -> str:
        if self.metric_type == MetricType.SCALAR:
            return f"{self.name}: {self.value:.4f}" if isinstance(self.value, float) else f"{self.name}: {self.value}"
        else:
            return f"{self.name}: [{self.metric_type.name}]"


@dataclass
class ExperimentRun:
    """
    单次实验运行
    
    Attributes:
        run_id: 运行 ID
        name: 运行名称
        start_time: 开始时间
        end_time: 结束时间
        status: 状态 (running, completed, failed)
        metrics: 指标结果字典
        parameters: 实验参数
        artifacts: 产物路径
        notes: 备注
    """
    run_id: str
    name: str = ""
    start_time: datetime = field(default_factory=datetime.now)
    end_time: Optional[datetime] = None
    status: str = "completed"
    metrics: Dict[str, MetricResult] = field(default_factory=dict)
    parameters: Dict[str, Any] = field(default_factory=dict)
    artifacts: Dict[str, str] = field(default_factory=dict)
    notes: str = ""
    tags: List[str] = field(default_factory=list)
    
    @property
    def duration(self) -> Optional[float]:
        """获取运行时长（秒）"""
        if self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return None
    
    def add_metric(
        self,
        name: str,
        value: Any,
        metric_type: MetricType = MetricType.SCALAR,
        **kwargs
    ) -> None:
        """添加指标"""
        self.metrics[name] = MetricResult(
            name=name,
            value=value,
            metric_type=metric_type,
            timestamp=datetime.now(),
            **kwargs
        )
    
    def get_metric(self, name: str) -> Optional[MetricResult]:
        """获取指标"""
        return self.metrics.get(name)
    
    def get_scalar_metrics(self) -> Dict[str, float]:
        """获取所有标量指标"""
        return {
            name: m.value
            for name, m in self.metrics.items()
            if m.metric_type == MetricType.SCALAR and isinstance(m.value, (int, float))
        }
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "run_id": self.run_id,
            "name": self.name,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "status": self.status,
            "duration": self.duration,
            "metrics": {k: v.to_dict() for k, v in self.metrics.items()},
            "parameters": self.parameters,
            "artifacts": self.artifacts,
            "notes": self.notes,
            "tags": self.tags,
        }


@dataclass
class ExperimentMetadata(DataMetadata):
    """
    实验数据特定元数据
    """
    experiment_name: str = ""
    project_name: str = ""
    num_runs: int = 0
    metric_names: List[str] = field(default_factory=list)
    parameter_names: List[str] = field(default_factory=list)
    best_run_id: Optional[str] = None
    primary_metric: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        base_dict = super().to_dict()
        base_dict.update({
            "experiment_name": self.experiment_name,
            "project_name": self.project_name,
            "num_runs": self.num_runs,
            "metric_names": self.metric_names,
            "parameter_names": self.parameter_names,
            "best_run_id": self.best_run_id,
            "primary_metric": self.primary_metric,
        })
        return base_dict


class ExperimentData(DataContainer):
    """
    实验数据容器
    
    管理多次实验运行的结果，支持比较、聚合和可视化。
    
    Examples:
        >>> # 创建实验数据
        >>> exp = ExperimentData(name="分类实验")
        >>> 
        >>> # 添加运行
        >>> run = exp.create_run("run_001")
        >>> run.parameters = {"learning_rate": 0.01, "epochs": 100}
        >>> run.add_metric("accuracy", 0.95)
        >>> run.add_metric("loss", 0.05, higher_better=False)
        >>> 
        >>> # 获取最佳运行
        >>> best = exp.get_best_run("accuracy")
        >>> 
        >>> # 比较运行
        >>> comparison = exp.compare_runs(["run_001", "run_002"], ["accuracy", "loss"])
    """
    
    def __init__(
        self,
        runs: Optional[List[ExperimentRun]] = None,
        metadata: Optional[ExperimentMetadata] = None,
        name: str = "",
        project: str = "",
    ):
        """
        初始化实验数据
        
        Args:
            runs: 实验运行列表
            metadata: 元数据
            name: 实验名称
            project: 项目名称
        """
        super().__init__(
            data=None,
            metadata=metadata or ExperimentMetadata(
                experiment_name=name,
                project_name=project,
            ),
            data_type=DataType.EXPERIMENT,
        )
        
        self._runs: Dict[str, ExperimentRun] = {}
        self._run_counter: int = 0
        
        if runs:
            for run in runs:
                self._runs[run.run_id] = run
            self._update_metadata()
    
    def _update_metadata(self) -> None:
        """更新元数据"""
        if isinstance(self._metadata, ExperimentMetadata):
            self._metadata.num_runs = len(self._runs)
            
            # 收集所有指标和参数名称
            metric_names = set()
            param_names = set()
            
            for run in self._runs.values():
                metric_names.update(run.metrics.keys())
                param_names.update(run.parameters.keys())
            
            self._metadata.metric_names = sorted(metric_names)
            self._metadata.parameter_names = sorted(param_names)
    
    # ==================== 属性 ====================
    
    @property
    def shape(self) -> Tuple[int, ...]:
        """获取形状 (运行数, 指标数)"""
        if isinstance(self._metadata, ExperimentMetadata):
            return (self._metadata.num_runs, len(self._metadata.metric_names))
        return (0, 0)
    
    @property
    def dtype(self) -> np.dtype:
        """获取数据类型"""
        return np.dtype(object)
    
    @property
    def size_bytes(self) -> int:
        """估算内存占用"""
        # 粗略估计
        return len(self._runs) * 1024
    
    @property
    def num_runs(self) -> int:
        """获取运行数量"""
        return len(self._runs)
    
    @property
    def run_ids(self) -> List[str]:
        """获取所有运行 ID"""
        return list(self._runs.keys())
    
    @property
    def metric_names(self) -> List[str]:
        """获取所有指标名称"""
        if isinstance(self._metadata, ExperimentMetadata):
            return self._metadata.metric_names
        return []
    
    @property
    def parameter_names(self) -> List[str]:
        """获取所有参数名称"""
        if isinstance(self._metadata, ExperimentMetadata):
            return self._metadata.parameter_names
        return []
    
    # ==================== 实现抽象方法 ====================
    
    def validate(self) -> bool:
        """验证实验数据"""
        return True
    
    def to_numpy(self) -> np.ndarray:
        """转换为 NumPy 数组（返回标量指标矩阵）"""
        if not self._runs:
            return np.array([])
        
        # 获取所有标量指标
        scalar_metrics = []
        for run in self._runs.values():
            scalar_metrics.extend(run.get_scalar_metrics().keys())
        scalar_metrics = sorted(set(scalar_metrics))
        
        if not scalar_metrics:
            return np.array([])
        
        # 构建矩阵
        data = np.zeros((len(self._runs), len(scalar_metrics)))
        data[:] = np.nan
        
        for i, run in enumerate(self._runs.values()):
            metrics = run.get_scalar_metrics()
            for j, name in enumerate(scalar_metrics):
                if name in metrics:
                    data[i, j] = metrics[name]
        
        return data
    
    def copy(self) -> "ExperimentData":
        """创建深拷贝"""
        import copy
        
        new_runs = [copy.deepcopy(run) for run in self._runs.values()]
        new_metadata = ExperimentMetadata(**self._metadata.to_dict()) if isinstance(self._metadata, ExperimentMetadata) else None
        
        return ExperimentData(
            runs=new_runs,
            metadata=new_metadata,
        )
    
    def get_summary(self) -> Dict[str, Any]:
        """获取实验摘要"""
        return {
            "type": "ExperimentData",
            "name": self.name,
            "project": self._metadata.project_name if isinstance(self._metadata, ExperimentMetadata) else "",
            "num_runs": self.num_runs,
            "metrics": self.metric_names[:5],
            "parameters": self.parameter_names[:5],
        }
    
    # ==================== 运行管理方法 ====================
    
    def create_run(
        self,
        run_id: Optional[str] = None,
        name: str = "",
        parameters: Optional[Dict[str, Any]] = None,
    ) -> ExperimentRun:
        """
        创建新运行
        
        Args:
            run_id: 运行 ID，默认自动生成
            name: 运行名称
            parameters: 实验参数
            
        Returns:
            新创建的运行
        """
        if run_id is None:
            self._run_counter += 1
            run_id = f"run_{self._run_counter:04d}"
        
        if run_id in self._runs:
            raise ValueError(f"运行 ID 已存在: {run_id}")
        
        run = ExperimentRun(
            run_id=run_id,
            name=name or run_id,
            parameters=parameters or {},
        )
        
        self._runs[run_id] = run
        self._update_metadata()
        self.mark_modified()
        
        return run
    
    def add_run(self, run: ExperimentRun) -> None:
        """
        添加运行
        
        Args:
            run: 实验运行
        """
        if run.run_id in self._runs:
            raise ValueError(f"运行 ID 已存在: {run.run_id}")
        
        self._runs[run.run_id] = run
        self._update_metadata()
        self.mark_modified()
    
    def get_run(self, run_id: str) -> Optional[ExperimentRun]:
        """
        获取运行
        
        Args:
            run_id: 运行 ID
            
        Returns:
            实验运行
        """
        return self._runs.get(run_id)
    
    def remove_run(self, run_id: str) -> bool:
        """
        移除运行
        
        Args:
            run_id: 运行 ID
            
        Returns:
            是否成功移除
        """
        if run_id in self._runs:
            del self._runs[run_id]
            self._update_metadata()
            self.mark_modified()
            return True
        return False
    
    def get_all_runs(self) -> List[ExperimentRun]:
        """获取所有运行"""
        return list(self._runs.values())
    
    # ==================== 分析方法 ====================
    
    def get_best_run(
        self,
        metric: str,
        higher_better: Optional[bool] = None,
    ) -> Optional[ExperimentRun]:
        """
        获取最佳运行
        
        Args:
            metric: 评估指标名称
            higher_better: 是否越高越好（默认从指标定义获取）
            
        Returns:
            最佳运行
        """
        best_run = None
        best_value = None
        
        for run in self._runs.values():
            result = run.get_metric(metric)
            if result is None:
                continue
            
            if not isinstance(result.value, (int, float)):
                continue
            
            value = result.value
            is_higher_better = higher_better if higher_better is not None else result.higher_better
            
            if best_value is None:
                best_value = value
                best_run = run
            elif is_higher_better and value > best_value:
                best_value = value
                best_run = run
            elif not is_higher_better and value < best_value:
                best_value = value
                best_run = run
        
        return best_run
    
    def compare_runs(
        self,
        run_ids: List[str],
        metrics: Optional[List[str]] = None,
    ) -> pd.DataFrame:
        """
        比较运行
        
        Args:
            run_ids: 要比较的运行 ID 列表
            metrics: 要比较的指标列表
            
        Returns:
            比较结果 DataFrame
        """
        if metrics is None:
            metrics = self.metric_names
        
        data = []
        for run_id in run_ids:
            run = self._runs.get(run_id)
            if run is None:
                continue
            
            row = {"run_id": run_id, "name": run.name}
            row.update(run.parameters)
            
            for metric in metrics:
                result = run.get_metric(metric)
                if result and isinstance(result.value, (int, float)):
                    row[metric] = result.value
            
            data.append(row)
        
        return pd.DataFrame(data)
    
    def aggregate_metrics(
        self,
        metric: str,
        aggregation: AggregationType = AggregationType.MEAN,
    ) -> float:
        """
        聚合指标
        
        Args:
            metric: 指标名称
            aggregation: 聚合方式
            
        Returns:
            聚合结果
        """
        values = []
        for run in self._runs.values():
            result = run.get_metric(metric)
            if result and isinstance(result.value, (int, float)):
                values.append(result.value)
        
        if not values:
            return float('nan')
        
        arr = np.array(values)
        
        if aggregation == AggregationType.MEAN:
            return float(np.mean(arr))
        elif aggregation == AggregationType.MEDIAN:
            return float(np.median(arr))
        elif aggregation == AggregationType.SUM:
            return float(np.sum(arr))
        elif aggregation == AggregationType.MIN:
            return float(np.min(arr))
        elif aggregation == AggregationType.MAX:
            return float(np.max(arr))
        elif aggregation == AggregationType.STD:
            return float(np.std(arr))
        elif aggregation == AggregationType.VAR:
            return float(np.var(arr))
        elif aggregation == AggregationType.COUNT:
            return float(len(arr))
        else:
            return float('nan')
    
    def get_metric_statistics(self, metric: str) -> Dict[str, float]:
        """
        获取指标统计信息
        
        Args:
            metric: 指标名称
            
        Returns:
            统计信息字典
        """
        return {
            "mean": self.aggregate_metrics(metric, AggregationType.MEAN),
            "std": self.aggregate_metrics(metric, AggregationType.STD),
            "min": self.aggregate_metrics(metric, AggregationType.MIN),
            "max": self.aggregate_metrics(metric, AggregationType.MAX),
            "median": self.aggregate_metrics(metric, AggregationType.MEDIAN),
            "count": self.aggregate_metrics(metric, AggregationType.COUNT),
        }
    
    def filter_runs(
        self,
        condition: Optional[callable] = None,
        tags: Optional[List[str]] = None,
        status: Optional[str] = None,
    ) -> List[ExperimentRun]:
        """
        过滤运行
        
        Args:
            condition: 过滤条件函数
            tags: 标签过滤
            status: 状态过滤
            
        Returns:
            符合条件的运行列表
        """
        filtered = []
        
        for run in self._runs.values():
            # 状态过滤
            if status and run.status != status:
                continue
            
            # 标签过滤
            if tags and not any(tag in run.tags for tag in tags):
                continue
            
            # 自定义条件
            if condition and not condition(run):
                continue
            
            filtered.append(run)
        
        return filtered
    
    def to_dataframe(self) -> pd.DataFrame:
        """
        转换为 DataFrame
        
        Returns:
            包含所有运行和指标的 DataFrame
        """
        data = []
        
        for run in self._runs.values():
            row = {
                "run_id": run.run_id,
                "name": run.name,
                "status": run.status,
                "start_time": run.start_time,
                "duration": run.duration,
            }
            
            # 添加参数
            for key, value in run.parameters.items():
                row[f"param_{key}"] = value
            
            # 添加标量指标
            for name, result in run.metrics.items():
                if isinstance(result.value, (int, float)):
                    row[f"metric_{name}"] = result.value
            
            data.append(row)
        
        return pd.DataFrame(data)

