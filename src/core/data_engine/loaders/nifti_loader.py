"""
NIfTI 加载器
NIfTI Loader

支持 NIfTI 医学影像格式 (.nii, .nii.gz)。
"""

import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import numpy as np

from .base import BaseLoader, LoadResult, LoaderError
from ..models.volume_data import VolumeData, VolumeMetadata, VolumeModality


class NiftiLoader(BaseLoader):
    """
    NIfTI 加载器
    
    支持格式:
        - .nii (NIfTI-1)
        - .nii.gz (压缩 NIfTI)
        - .hdr/.img (Analyze 格式，通过 nibabel）
    
    Examples:
        >>> loader = NiftiLoader()
        >>> result = loader.load("brain.nii.gz")
        >>> if result.success:
        ...     volume = result.data
        ...     print(f"体素间距: {volume.spacing}")
    """
    
    @property
    def supported_extensions(self) -> List[str]:
        return ["nii", "gz", "hdr", "img"]
    
    def supports(self, file_path: Union[str, Path]) -> bool:
        """检查是否支持该文件"""
        path = Path(file_path)
        name = path.name.lower()
        
        if name.endswith(".nii.gz"):
            return True
        
        return path.suffix.lower().lstrip(".") in self.supported_extensions
    
    def load(
        self,
        file_path: Union[str, Path],
        as_float: bool = False,
        reorient: bool = True,
        **kwargs
    ) -> LoadResult:
        """
        加载 NIfTI 文件
        
        Args:
            file_path: 文件路径
            as_float: 是否转换为浮点数
            reorient: 是否重新定向到 RAS+ 坐标系
            **kwargs: 额外参数
            
        Returns:
            加载结果
        """
        start_time = time.time()
        
        try:
            path = Path(file_path)
            
            if not path.exists():
                raise LoaderError(f"文件不存在: {path}")
            
            # 导入 nibabel
            try:
                import nibabel as nib
            except ImportError:
                raise LoaderError("加载 NIfTI 文件需要安装 nibabel: pip install nibabel")
            
            # 加载 NIfTI 文件
            nii = nib.load(str(path))
            
            # 重新定向
            if reorient:
                nii = nib.as_closest_canonical(nii)
            
            # 获取数据
            data = np.asanyarray(nii.dataobj)
            
            # 转换为浮点数
            if as_float:
                data = data.astype(np.float32)
            
            # 获取空间信息
            header = nii.header
            affine = nii.affine
            
            # 计算体素间距
            spacing = tuple(float(s) for s in header.get_zooms()[:3])
            
            # 计算原点
            origin = tuple(float(o) for o in affine[:3, 3])
            
            # 创建元数据
            metadata = VolumeMetadata(
                name=path.stem.replace(".nii", ""),
                source_path=str(path),
                file_size=path.stat().st_size,
                format="nifti",
                dimensions=data.shape[:3] if data.ndim >= 3 else (0, 0, 0),
                spacing=spacing,
                origin=origin,
                modality=self._detect_modality(header),
            )
            
            # 从 header 提取额外信息
            metadata.custom.update({
                "intent_code": int(header.get("intent_code", 0)),
                "datatype": int(header.get("datatype", 0)),
                "bitpix": int(header.get("bitpix", 0)),
                "qform_code": int(header.get("qform_code", 0)),
                "sform_code": int(header.get("sform_code", 0)),
            })
            
            # 描述信息
            descrip = header.get("descrip", b"")
            if isinstance(descrip, bytes):
                descrip = descrip.decode("utf-8", errors="ignore").strip()
            metadata.description = descrip
            
            # 创建体数据对象
            volume_data = VolumeData(
                data=data,
                metadata=metadata,
                spacing=spacing,
                origin=origin,
                modality=metadata.modality,
            )
            
            load_time = time.time() - start_time
            
            return self._create_result(
                success=True,
                data=volume_data,
                file_path=path,
                load_time=load_time,
            )
            
        except Exception as e:
            load_time = time.time() - start_time
            return self._create_result(
                success=False,
                file_path=file_path,
                error=str(e),
                load_time=load_time,
            )
    
    def validate(self, file_path: Union[str, Path]) -> bool:
        """验证 NIfTI 文件"""
        try:
            import nibabel as nib
            
            path = Path(file_path)
            if not path.exists():
                return False
            
            # 尝试加载文件头
            nii = nib.load(str(path))
            
            # 检查基本属性
            if nii.header is None:
                return False
            
            shape = nii.shape
            if len(shape) < 3:
                return False
            
            return True
            
        except Exception:
            return False
    
    def get_metadata(self, file_path: Union[str, Path]) -> VolumeMetadata:
        """提取 NIfTI 元数据"""
        try:
            import nibabel as nib
            
            path = Path(file_path)
            nii = nib.load(str(path))
            header = nii.header
            
            spacing = tuple(float(s) for s in header.get_zooms()[:3])
            origin = tuple(float(o) for o in nii.affine[:3, 3])
            
            return VolumeMetadata(
                name=path.stem.replace(".nii", ""),
                source_path=str(path),
                file_size=path.stat().st_size,
                format="nifti",
                dimensions=nii.shape[:3],
                spacing=spacing,
                origin=origin,
                modality=self._detect_modality(header),
            )
            
        except Exception:
            return VolumeMetadata(
                name=Path(file_path).stem,
                source_path=str(file_path),
            )
    
    def _detect_modality(self, header) -> VolumeModality:
        """尝试检测成像模态"""
        try:
            descrip = header.get("descrip", b"")
            if isinstance(descrip, bytes):
                descrip = descrip.decode("utf-8", errors="ignore").lower()
            else:
                descrip = str(descrip).lower()
            
            if "mri" in descrip or "mr" in descrip:
                return VolumeModality.MRI
            elif "ct" in descrip:
                return VolumeModality.CT
            elif "pet" in descrip:
                return VolumeModality.PET
            
        except Exception:
            pass
        
        return VolumeModality.OTHER

