"""批量导出流水线"""
from ..pipeline_model import Pipeline, PipelineNode, PipelineEdge, NodeType


def create_batch_export_pipeline() -> Pipeline:
    """
    创建批量图像导出流水线
    
    Returns:
        流水线对象
    """
    pipeline = Pipeline(name="Batch Image Export")
    
    # 输入节点
    input_node = PipelineNode(
        name="Input",
        node_type=NodeType.FILE_INPUT,
        config={"folder_path": "input", "pattern": "*.png"},
    )
    input_id = pipeline.add_node(input_node)
    
    # 处理节点（可选）
    process_node = PipelineNode(
        name="Resize",
        node_type=NodeType.IMAGE_PROCESS,
        config={"operation": "resize", "width": 1024, "height": 1024},
    )
    process_id = pipeline.add_node(process_node)
    
    # 导出节点
    export_node = PipelineNode(
        name="Export",
        node_type=NodeType.EXPORT,
        config={
            "output_path": "output",
            "format": "png",
            "naming_pattern": "{index:03d}",
        },
    )
    export_id = pipeline.add_node(export_node)
    
    # 创建连接
    pipeline.add_edge(PipelineEdge(source_id=input_id, target_id=process_id))
    pipeline.add_edge(PipelineEdge(source_id=process_id, target_id=export_id))
    
    return pipeline


def create_metrics_curve_pipeline() -> Pipeline:
    """
    创建指标曲线批量生成流水线
    
    Returns:
        流水线对象
    """
    pipeline = Pipeline(name="Metrics Curves")
    
    # 输入节点（实验数据）
    input_node = PipelineNode(
        name="Experiment Data",
        node_type=NodeType.DATA_INPUT,
        config={"data_id": "experiments"},
    )
    input_id = pipeline.add_node(input_node)
    
    # 过滤节点
    filter_node = PipelineNode(
        name="Filter",
        node_type=NodeType.FILTER,
        config={"condition": "all"},
    )
    filter_id = pipeline.add_node(filter_node)
    
    # 图表渲染节点
    chart_node = PipelineNode(
        name="Render Chart",
        node_type=NodeType.CHART_RENDER,
        config={"chart_type": "line"},
    )
    chart_id = pipeline.add_node(chart_node)
    
    # 导出节点
    export_node = PipelineNode(
        name="Export",
        node_type=NodeType.EXPORT,
        config={"output_path": "curves", "format": "png"},
    )
    export_id = pipeline.add_node(export_node)
    
    # 创建连接
    pipeline.add_edge(PipelineEdge(source_id=input_id, target_id=filter_id))
    pipeline.add_edge(PipelineEdge(source_id=filter_id, target_id=chart_id))
    pipeline.add_edge(PipelineEdge(source_id=chart_id, target_id=export_id))
    
    return pipeline

