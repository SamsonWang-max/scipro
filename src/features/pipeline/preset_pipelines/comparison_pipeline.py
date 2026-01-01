"""对比流水线"""
from ..pipeline_model import Pipeline, PipelineNode, PipelineEdge, NodeType


def create_comparison_pipeline() -> Pipeline:
    """
    创建图像对比网格生成流水线
    
    Returns:
        流水线对象
    """
    pipeline = Pipeline(name="Image Comparison Grid")
    
    # 输入节点
    input_node = PipelineNode(
        name="Input Images",
        node_type=NodeType.FILE_INPUT,
        config={"folder_path": "", "pattern": "*.png"},
    )
    input_id = pipeline.add_node(input_node)
    
    # 处理节点（可选）
    process_node = PipelineNode(
        name="Process",
        node_type=NodeType.IMAGE_PROCESS,
        config={"operation": "resize", "width": 256, "height": 256},
    )
    process_id = pipeline.add_node(process_node)
    
    # 布局节点
    layout_node = PipelineNode(
        name="Layout",
        node_type=NodeType.LAYOUT,
        config={"layout_type": "grid", "rows": 2, "cols": 3},
    )
    layout_id = pipeline.add_node(layout_node)
    
    # 导出节点
    export_node = PipelineNode(
        name="Export",
        node_type=NodeType.EXPORT,
        config={"output_path": "output", "format": "png"},
    )
    export_id = pipeline.add_node(export_node)
    
    # 创建连接
    pipeline.add_edge(PipelineEdge(source_id=input_id, target_id=process_id))
    pipeline.add_edge(PipelineEdge(source_id=process_id, target_id=layout_id))
    pipeline.add_edge(PipelineEdge(source_id=layout_id, target_id=export_id))
    
    return pipeline


def create_method_comparison_pipeline() -> Pipeline:
    """
    创建多方法结果对比流水线
    
    Returns:
        流水线对象
    """
    pipeline = Pipeline(name="Method Comparison")
    
    # 多个输入节点（不同方法的结果）
    input_nodes = []
    for i in range(3):
        input_node = PipelineNode(
            name=f"Method {i+1}",
            node_type=NodeType.FILE_INPUT,
            config={"folder_path": f"method_{i+1}"},
        )
        input_nodes.append(pipeline.add_node(input_node))
    
    # 布局节点（合并）
    layout_node = PipelineNode(
        name="Merge",
        node_type=NodeType.LAYOUT,
        config={"layout_type": "horizontal"},
    )
    layout_id = pipeline.add_node(layout_node)
    
    # 连接所有输入到布局
    for input_id in input_nodes:
        pipeline.add_edge(PipelineEdge(source_id=input_id, target_id=layout_id))
    
    # 导出
    export_node = PipelineNode(
        name="Export",
        node_type=NodeType.EXPORT,
        config={"output_path": "comparison", "format": "png"},
    )
    export_id = pipeline.add_node(export_node)
    pipeline.add_edge(PipelineEdge(source_id=layout_id, target_id=export_id))
    
    return pipeline

