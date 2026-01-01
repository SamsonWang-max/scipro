"""
数据聚合脚本
"""

DATA_AGGREGATION = """
# 数据聚合脚本
# 对多个数据文件进行聚合分析

from pathlib import Path
import pandas as pd
import numpy as np

# 配置
input_dir = Path("{input_dir}")
output_file = Path("{output_file}")
aggregation_method = "{method}"  # mean, sum, max, min, std

# 读取所有数据文件
dataframes = []
for file_path in input_dir.glob("*.csv"):
    try:
        df = pd.read_csv(file_path)
        dataframes.append(df)
        print(f"已加载: {file_path.name}")
    except Exception as e:
        print(f"加载失败 {file_path.name}: {e}")

if not dataframes:
    print("未找到数据文件")
    exit()

# 确保所有数据框具有相同的列
common_columns = set(dataframes[0].columns)
for df in dataframes[1:]:
    common_columns = common_columns.intersection(set(df.columns))

# 筛选共同列
dataframes = [df[list(common_columns)] for df in dataframes]

# 合并数据
combined_df = pd.concat(dataframes, ignore_index=True)

# 聚合
if aggregation_method == 'mean':
    result = combined_df.groupby('{group_by}').mean() if '{group_by}' else combined_df.mean()
elif aggregation_method == 'sum':
    result = combined_df.groupby('{group_by}').sum() if '{group_by}' else combined_df.sum()
elif aggregation_method == 'max':
    result = combined_df.groupby('{group_by}').max() if '{group_by}' else combined_df.max()
elif aggregation_method == 'min':
    result = combined_df.groupby('{group_by}').min() if '{group_by}' else combined_df.min()
elif aggregation_method == 'std':
    result = combined_df.groupby('{group_by}').std() if '{group_by}' else combined_df.std()
else:
    result = combined_df

# 保存结果
result.to_csv(output_file)
print(f"\\n聚合结果已保存: {output_file}")
"""

