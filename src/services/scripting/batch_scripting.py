"""
批处理脚本
Batch Scripting

支持批量执行和参数化脚本
"""

from typing import List, Dict, Any, Optional, Callable
from pathlib import Path
from PyQt6.QtCore import QObject, pyqtSignal

from .script_engine import ScriptEngine
from src.utils.logger import get_logger

logger = get_logger(__name__)


class BatchScripting(QObject):
    """批处理脚本"""
    
    # 信号
    progress_updated = pyqtSignal(int, int)  # current, total
    item_finished = pyqtSignal(int, Any)  # index, result
    batch_finished = pyqtSignal(list)  # results
    error_occurred = pyqtSignal(int, str)  # index, error
    
    def __init__(self, script_engine: ScriptEngine, parent=None):
        """
        初始化批处理脚本
        
        Args:
            script_engine: 脚本引擎
            parent: 父对象
        """
        super().__init__(parent)
        self._script_engine = script_engine
        self._templates: Dict[str, str] = {}
        self._load_templates()
    
    def _load_templates(self) -> None:
        """加载脚本模板"""
        self._templates = {
            "批量图像处理": """
# 批量处理图像
import os
from pathlib import Path

input_dir = Path("{input_dir}")
output_dir = Path("{output_dir}")

for img_file in input_dir.glob("*.png"):
    # 处理逻辑
    print(f"处理: {img_file}")
    # TODO: 实际处理代码
""",
            "批量导出": """
# 批量导出
for item in {items}:
    export_api.export_pdf(Path(item["output"]), width=6.0, height=4.5)
    print(f"已导出: {item['output']}")
""",
            "格式转换": """
# 格式转换
input_format = "{input_format}"
output_format = "{output_format}"

for file in Path("{input_dir}").glob(f"*.{input_format}"):
    output_file = file.with_suffix(f".{output_format}")
    # TODO: 转换逻辑
    print(f"转换: {file} -> {output_file}")
""",
        }
    
    def get_template(self, name: str) -> Optional[str]:
        """
        获取模板
        
        Args:
            name: 模板名称
            
        Returns:
            模板代码
        """
        return self._templates.get(name)
    
    def get_templates(self) -> List[str]:
        """获取所有模板名称"""
        return list(self._templates.keys())
    
    def execute_template(
        self,
        template_name: str,
        parameters: Dict[str, Any],
        callback: Optional[Callable[[Any, Optional[Exception]], None]] = None
    ) -> None:
        """
        执行模板脚本
        
        Args:
            template_name: 模板名称
            parameters: 参数字典
            callback: 完成回调
        """
        template = self.get_template(template_name)
        if not template:
            raise ValueError(f"模板不存在: {template_name}")
        
        # 替换参数
        code = template.format(**parameters)
        
        # 执行
        if callback:
            self._script_engine.execute_async(code, callback)
        else:
            self._script_engine.execute_async(code)
    
    def execute_batch(
        self,
        script_template: str,
        items: List[Dict[str, Any]],
        progress_callback: Optional[Callable[[int, int], None]] = None
    ) -> List[Any]:
        """
        批量执行脚本
        
        Args:
            script_template: 脚本模板（支持 {item} 变量）
            items: 数据项列表
            progress_callback: 进度回调 (current, total)
            
        Returns:
            结果列表
        """
        results = []
        total = len(items)
        
        for i, item in enumerate(items):
            try:
                # 替换模板变量
                code = script_template.format(item=item, index=i)
                
                # 同步执行
                result = self._script_engine.execute(code)
                results.append(result)
                
                # 更新进度
                if progress_callback:
                    progress_callback(i + 1, total)
                else:
                    self.progress_updated.emit(i + 1, total)
                
                self.item_finished.emit(i, result)
                
            except Exception as e:
                error_msg = str(e)
                logger.error(f"批量执行项 {i} 失败: {error_msg}")
                results.append(None)
                self.error_occurred.emit(i, error_msg)
        
        self.batch_finished.emit(results)
        return results
    
    def execute_with_loop(
        self,
        script_code: str,
        loop_variable: str,
        loop_values: List[Any],
        progress_callback: Optional[Callable[[int, int], None]] = None
    ) -> List[Any]:
        """
        循环执行脚本
        
        Args:
            script_code: 脚本代码
            loop_variable: 循环变量名
            loop_values: 循环值列表
            progress_callback: 进度回调
            
        Returns:
            结果列表
        """
        results = []
        total = len(loop_values)
        
        # 构建循环代码
        loop_code = f"""
results = []
for {loop_variable} in {loop_values}:
    {script_code}
    results.append(_result if '_result' in locals() else None)
results
"""
        
        # 执行并收集结果
        try:
            result = self._script_engine.execute(loop_code)
            if isinstance(result, list):
                results = result
            
            # 更新进度
            if progress_callback:
                progress_callback(total, total)
            else:
                self.progress_updated.emit(total, total)
            
            self.batch_finished.emit(results)
            
        except Exception as e:
            logger.error(f"循环执行失败: {e}")
            self.error_occurred.emit(-1, str(e))
        
        return results

