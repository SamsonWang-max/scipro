"""
批量图表生成脚本
"""

BATCH_CHART_GENERATION = """
# 批量图表生成脚本
# 基于数据自动生成多个图表

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# 配置
data_file = Path("{data_file}")
output_dir = Path("{output_dir}")
chart_type = "{chart_type}"  # line, bar, scatter

output_dir.mkdir(parents=True, exist_ok=True)

# 加载数据
df = pd.read_csv(data_file)
print(f"已加载数据: {len(df)} 行, {len(df.columns)} 列")

# 获取数值列
numeric_columns = df.select_dtypes(include=['number']).columns.tolist()
print(f"数值列: {numeric_columns}")

# 为每对数值列生成图表
chart_count = 0
for i, col_x in enumerate(numeric_columns):
    for col_y in numeric_columns[i+1:]:
        try:
            # 生成图表配置
            config = {{
                'type': chart_type,
                'x': col_x,
                'y': col_y,
                'title': f'{{col_x}} vs {{col_y}}',
            }}
            
            # 添加到画布
            chart_id = canvas_api.add_chart(config, x=chart_count % 3 * 400, y=(chart_count // 3) * 300)
            
            # 导出
            output_path = output_dir / f"chart_{{chart_count+1:03d}}.png"
            export_api.export_png(output_path, width=400, height=300, dpi=300)
            
            chart_count += 1
            print(f"已生成图表: {{output_path}}")
            
        except Exception as e:
            print(f"生成图表失败 {{col_x}} vs {{col_y}}: {{e}}")

print(f"\\n批量图表生成完成，共生成 {{chart_count}} 个图表")
"""

