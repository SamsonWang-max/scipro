"""
格式转换脚本
"""

FORMAT_CONVERSION = """
# 格式转换脚本
# 批量转换数据格式

from pathlib import Path

# 配置
input_dir = Path("{input_dir}")
output_dir = Path("{output_dir}")
input_format = "{input_format}"  # csv, json, excel
output_format = "{output_format}"  # csv, json, excel

output_dir.mkdir(parents=True, exist_ok=True)

import pandas as pd

# 处理每个文件
converted_count = 0
for file_path in input_dir.glob(f"*.{input_format}"):
    try:
        # 读取数据
        if input_format == 'csv':
            df = pd.read_csv(file_path)
        elif input_format == 'json':
            df = pd.read_json(file_path)
        elif input_format == 'excel':
            df = pd.read_excel(file_path)
        else:
            print(f"不支持的输入格式: {input_format}")
            continue
        
        # 输出文件路径
        output_path = output_dir / file_path.with_suffix(f'.{output_format}').name
        
        # 保存数据
        if output_format == 'csv':
            df.to_csv(output_path, index=False)
        elif output_format == 'json':
            df.to_json(output_path, orient='records', indent=2)
        elif output_format == 'excel':
            df.to_excel(output_path, index=False)
        else:
            print(f"不支持的输出格式: {output_format}")
            continue
        
        converted_count += 1
        print(f"已转换: {file_path.name} -> {output_path.name}")
        
    except Exception as e:
        print(f"转换失败 {file_path.name}: {e}")

print(f"\\n转换完成，共转换 {converted_count} 个文件")
"""

