"""
批处理流水线系统模块
Pipeline System Module

提供批量数据处理流水线功能
"""

from .pipeline_model import Pipeline, PipelineNode, PipelineEdge, NodeType
from .pipeline_executor import PipelineExecutor
from .pipeline_manager import PipelineManager
from .pipeline_params import PipelineParams, ParameterDefinition
from .pipeline_editor import PipelineEditorWidget

__all__ = [
    "Pipeline",
    "PipelineNode",
    "PipelineEdge",
    "NodeType",
    "PipelineExecutor",
    "PipelineManager",
    "PipelineParams",
    "ParameterDefinition",
    "PipelineEditorWidget",
]

