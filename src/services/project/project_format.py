"""
项目文件格式
Project Format

定义 .svproj 项目文件格式
"""

import json
import gzip
import hashlib
from pathlib import Path
from typing import Dict, Any, Optional
import zipfile
import io

from .project_model import Project

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ProjectFormat:
    """项目文件格式"""
    
    # 文件格式版本
    FORMAT_VERSION = "1.0"
    
    # 文件扩展名
    FILE_EXTENSION = ".svproj"
    
    @staticmethod
    def save(
        project: Project,
        file_path: Path,
        compress: bool = True,
        embed_resources: bool = False
    ) -> bool:
        """
        保存项目
        
        Args:
            project: 项目对象
            file_path: 文件路径
            compress: 是否压缩
            embed_resources: 是否嵌入资源
            
        Returns:
            是否成功
        """
        try:
            file_path = Path(file_path)
            
            # 转换为字典
            project_dict = project.to_dict(include_data=embed_resources)
            
            # 添加文件头
            project_file = {
                "format_version": ProjectFormat.FORMAT_VERSION,
                "compressed": compress,
                "project": project_dict,
            }
            
            # 转换为 JSON
            json_str = json.dumps(project_file, indent=2, ensure_ascii=False)
            json_bytes = json_str.encode('utf-8')
            
            if compress:
                # 使用 gzip 压缩
                compressed_data = gzip.compress(json_bytes, compresslevel=6)
                
                # 保存压缩文件
                with open(file_path, 'wb') as f:
                    f.write(compressed_data)
            else:
                # 保存未压缩文件
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(json_str)
            
            # 计算并保存校验和
            checksum = ProjectFormat._calculate_checksum(json_bytes)
            checksum_file = file_path.with_suffix(file_path.suffix + ".checksum")
            with open(checksum_file, 'w') as f:
                f.write(checksum)
            
            logger.info(f"项目已保存: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"保存项目失败: {e}")
            return False
    
    @staticmethod
    def load(file_path: Path, verify_checksum: bool = True) -> Optional[Project]:
        """
        加载项目
        
        Args:
            file_path: 文件路径
            verify_checksum: 是否验证校验和
            
        Returns:
            项目对象（失败返回 None）
        """
        try:
            file_path = Path(file_path)
            
            if not file_path.exists():
                logger.error(f"项目文件不存在: {file_path}")
                return None
            
            # 读取文件
            try:
                # 尝试作为压缩文件读取
                with gzip.open(file_path, 'rb') as f:
                    json_bytes = f.read()
                compressed = True
            except (gzip.BadGzipFile, OSError):
                # 作为普通文件读取
                with open(file_path, 'r', encoding='utf-8') as f:
                    json_str = f.read()
                json_bytes = json_str.encode('utf-8')
                compressed = False
            
            # 验证校验和
            if verify_checksum:
                checksum = ProjectFormat._calculate_checksum(json_bytes)
                checksum_file = file_path.with_suffix(file_path.suffix + ".checksum")
                if checksum_file.exists():
                    with open(checksum_file, 'r') as f:
                        stored_checksum = f.read().strip()
                    if checksum != stored_checksum:
                        logger.warning(f"项目文件校验和不匹配: {file_path}")
                        # 不阻止加载，但记录警告
            
            # 解析 JSON
            json_str = json_bytes.decode('utf-8')
            project_file = json.loads(json_str)
            
            # 检查格式版本
            format_version = project_file.get("format_version", "1.0")
            if format_version != ProjectFormat.FORMAT_VERSION:
                logger.warning(f"项目文件格式版本不匹配: {format_version} != {ProjectFormat.FORMAT_VERSION}")
                # 尝试迁移（TODO: 实现迁移逻辑）
            
            # 加载项目
            project_dict = project_file["project"]
            project = Project.from_dict(project_dict)
            project.file_path = file_path
            
            logger.info(f"项目已加载: {file_path}")
            return project
            
        except Exception as e:
            logger.error(f"加载项目失败: {e}")
            return None
    
    @staticmethod
    def _calculate_checksum(data: bytes) -> str:
        """
        计算校验和
        
        Args:
            data: 数据
            
        Returns:
            SHA256 校验和
        """
        return hashlib.sha256(data).hexdigest()
    
    @staticmethod
    def convert_paths(
        project: Project,
        base_path: Path,
        to_relative: bool = True
    ) -> None:
        """
        转换路径（相对/绝对）
        
        Args:
            project: 项目对象
            base_path: 基准路径
            to_relative: True 转为相对路径，False 转为绝对路径
        """
        base_path = Path(base_path).resolve()
        
        for ref in project.data_references:
            if ref.file_path:
                path = Path(ref.file_path)
                
                if to_relative:
                    # 转为相对路径
                    try:
                        if path.is_absolute():
                            relative_path = path.relative_to(base_path.parent)
                            ref.file_path = str(relative_path)
                    except ValueError:
                        # 无法转为相对路径，保持原样
                        pass
                else:
                    # 转为绝对路径
                    if not path.is_absolute():
                        absolute_path = (base_path.parent / path).resolve()
                        ref.file_path = str(absolute_path)
    
    @staticmethod
    def is_project_file(file_path: Path) -> bool:
        """
        检查是否是项目文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            是否是项目文件
        """
        return file_path.suffix == ProjectFormat.FILE_EXTENSION
    
    @staticmethod
    def get_version(file_path: Path) -> Optional[str]:
        """
        获取项目文件版本
        
        Args:
            file_path: 文件路径
            
        Returns:
            格式版本
        """
        try:
            # 读取文件头
            try:
                with gzip.open(file_path, 'rb') as f:
                    data = f.read(1024)  # 读取前1KB
                    json_str = data.decode('utf-8', errors='ignore')
            except (gzip.BadGzipFile, OSError):
                with open(file_path, 'r', encoding='utf-8') as f:
                    json_str = f.read(1024)
            
            # 解析 JSON 开头
            if '"format_version"' in json_str:
                import re
                match = re.search(r'"format_version"\s*:\s*"([^"]+)"', json_str)
                if match:
                    return match.group(1)
        except Exception:
            pass
        
        return None

