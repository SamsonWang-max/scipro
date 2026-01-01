"""
宏录制与回放
Macro Recorder

录制操作并生成 Python 代码
"""

from typing import List, Dict, Any, Optional, Callable
from PyQt6.QtCore import QObject, pyqtSignal

from .script_engine import ScriptEngine
from src.utils.logger import get_logger

logger = get_logger(__name__)


class MacroRecorder(QObject):
    """宏录制器"""
    
    # 信号
    action_recorded = pyqtSignal(str)  # 操作代码
    recording_started = pyqtSignal()
    recording_stopped = pyqtSignal()
    
    def __init__(self, script_engine: ScriptEngine, parent=None):
        """
        初始化宏录制器
        
        Args:
            script_engine: 脚本引擎
            parent: 父对象
        """
        super().__init__(parent)
        self._script_engine = script_engine
        self._is_recording = False
        self._recorded_actions: List[Dict[str, Any]] = []
        self._code_generator = MacroCodeGenerator()
    
    def start_recording(self) -> None:
        """开始录制"""
        self._is_recording = True
        self._recorded_actions.clear()
        self.recording_started.emit()
        logger.info("开始录制宏")
    
    def stop_recording(self) -> None:
        """停止录制"""
        self._is_recording = False
        self.recording_stopped.emit()
        logger.info("停止录制宏")
    
    def is_recording(self) -> bool:
        """是否正在录制"""
        return self._is_recording
    
    def record_action(
        self,
        action_type: str,
        parameters: Dict[str, Any]
    ) -> None:
        """
        录制操作
        
        Args:
            action_type: 操作类型
            parameters: 参数字典
        """
        if not self._is_recording:
            return
        
        action = {
            "type": action_type,
            "parameters": parameters,
        }
        self._recorded_actions.append(action)
        
        # 生成代码
        code = self._code_generator.generate_action_code(action_type, parameters)
        if code:
            self.action_recorded.emit(code)
    
    def get_recorded_code(self) -> str:
        """
        获取录制的代码
        
        Returns:
            Python 代码
        """
        return self._code_generator.generate_macro_code(self._recorded_actions)
    
    def clear_recording(self) -> None:
        """清空录制"""
        self._recorded_actions.clear()
    
    def save_macro(self, file_path: str, macro_name: str = "macro") -> bool:
        """
        保存宏
        
        Args:
            file_path: 文件路径
            macro_name: 宏名称
            
        Returns:
            是否成功
        """
        try:
            code = self.get_recorded_code()
            
            # 添加函数定义
            full_code = f"""def {macro_name}():
    {code.replace(chr(10), chr(10) + '    ')}

# 执行宏
{macro_name}()
"""
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(full_code)
            
            logger.info(f"宏已保存: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"保存宏失败: {e}")
            return False
    
    def replay_macro(self, code: Optional[str] = None) -> None:
        """
        回放宏
        
        Args:
            code: 代码（None 表示使用录制的代码）
        """
        if code is None:
            code = self.get_recorded_code()
        
        if code and self._script_engine:
            self._script_engine.execute_async(code)


class MacroCodeGenerator:
    """宏代码生成器"""
    
    def __init__(self):
        """初始化代码生成器"""
        self._action_templates = {
            "load_data": "data = data_api.load_data(Path('{file_path}'))",
            "add_image": "canvas_api.add_image(Path('{image_path}'), x={x}, y={y})",
            "add_chart": "canvas_api.add_chart({config}, x={x}, y={y})",
            "add_text": "canvas_api.add_text('{text}', x={x}, y={y})",
            "set_position": "canvas_api.set_position('{element_id}', x={x}, y={y})",
            "set_size": "canvas_api.set_size('{element_id}', width={width}, height={height})",
            "export_pdf": "export_api.export_pdf(Path('{output_path}'), width={width}, height={height})",
            "export_png": "export_api.export_png(Path('{output_path}'), dpi={dpi})",
        }
    
    def generate_action_code(self, action_type: str, parameters: Dict[str, Any]) -> str:
        """
        生成操作代码
        
        Args:
            action_type: 操作类型
            parameters: 参数字典
            
        Returns:
            Python 代码
        """
        template = self._action_templates.get(action_type)
        if not template:
            return f"# 未知操作: {action_type}"
        
        try:
            return template.format(**parameters)
        except KeyError as e:
            logger.warning(f"生成代码时缺少参数 {e}")
            return f"# 错误: 缺少参数 {e}"
    
    def generate_macro_code(self, actions: List[Dict[str, Any]]) -> str:
        """
        生成宏代码
        
        Args:
            actions: 操作列表
            
        Returns:
            完整的 Python 代码
        """
        code_lines = []
        
        for action in actions:
            code = self.generate_action_code(action["type"], action["parameters"])
            code_lines.append(code)
        
        return "\n".join(code_lines)

