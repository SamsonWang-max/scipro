"""
DICOM 加载器
DICOM Loader

支持 DICOM 医学影像格式和序列加载。
"""

import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import numpy as np

from .base import BaseLoader, LoadResult, LoaderError
from ..models.volume_data import VolumeData, VolumeMetadata, VolumeModality


class DicomLoader(BaseLoader):
    """
    DICOM 加载器
    
    支持:
        - 单个 DICOM 文件
        - DICOM 序列（文件夹）
        - DICOMDIR
    
    Examples:
        >>> loader = DicomLoader()
        >>> 
        >>> # 加载序列
        >>> result = loader.load("dicom_folder/")
        >>> 
        >>> # 加载单个文件
        >>> result = loader.load("image.dcm")
    """
    
    @property
    def supported_extensions(self) -> List[str]:
        return ["dcm", "dicom", "dic"]
    
    def supports(self, file_path: Union[str, Path]) -> bool:
        """检查是否支持"""
        path = Path(file_path)
        
        # 文件夹（DICOM 序列）
        if path.is_dir():
            return True
        
        # DICOM 文件
        if path.suffix.lower().lstrip(".") in self.supported_extensions:
            return True
        
        # 无扩展名的 DICOM 文件
        if path.is_file() and not path.suffix:
            return self._is_dicom_file(path)
        
        return False
    
    def load(
        self,
        file_path: Union[str, Path],
        rescale: bool = True,
        sort_by: str = "InstanceNumber",
        **kwargs
    ) -> LoadResult:
        """
        加载 DICOM 文件或序列
        
        Args:
            file_path: 文件或文件夹路径
            rescale: 是否应用 RescaleSlope 和 RescaleIntercept
            sort_by: 切片排序方式
            **kwargs: 额外参数
            
        Returns:
            加载结果
        """
        start_time = time.time()
        
        try:
            # 导入 pydicom
            try:
                import pydicom
            except ImportError:
                raise LoaderError("加载 DICOM 文件需要安装 pydicom: pip install pydicom")
            
            path = Path(file_path)
            
            if path.is_dir():
                # 加载序列
                data, metadata = self._load_series(path, rescale, sort_by)
            else:
                # 加载单个文件
                data, metadata = self._load_single(path, rescale)
            
            # 创建体数据对象
            volume_data = VolumeData(
                data=data,
                metadata=metadata,
                spacing=metadata.spacing,
                origin=metadata.origin,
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
        """验证 DICOM 文件"""
        try:
            import pydicom
            
            path = Path(file_path)
            
            if path.is_dir():
                # 检查是否包含 DICOM 文件
                dcm_files = self._find_dicom_files(path)
                return len(dcm_files) > 0
            else:
                return self._is_dicom_file(path)
                
        except Exception:
            return False
    
    def get_metadata(self, file_path: Union[str, Path]) -> VolumeMetadata:
        """提取 DICOM 元数据"""
        try:
            import pydicom
            
            path = Path(file_path)
            
            if path.is_dir():
                dcm_files = self._find_dicom_files(path)
                if not dcm_files:
                    return VolumeMetadata(name=path.name)
                ds = pydicom.dcmread(dcm_files[0], stop_before_pixels=True)
            else:
                ds = pydicom.dcmread(str(path), stop_before_pixels=True)
            
            return self._extract_metadata_from_dataset(ds, path)
            
        except Exception:
            return VolumeMetadata(name=Path(file_path).name)
    
    def _load_single(
        self,
        path: Path,
        rescale: bool,
    ) -> tuple:
        """加载单个 DICOM 文件"""
        import pydicom
        
        ds = pydicom.dcmread(str(path))
        data = ds.pixel_array
        
        # 应用 Rescale
        if rescale:
            slope = getattr(ds, "RescaleSlope", 1.0)
            intercept = getattr(ds, "RescaleIntercept", 0.0)
            data = data.astype(np.float32) * float(slope) + float(intercept)
        
        metadata = self._extract_metadata_from_dataset(ds, path)
        
        return data, metadata
    
    def _load_series(
        self,
        folder_path: Path,
        rescale: bool,
        sort_by: str,
    ) -> tuple:
        """加载 DICOM 序列"""
        import pydicom
        
        # 查找所有 DICOM 文件
        dcm_files = self._find_dicom_files(folder_path)
        
        if not dcm_files:
            raise LoaderError(f"文件夹中没有找到 DICOM 文件: {folder_path}")
        
        # 读取所有切片
        slices = []
        for dcm_path in dcm_files:
            ds = pydicom.dcmread(dcm_path)
            slices.append(ds)
        
        # 按指定属性排序
        try:
            slices.sort(key=lambda x: float(getattr(x, sort_by, 0)))
        except Exception:
            # 如果排序失败，尝试按 SliceLocation 排序
            try:
                slices.sort(key=lambda x: float(getattr(x, "SliceLocation", 0)))
            except Exception:
                pass
        
        # 提取像素数据
        pixel_arrays = []
        for ds in slices:
            arr = ds.pixel_array
            
            if rescale:
                slope = getattr(ds, "RescaleSlope", 1.0)
                intercept = getattr(ds, "RescaleIntercept", 0.0)
                arr = arr.astype(np.float32) * float(slope) + float(intercept)
            
            pixel_arrays.append(arr)
        
        # 堆叠成 3D 体数据
        data = np.stack(pixel_arrays, axis=0)
        
        # 从第一个切片提取元数据
        metadata = self._extract_metadata_from_dataset(slices[0], folder_path)
        metadata.dimensions = data.shape
        
        # 计算切片间距
        if len(slices) > 1:
            try:
                z1 = float(getattr(slices[0], "SliceLocation", 0))
                z2 = float(getattr(slices[1], "SliceLocation", 0))
                slice_spacing = abs(z2 - z1)
                metadata.spacing = (slice_spacing,) + metadata.spacing[1:]
            except Exception:
                pass
        
        return data, metadata
    
    def _find_dicom_files(self, folder: Path) -> List[Path]:
        """在文件夹中查找所有 DICOM 文件"""
        dcm_files = []
        
        for item in folder.iterdir():
            if item.is_file():
                if self._is_dicom_file(item):
                    dcm_files.append(item)
        
        return sorted(dcm_files)
    
    def _is_dicom_file(self, path: Path) -> bool:
        """检查是否为 DICOM 文件"""
        try:
            with open(path, "rb") as f:
                f.seek(128)
                magic = f.read(4)
                return magic == b"DICM"
        except Exception:
            return False
    
    def _extract_metadata_from_dataset(
        self,
        ds,
        path: Path,
    ) -> VolumeMetadata:
        """从 DICOM 数据集提取元数据"""
        # 获取像素间距
        pixel_spacing = getattr(ds, "PixelSpacing", [1.0, 1.0])
        slice_thickness = float(getattr(ds, "SliceThickness", 1.0))
        spacing = (slice_thickness, float(pixel_spacing[0]), float(pixel_spacing[1]))
        
        # 获取图像位置
        image_position = getattr(ds, "ImagePositionPatient", [0, 0, 0])
        origin = tuple(float(x) for x in image_position)
        
        # 获取模态
        modality_str = str(getattr(ds, "Modality", ""))
        modality_map = {
            "CT": VolumeModality.CT,
            "MR": VolumeModality.MRI,
            "PT": VolumeModality.PET,
            "NM": VolumeModality.SPECT,
            "US": VolumeModality.ULTRASOUND,
            "CR": VolumeModality.XRAY,
            "DX": VolumeModality.XRAY,
        }
        modality = modality_map.get(modality_str, VolumeModality.OTHER)
        
        # 获取窗宽窗位
        window_center = float(getattr(ds, "WindowCenter", 0))
        window_width = float(getattr(ds, "WindowWidth", 1000))
        
        # 如果是列表，取第一个
        if isinstance(window_center, list):
            window_center = window_center[0]
        if isinstance(window_width, list):
            window_width = window_width[0]
        
        metadata = VolumeMetadata(
            name=str(getattr(ds, "SeriesDescription", path.name)),
            source_path=str(path),
            format="dicom",
            dimensions=(1, int(getattr(ds, "Rows", 0)), int(getattr(ds, "Columns", 0))),
            spacing=spacing,
            origin=origin,
            modality=modality,
            series_description=str(getattr(ds, "SeriesDescription", "")),
            patient_id=str(getattr(ds, "PatientID", "")),
            study_date=str(getattr(ds, "StudyDate", "")),
            window_center=window_center,
            window_width=window_width,
        )
        
        return metadata

