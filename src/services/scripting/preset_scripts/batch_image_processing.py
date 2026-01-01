"""
批量图像处理脚本
"""

BATCH_IMAGE_PROCESSING = """
# 批量图像处理脚本
# 对指定目录下的所有图像进行相同的处理操作

import os
from pathlib import Path
from PIL import Image
import numpy as np

# 配置
input_dir = Path("{input_dir}")
output_dir = Path("{output_dir}")
output_dir.mkdir(parents=True, exist_ok=True)

# 处理参数
resize_width = {resize_width}
resize_height = {resize_height}
apply_filter = {apply_filter}

# 支持的图像格式
image_extensions = ['.png', '.jpg', '.jpeg', '.tiff', '.bmp']

# 处理每个图像
processed_count = 0
for img_file in input_dir.iterdir():
    if img_file.suffix.lower() not in image_extensions:
        continue
    
    try:
        # 加载图像
        img = Image.open(img_file)
        
        # 调整大小
        if resize_width and resize_height:
            img = img.resize((resize_width, resize_height), Image.Resampling.LANCZOS)
        
        # 应用滤镜
        if apply_filter == 'grayscale':
            img = img.convert('L')
        elif apply_filter == 'sepia':
            # TODO: 实现棕褐色滤镜
            pass
        
        # 保存
        output_path = output_dir / img_file.name
        img.save(output_path)
        
        processed_count += 1
        print(f"已处理: {img_file.name} -> {output_path}")
        
    except Exception as e:
        print(f"处理失败 {img_file.name}: {e}")

print(f"\\n处理完成，共处理 {processed_count} 个文件")
"""

