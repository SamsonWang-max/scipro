"""
导入管理器
Import Manager

管理异步导入、进度显示和错误处理
"""

from typing import List, Dict, Optional, Any
from pathlib import Path
from PyQt6.QtCore import QObject, pyqtSignal, QThread, QMutex
from PyQt6.QtWidgets import QApplication
import json

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ImportWorker(QThread):
    """导入工作线程"""
    
    progress_updated = pyqtSignal(int, str)  # progress, message
    finished = pyqtSignal(list)  # results
    error_occurred = pyqtSignal(str)  # error message
    
    def __init__(self, file_paths: List[Path], config: Dict[str, Any]):
        """初始化导入工作线程"""
        super().__init__()
        self._file_paths = file_paths
        self._config = config
        self._cancelled = False
    
    def run(self) -> None:
        """运行导入"""
        results = []
        total = len(self._file_paths)
        
        try:
            for i, file_path in enumerate(self._file_paths):
                if self._cancelled:
                    break
                
                # 更新进度
                progress = int((i / total) * 100)
                self.progress_updated.emit(progress, f"正在导入: {file_path.name}")
                
                # 根据文件类型导入
                result = self._import_file(file_path, self._config)
                if result:
                    results.append(result)
                
                # 处理事件，保持界面响应
                QApplication.processEvents()
            
            self.progress_updated.emit(100, "导入完成")
            self.finished.emit(results)
            
        except Exception as e:
            logger.error(f"导入失败: {e}")
            self.error_occurred.emit(str(e))
    
    def _import_file(self, file_path: Path, config: Dict[str, Any]) -> Optional[Any]:
        """导入单个文件"""
        try:
            file_type = config.get("type", "auto")
            
            if file_type == "image":
                return self._import_image(file_path, config)
            elif file_type == "table":
                return self._import_table(file_path, config)
            elif file_type == "experiment":
                return self._import_experiment(file_path, config)
            elif file_type == "medical":
                return self._import_medical(file_path, config)
            else:
                # 自动检测
                return self._auto_import(file_path, config)
                
        except Exception as e:
            logger.error(f"导入文件失败: {file_path}, {e}")
            return None
    
    def _import_image(self, file_path: Path, config: Dict) -> Optional[Any]:
        """导入图像"""
        from PIL import Image
        import numpy as np
        
        try:
            img = Image.open(file_path)
            img_array = np.array(img)
            
            # 应用预处理
            if config.get("preprocess", {}).get("normalize"):
                img_array = img_array.astype(np.float32) / 255.0
            
            # TODO: 创建 ImageData 对象
            return {
                "type": "image",
                "path": str(file_path),
                "data": img_array,
                "metadata": {
                    "size": img.size,
                    "mode": img.mode,
                }
            }
        except Exception as e:
            logger.error(f"导入图像失败: {file_path}, {e}")
            return None
    
    def _import_table(self, file_path: Path, config: Dict) -> Optional[Any]:
        """导入表格"""
        import pandas as pd
        
        try:
            delimiter = config.get("delimiter", ",")
            encoding = config.get("encoding", "utf-8")
            header = 0 if config.get("header", True) else None
            
            df = pd.read_csv(file_path, delimiter=delimiter, encoding=encoding, header=header)
            
            # TODO: 创建 TableData 对象
            return {
                "type": "table",
                "path": str(file_path),
                "data": df,
            }
        except Exception as e:
            logger.error(f"导入表格失败: {file_path}, {e}")
            return None
    
    def _import_experiment(self, file_path: Path, config: Dict) -> Optional[Any]:
        """导入实验数据"""
        # TODO: 实现 TensorBoard 日志解析
        return None
    
    def _import_medical(self, file_path: Path, config: Dict) -> Optional[Any]:
        """导入医学影像"""
        # TODO: 实现 DICOM/NIfTI 导入
        return None
    
    def _auto_import(self, file_path: Path, config: Dict) -> Optional[Any]:
        """自动检测并导入"""
        ext = file_path.suffix.lower()
        
        if ext in ['.png', '.jpg', '.jpeg', '.tiff', '.tif', '.bmp']:
            return self._import_image(file_path, config)
        elif ext in ['.csv', '.tsv']:
            return self._import_table(file_path, config)
        else:
            logger.warning(f"未知的文件类型: {ext}")
            return None
    
    def cancel(self) -> None:
        """取消导入"""
        self._cancelled = True


class ImportManager(QObject):
    """导入管理器"""
    
    # 信号
    progress_updated = pyqtSignal(int, str)  # progress, message
    finished = pyqtSignal(list)  # results
    error_occurred = pyqtSignal(str)  # error message
    
    def __init__(self, parent=None):
        """初始化导入管理器"""
        super().__init__(parent)
        self._worker: Optional[ImportWorker] = None
        self._import_history: List[Dict] = []
        self._mutex = QMutex()
        
        # 加载导入历史
        self._load_history()
    
    def start_import(self, file_paths: List[Path], config: Dict[str, Any]) -> None:
        """
        开始导入
        
        Args:
            file_paths: 文件路径列表
            config: 导入配置
        """
        # 停止之前的导入
        if self._worker and self._worker.isRunning():
            self._worker.cancel()
            self._worker.wait()
        
        # 创建新的工作线程
        self._worker = ImportWorker(file_paths, config)
        self._worker.progress_updated.connect(self.progress_updated.emit)
        self._worker.finished.connect(self.finished.emit)
        self._worker.error_occurred.connect(self.error_occurred.emit)
        
        # 启动导入
        self._worker.start()
    
    def cancel_import(self) -> None:
        """取消导入"""
        if self._worker and self._worker.isRunning():
            self._worker.cancel()
            self._worker.wait()
    
    def save_import_history(self, file_paths: List[Path]) -> None:
        """保存导入历史"""
        self._mutex.lock()
        try:
            from datetime import datetime
            history_entry = {
                "files": [str(p) for p in file_paths],
                "timestamp": datetime.now().isoformat(),
            }
            self._import_history.insert(0, history_entry)
            
            # 限制历史记录数量
            if len(self._import_history) > 50:
                self._import_history = self._import_history[:50]
            
            # 保存到文件
            self._save_history()
        finally:
            self._mutex.unlock()
    
    def get_import_history(self) -> List[Dict]:
        """获取导入历史"""
        return self._import_history.copy()
    
    def _load_history(self) -> None:
        """加载导入历史"""
        try:
            history_file = Path.home() / ".scivis" / "import_history.json"
            if history_file.exists():
                with open(history_file, 'r', encoding='utf-8') as f:
                    self._import_history = json.load(f)
        except Exception as e:
            logger.warning(f"加载导入历史失败: {e}")
            self._import_history = []
    
    def _save_history(self) -> None:
        """保存导入历史"""
        try:
            history_file = Path.home() / ".scivis" / "import_history.json"
            history_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(self._import_history, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"保存导入历史失败: {e}")

