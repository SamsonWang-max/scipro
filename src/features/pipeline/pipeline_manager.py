"""
流水线管理
Pipeline Manager

管理流水线的保存、加载和模板
"""

import json
from pathlib import Path
from typing import Optional, List, Dict, Any

from .pipeline_model import Pipeline

from src.utils.logger import get_logger

logger = get_logger(__name__)


class PipelineManager:
    """流水线管理器"""
    
    def __init__(self, pipeline_dir: Optional[Path] = None):
        """
        初始化流水线管理器
        
        Args:
            pipeline_dir: 流水线目录
        """
        if pipeline_dir is None:
            pipeline_dir = Path.home() / ".scivis" / "pipelines"
        
        self._pipeline_dir = Path(pipeline_dir)
        self._pipeline_dir.mkdir(parents=True, exist_ok=True)
        
        self._templates_dir = self._pipeline_dir / "templates"
        self._templates_dir.mkdir(exist_ok=True)
        
        self._history_dir = self._pipeline_dir / "history"
        self._history_dir.mkdir(exist_ok=True)
    
    def save_pipeline(self, pipeline: Pipeline, file_path: Optional[Path] = None) -> bool:
        """
        保存流水线
        
        Args:
            pipeline: 流水线对象
            file_path: 文件路径（None 表示使用默认路径）
            
        Returns:
            是否成功
        """
        try:
            if file_path is None:
                file_path = self._pipeline_dir / f"{pipeline.name}.json"
            
            file_path = Path(file_path)
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 转换为字典
            data = pipeline.to_dict()
            
            # 保存为 JSON
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"流水线已保存: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"保存流水线失败: {e}")
            return False
    
    def load_pipeline(self, file_path: Path) -> Optional[Pipeline]:
        """
        加载流水线
        
        Args:
            file_path: 文件路径
            
        Returns:
            流水线对象（失败返回 None）
        """
        try:
            file_path = Path(file_path)
            
            if not file_path.exists():
                logger.error(f"流水线文件不存在: {file_path}")
                return None
            
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            pipeline = Pipeline.from_dict(data)
            logger.info(f"流水线已加载: {file_path}")
            return pipeline
            
        except Exception as e:
            logger.error(f"加载流水线失败: {e}")
            return None
    
    def save_template(self, pipeline: Pipeline, template_name: str) -> bool:
        """
        保存为模板
        
        Args:
            pipeline: 流水线对象
            template_name: 模板名称
            
        Returns:
            是否成功
        """
        template_path = self._templates_dir / f"{template_name}.json"
        return self.save_pipeline(pipeline, template_path)
    
    def load_template(self, template_name: str) -> Optional[Pipeline]:
        """
        加载模板
        
        Args:
            template_name: 模板名称
            
        Returns:
            流水线对象
        """
        template_path = self._templates_dir / f"{template_name}.json"
        return self.load_pipeline(template_path)
    
    def list_pipelines(self) -> List[Path]:
        """
        列出所有流水线
        
        Returns:
            流水线文件路径列表
        """
        return sorted(self._pipeline_dir.glob("*.json"))
    
    def list_templates(self) -> List[str]:
        """
        列出所有模板
        
        Returns:
            模板名称列表
        """
        return [f.stem for f in self._templates_dir.glob("*.json")]
    
    def delete_pipeline(self, file_path: Path) -> bool:
        """
        删除流水线
        
        Args:
            file_path: 文件路径
            
        Returns:
            是否成功
        """
        try:
            file_path = Path(file_path)
            if file_path.exists():
                file_path.unlink()
                logger.info(f"流水线已删除: {file_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"删除流水线失败: {e}")
            return False
    
    def save_execution_history(self, pipeline: Pipeline, execution_info: Dict[str, Any]) -> bool:
        """
        保存执行历史
        
        Args:
            pipeline: 流水线对象
            execution_info: 执行信息
            
        Returns:
            是否成功
        """
        try:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            history_file = self._history_dir / f"{pipeline.name}_{timestamp}.json"
            
            history_data = {
                "pipeline": pipeline.to_dict(),
                "execution_info": execution_info,
                "timestamp": datetime.now().isoformat(),
            }
            
            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(history_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"执行历史已保存: {history_file}")
            return True
            
        except Exception as e:
            logger.error(f"保存执行历史失败: {e}")
            return False
    
    def get_execution_history(self, pipeline_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        获取执行历史
        
        Args:
            pipeline_name: 流水线名称（None 表示获取所有）
            
        Returns:
            执行历史列表
        """
        history_files = self._history_dir.glob("*.json")
        
        if pipeline_name:
            history_files = [f for f in history_files if f.stem.startswith(pipeline_name)]
        
        history_list = []
        for history_file in sorted(history_files, key=lambda p: p.stat().st_mtime, reverse=True):
            try:
                with open(history_file, 'r', encoding='utf-8') as f:
                    history_data = json.load(f)
                history_list.append(history_data)
            except Exception:
                continue
        
        return history_list

