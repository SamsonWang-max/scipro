"""
批处理器
Batch Image Processor

提供批量图像处理流水线、多线程/多进程支持。
"""

import threading
import time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
from dataclasses import dataclass, field
from enum import Enum, auto
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

import numpy as np

from .base import OperationHistory, OperationMode


class ProcessingStatus(Enum):
    """处理状态"""
    PENDING = auto()
    PROCESSING = auto()
    COMPLETED = auto()
    FAILED = auto()
    CANCELLED = auto()


@dataclass
class ProcessingTask:
    """处理任务"""
    task_id: str
    input_path: Union[str, Path]
    output_path: Optional[Union[str, Path]] = None
    operations: List[Dict[str, Any]] = field(default_factory=list)
    status: ProcessingStatus = ProcessingStatus.PENDING
    error: Optional[str] = None
    progress: float = 0.0
    result: Optional[np.ndarray] = None


class BatchImageProcessor:
    """
    批处理器
    
    支持批量图像处理、多线程/多进程、进度回调、中断与恢复。
    """
    
    def __init__(
        self,
        max_workers: int = 4,
        use_multiprocessing: bool = False,
        save_history: bool = True,
    ):
        """
        初始化批处理器
        
        Args:
            max_workers: 最大工作线程/进程数
            use_multiprocessing: 是否使用多进程
            save_history: 是否保存操作历史
        """
        self._max_workers = max_workers
        self._use_multiprocessing = use_multiprocessing
        self._save_history = save_history
        
        self._tasks: Dict[str, ProcessingTask] = {}
        self._history = OperationHistory() if save_history else None
        self._executor: Optional[Union[ThreadPoolExecutor, ProcessPoolExecutor]] = None
        self._cancelled = False
        self._lock = threading.Lock()
    
    # ==================== 任务管理 ====================
    
    def add_task(
        self,
        input_path: Union[str, Path],
        output_path: Optional[Union[str, Path]] = None,
        operations: Optional[List[Dict[str, Any]]] = None,
    ) -> str:
        """
        添加处理任务
        
        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            operations: 操作列表 [{"name": "operation", "params": {...}}, ...]
            
        Returns:
            任务 ID
        """
        from uuid import uuid4
        
        task_id = str(uuid4())
        task = ProcessingTask(
            task_id=task_id,
            input_path=Path(input_path),
            output_path=Path(output_path) if output_path else None,
            operations=operations or [],
        )
        
        self._tasks[task_id] = task
        return task_id
    
    def add_tasks_from_folder(
        self,
        input_folder: Union[str, Path],
        output_folder: Optional[Union[str, Path]] = None,
        pattern: str = "*",
        operations: Optional[List[Dict[str, Any]]] = None,
        recursive: bool = False,
    ) -> List[str]:
        """
        从文件夹添加任务
        
        Args:
            input_folder: 输入文件夹
            output_folder: 输出文件夹
            pattern: 文件模式
            operations: 操作列表
            recursive: 是否递归
            
        Returns:
            任务 ID 列表
        """
        input_path = Path(input_folder)
        output_path = Path(output_folder) if output_folder else None
        
        if recursive:
            files = list(input_path.rglob(pattern))
        else:
            files = list(input_path.glob(pattern))
        
        files = [f for f in files if f.is_file()]
        
        task_ids = []
        for file_path in files:
            if output_path:
                rel_path = file_path.relative_to(input_path)
                out_file = output_path / rel_path
                out_file.parent.mkdir(parents=True, exist_ok=True)
            else:
                out_file = None
            
            task_id = self.add_task(file_path, out_file, operations)
            task_ids.append(task_id)
        
        return task_ids
    
    def get_task(self, task_id: str) -> Optional[ProcessingTask]:
        """获取任务"""
        return self._tasks.get(task_id)
    
    def get_all_tasks(self) -> List[ProcessingTask]:
        """获取所有任务"""
        return list(self._tasks.values())
    
    def remove_task(self, task_id: str) -> bool:
        """移除任务"""
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False
    
    def clear_tasks(self) -> None:
        """清空所有任务"""
        self._tasks.clear()
    
    # ==================== 批量处理 ====================
    
    def process_all(
        self,
        progress_callback: Optional[Callable[[ProcessingTask], None]] = None,
        error_callback: Optional[Callable[[ProcessingTask, Exception], None]] = None,
    ) -> Dict[str, ProcessingTask]:
        """
        处理所有任务
        
        Args:
            progress_callback: 进度回调
            error_callback: 错误回调
            
        Returns:
            任务结果字典
        """
        self._cancelled = False
        
        # 创建执行器
        executor_class = ProcessPoolExecutor if self._use_multiprocessing else ThreadPoolExecutor
        self._executor = executor_class(max_workers=self._max_workers)
        
        # 提交任务
        futures = {}
        for task_id, task in self._tasks.items():
            if task.status == ProcessingStatus.PENDING:
                future = self._executor.submit(
                    self._process_single_task,
                    task,
                    progress_callback,
                    error_callback,
                )
                futures[future] = task_id
        
        # 等待完成
        try:
            for future in as_completed(futures):
                if self._cancelled:
                    future.cancel()
                    break
                
                task_id = futures[future]
                try:
                    future.result()
                except Exception as e:
                    task = self._tasks[task_id]
                    task.status = ProcessingStatus.FAILED
                    task.error = str(e)
                    if error_callback:
                        error_callback(task, e)
        finally:
            self._executor.shutdown(wait=True)
            self._executor = None
        
        return self._tasks.copy()
    
    def _process_single_task(
        self,
        task: ProcessingTask,
        progress_callback: Optional[Callable],
        error_callback: Optional[Callable],
    ) -> None:
        """处理单个任务"""
        try:
            task.status = ProcessingStatus.PROCESSING
            
            # 加载图像
            image = self._load_image(task.input_path)
            if image is None:
                raise ValueError(f"无法加载图像: {task.input_path}")
            
            task.progress = 0.1
            
            # 应用操作
            history = OperationHistory() if self._save_history else None
            result = image.copy()
            
            num_ops = len(task.operations)
            for i, op_config in enumerate(task.operations):
                if self._cancelled:
                    task.status = ProcessingStatus.CANCELLED
                    return
                
                result = self._apply_operation(result, op_config)
                task.progress = 0.1 + 0.8 * (i + 1) / num_ops
                
                if progress_callback:
                    progress_callback(task)
            
            task.progress = 0.9
            task.result = result
            
            # 保存结果
            if task.output_path:
                self._save_image(result, task.output_path)
            
            task.progress = 1.0
            task.status = ProcessingStatus.COMPLETED
            
            if progress_callback:
                progress_callback(task)
                
        except Exception as e:
            task.status = ProcessingStatus.FAILED
            task.error = str(e)
            if error_callback:
                error_callback(task, e)
            raise
    
    def _apply_operation(
        self,
        image: np.ndarray,
        op_config: Dict[str, Any],
    ) -> np.ndarray:
        """应用单个操作"""
        from . import BasicImageOps, ImageEnhancer
        
        op_name = op_config.get("name")
        params = op_config.get("params", {})
        
        if op_name == "resize":
            size = params.get("size")
            return BasicImageOps.resize(image, size, **{k: v for k, v in params.items() if k != "size"})
        elif op_name == "crop":
            return BasicImageOps.crop(image, **params)
        elif op_name == "rotate":
            return BasicImageOps.rotate(image, **params)
        elif op_name == "flip":
            return BasicImageOps.flip(image, **params)
        elif op_name == "brightness":
            return ImageEnhancer.adjust_brightness(image, params.get("factor", 1.0))
        elif op_name == "contrast":
            return ImageEnhancer.adjust_contrast(image, params.get("factor", 1.0))
        elif op_name == "sharpen":
            return ImageEnhancer.sharpen(image, params.get("strength", 1.0))
        elif op_name == "gaussian_blur":
            return ImageEnhancer.gaussian_blur(image, **params)
        elif op_name == "gamma":
            return BasicImageOps.gamma_correction(image, params.get("gamma", 1.0))
        else:
            raise ValueError(f"未知的操作: {op_name}")
    
    def _load_image(self, path: Path) -> Optional[np.ndarray]:
        """加载图像"""
        try:
            from PIL import Image
            img = Image.open(path)
            return np.array(img)
        except Exception:
            try:
                import cv2
                return cv2.imread(str(path))
            except Exception:
                return None
    
    def _save_image(self, image: np.ndarray, path: Path) -> None:
        """保存图像"""
        path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            from PIL import Image
            img = Image.fromarray(image)
            img.save(path)
        except Exception:
            try:
                import cv2
                cv2.imwrite(str(path), image)
            except Exception:
                pass
    
    # ==================== 控制 ====================
    
    def cancel(self) -> None:
        """取消处理"""
        self._cancelled = True
        if self._executor:
            # 取消所有未完成的任务
            pass
    
    def get_progress(self) -> Dict[str, Any]:
        """获取总体进度"""
        total = len(self._tasks)
        if total == 0:
            return {
                "total": 0,
                "completed": 0,
                "failed": 0,
                "processing": 0,
                "pending": 0,
                "progress": 0.0,
            }
        
        completed = sum(1 for t in self._tasks.values() if t.status == ProcessingStatus.COMPLETED)
        failed = sum(1 for t in self._tasks.values() if t.status == ProcessingStatus.FAILED)
        processing = sum(1 for t in self._tasks.values() if t.status == ProcessingStatus.PROCESSING)
        pending = sum(1 for t in self._tasks.values() if t.status == ProcessingStatus.PENDING)
        
        avg_progress = sum(t.progress for t in self._tasks.values()) / total
        
        return {
            "total": total,
            "completed": completed,
            "failed": failed,
            "processing": processing,
            "pending": pending,
            "progress": avg_progress,
        }
    
    # ==================== 序列化 ====================
    
    def save_state(self, path: Union[str, Path]) -> None:
        """保存状态"""
        import json
        
        state = {
            "tasks": {
                tid: {
                    "task_id": task.task_id,
                    "input_path": str(task.input_path),
                    "output_path": str(task.output_path) if task.output_path else None,
                    "operations": task.operations,
                    "status": task.status.name,
                    "error": task.error,
                    "progress": task.progress,
                }
                for tid, task in self._tasks.items()
            },
        }
        
        with open(path, "w") as f:
            json.dump(state, f, indent=2)
    
    def load_state(self, path: Union[str, Path]) -> None:
        """加载状态"""
        import json
        
        with open(path, "r") as f:
            state = json.load(f)
        
        self._tasks.clear()
        for tid, task_data in state["tasks"].items():
            task = ProcessingTask(
                task_id=task_data["task_id"],
                input_path=Path(task_data["input_path"]),
                output_path=Path(task_data["output_path"]) if task_data["output_path"] else None,
                operations=task_data["operations"],
                status=ProcessingStatus[task_data["status"]],
                error=task_data.get("error"),
                progress=task_data.get("progress", 0.0),
            )
            self._tasks[tid] = task

