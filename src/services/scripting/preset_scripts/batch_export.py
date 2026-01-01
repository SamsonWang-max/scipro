"""
批量导出脚本
"""

BATCH_EXPORT = """
# 批量导出脚本
# 将当前项目中的所有图表导出为指定格式

from pathlib import Path

# 配置
output_dir = Path("{output_dir}")
export_format = "{format}"  # pdf, png, svg
width = {width}
height = {height}
dpi = {dpi}

output_dir.mkdir(parents=True, exist_ok=True)

# 获取所有图表元素
elements = canvas_api.list_elements()
chart_elements = [e for e in elements if e.get('type') == 'chart']

print(f"找到 {len(chart_elements)} 个图表")

# 导出每个图表
for i, element in enumerate(chart_elements):
    element_id = element['id']
    output_path = output_dir / f"chart_{i+1:03d}.{export_format}"
    
    try:
        if export_format == 'pdf':
            export_api.export_pdf(output_path, width=width, height=height, dpi=dpi)
        elif export_format == 'png':
            export_api.export_png(output_path, width=width, height=height, dpi=dpi)
        elif export_format == 'svg':
            export_api.export_svg(output_path, width=width, height=height)
        
        print(f"已导出: {output_path}")
        
    except Exception as e:
        print(f"导出失败 {element_id}: {e}")

print("\\n批量导出完成")
"""

