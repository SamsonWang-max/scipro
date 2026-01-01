"""
项目打包
Project Packaging

打包项目为独立文件（包含所有资源）
"""

import zipfile
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
import hashlib

from .project_model import Project, DataReference
from .project_format import ProjectFormat

from src.utils.logger import get_logger

logger = get_logger(__name__)


class ProjectPackaging:
    """项目打包"""
    
    @staticmethod
    def pack(
        project: Project,
        output_path: Path,
        embed_resources: bool = True
    ) -> bool:
        """
        打包项目
        
        Args:
            project: 项目对象
            output_path: 输出文件路径
            embed_resources: 是否嵌入资源
            
        Returns:
            是否成功
        """
        try:
            output_path = Path(output_path)
            
            # 如果项目文件路径不存在，先保存项目
            if not project.file_path:
                temp_project_file = output_path.parent / f"{output_path.stem}_temp.svproj"
                ProjectFormat.save(project, temp_project_file)
                project.file_path = temp_project_file
            
            project_dir = project.file_path.parent
            
            with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                # 添加项目文件
                zipf.write(project.file_path, "project.svproj")
                
                # 添加资源文件
                if embed_resources:
                    added_files: Dict[str, str] = {}  # checksum -> path_in_zip
                    
                    for ref in project.data_references:
                        if ref.file_path:
                            resource_path = Path(ref.file_path)
                            
                            # 如果是相对路径，转换为绝对路径
                            if not resource_path.is_absolute():
                                resource_path = project_dir / resource_path
                            
                            if resource_path.exists():
                                # 计算校验和
                                checksum = ProjectPackaging._calculate_file_checksum(resource_path)
                                
                                # 检查是否已添加（去重）
                                if checksum in added_files:
                                    # 使用已存在的文件
                                    ref.file_path = added_files[checksum]
                                else:
                                    # 添加到 ZIP
                                    zip_path = f"resources/{resource_path.name}"
                                    zipf.write(resource_path, zip_path)
                                    added_files[checksum] = zip_path
                                    ref.file_path = zip_path
                                    ref.embedded = True
                                    ref.checksum = checksum
                
                # 添加元数据
                metadata = {
                    "project_name": project.name,
                    "version": project.version,
                    "packed_at": project.modified_at,
                    "embedded_resources": embed_resources,
                }
                zipf.writestr("metadata.json", json.dumps(metadata, indent=2))
            
            logger.info(f"项目已打包: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"打包项目失败: {e}")
            return False
    
    @staticmethod
    def unpack(
        packed_file: Path,
        output_dir: Path,
        extract_resources: bool = True
    ) -> Optional[Project]:
        """
        解包项目
        
        Args:
            packed_file: 打包文件路径
            output_dir: 输出目录
            extract_resources: 是否提取资源
            
        Returns:
            项目对象（失败返回 None）
        """
        try:
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
            
            with zipfile.ZipFile(packed_file, 'r') as zipf:
                # 提取项目文件
                project_file = output_dir / "project.svproj"
                zipf.extract("project.svproj", output_dir)
                
                # 加载项目
                project = ProjectFormat.load(project_file)
                if not project:
                    return None
                
                # 提取资源
                if extract_resources:
                    resources_dir = output_dir / "resources"
                    resources_dir.mkdir(exist_ok=True)
                    
                    for ref in project.data_references:
                        if ref.embedded and ref.file_path:
                            resource_name = Path(ref.file_path).name
                            resource_path = resources_dir / resource_name
                            
                            # 提取资源
                            try:
                                zipf.extract(f"resources/{resource_name}", output_dir)
                                ref.file_path = str(resource_path)
                            except KeyError:
                                logger.warning(f"资源文件不存在: {resource_name}")
                
                # 更新项目文件路径
                project.file_path = project_file
                
                # 转换路径为相对路径
                ProjectFormat.convert_paths(project, project_file, to_relative=True)
                
                # 保存项目（更新路径）
                ProjectFormat.save(project, project_file)
            
            logger.info(f"项目已解包: {output_dir}")
            return project
            
        except Exception as e:
            logger.error(f"解包项目失败: {e}")
            return None
    
    @staticmethod
    def _calculate_file_checksum(file_path: Path) -> str:
        """
        计算文件校验和
        
        Args:
            file_path: 文件路径
            
        Returns:
            SHA256 校验和
        """
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    @staticmethod
    def get_pack_info(packed_file: Path) -> Optional[Dict[str, Any]]:
        """
        获取打包文件信息
        
        Args:
            packed_file: 打包文件路径
            
        Returns:
            信息字典
        """
        try:
            with zipfile.ZipFile(packed_file, 'r') as zipf:
                # 读取元数据
                if "metadata.json" in zipf.namelist():
                    metadata_str = zipf.read("metadata.json").decode('utf-8')
                    metadata = json.loads(metadata_str)
                else:
                    metadata = {}
                
                # 文件列表
                file_list = zipf.namelist()
                
                return {
                    "metadata": metadata,
                    "file_count": len(file_list),
                    "total_size": sum(zipf.getinfo(f).file_size for f in file_list),
                    "compressed_size": Path(packed_file).stat().st_size,
                }
        except Exception as e:
            logger.error(f"获取打包信息失败: {e}")
            return None

