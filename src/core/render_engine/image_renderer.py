"""
图像渲染器
Image Renderer

提供图像可视化渲染功能。
"""

from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
from PIL import Image

from .base_renderer import BaseRenderer, RenderOutput, RenderStyle, RenderTheme, RenderError


class ImageRenderer(BaseRenderer):
    """
    图像渲染器
    
    支持单图、多图网格、对比、缩放框、通道可视化、3D 体渲染等。
    """
    
    def __init__(
        self,
        style: Optional[RenderStyle] = None,
        theme: Optional[RenderTheme] = None,
    ):
        """初始化图像渲染器"""
        super().__init__(style, theme)
    
    def render(
        self,
        data: Any,
        mode: str = "single",
        **kwargs
    ) -> RenderOutput:
        """
        渲染图像
        
        Args:
            data: 图像数据（NumPy 数组或列表）
            mode: 渲染模式 (single, grid, compare, zoom, channels, volume)
            **kwargs: 额外参数
            
        Returns:
            渲染输出
        """
        if mode == "single":
            return self._render_single(data, **kwargs)
        elif mode == "grid":
            return self._render_grid(data, **kwargs)
        elif mode == "compare":
            return self._render_compare(data, **kwargs)
        elif mode == "zoom":
            return self._render_zoom(data, **kwargs)
        elif mode == "channels":
            return self._render_channels(data, **kwargs)
        elif mode == "volume":
            return self._render_volume(data, **kwargs)
        else:
            raise RenderError(f"未知的渲染模式: {mode}")
    
    def _render_single(
        self,
        image: np.ndarray,
        colormap: Optional[str] = None,
        normalize: bool = False,
        vmin: Optional[float] = None,
        vmax: Optional[float] = None,
        colorbar: bool = False,
        title: Optional[str] = None,
        **kwargs
    ) -> RenderOutput:
        """渲染单图"""
        import matplotlib.pyplot as plt
        
        fig, ax = self._create_figure()
        
        # 处理图像
        img = self._prepare_image(image, colormap, normalize, vmin, vmax)
        
        # 显示
        im = ax.imshow(img, aspect="auto", interpolation="bilinear")
        
        if colorbar:
            plt.colorbar(im, ax=ax)
        
        if title:
            ax.set_title(title, color=self._style.fg_color, fontsize=self._style.font_size)
        
        ax.axis("off")
        plt.tight_layout()
        
        # 转换为输出
        return self._figure_to_output(fig)
    
    def _render_grid(
        self,
        images: List[np.ndarray],
        grid_shape: Optional[Tuple[int, int]] = None,
        titles: Optional[List[str]] = None,
        colormap: Optional[str] = None,
        normalize: bool = False,
        **kwargs
    ) -> RenderOutput:
        """渲染网格"""
        import matplotlib.pyplot as plt
        
        n = len(images)
        
        if grid_shape is None:
            cols = int(np.ceil(np.sqrt(n)))
            rows = int(np.ceil(n / cols))
        else:
            rows, cols = grid_shape
        
        fig, axes = plt.subplots(
            rows, cols,
            figsize=self._style.figure_size,
            dpi=self._style.dpi
        )
        
        if n == 1:
            axes = [axes]
        else:
            axes = axes.flatten()
        
        for i, img in enumerate(images):
            ax = axes[i]
            prepared_img = self._prepare_image(img, colormap, normalize)
            ax.imshow(prepared_img, aspect="auto", interpolation="bilinear")
            
            if titles and i < len(titles):
                ax.set_title(titles[i], color=self._style.fg_color, fontsize=self._style.font_size)
            
            ax.axis("off")
        
        # 隐藏多余的子图
        for i in range(n, len(axes)):
            axes[i].axis("off")
        
        plt.tight_layout()
        
        return self._figure_to_output(fig)
    
    def _render_compare(
        self,
        images: Union[Tuple[np.ndarray, np.ndarray], List[np.ndarray]],
        layout: str = "horizontal",
        diff: bool = False,
        titles: Optional[List[str]] = None,
        **kwargs
    ) -> RenderOutput:
        """渲染对比"""
        import matplotlib.pyplot as plt
        
        if isinstance(images, list):
            if len(images) >= 2:
                img1, img2 = images[0], images[1]
            else:
                raise RenderError("对比渲染需要至少两张图像")
        else:
            img1, img2 = images
        
        if diff:
            # 显示差异
            diff_img = np.abs(img1.astype(np.float32) - img2.astype(np.float32))
            diff_img = (diff_img / diff_img.max() * 255).astype(np.uint8)
            images_to_show = [img1, img2, diff_img]
            titles_to_use = titles or ["Image 1", "Image 2", "Difference"]
        else:
            images_to_show = [img1, img2]
            titles_to_use = titles or ["Image 1", "Image 2"]
        
        if layout == "horizontal":
            fig, axes = plt.subplots(1, len(images_to_show), figsize=self._style.figure_size, dpi=self._style.dpi)
            if len(images_to_show) == 1:
                axes = [axes]
            
            for i, (ax, img) in enumerate(zip(axes, images_to_show)):
                prepared = self._prepare_image(img)
                ax.imshow(prepared, aspect="auto", interpolation="bilinear")
                ax.set_title(titles_to_use[i], color=self._style.fg_color, fontsize=self._style.font_size)
                ax.axis("off")
        else:
            fig, axes = plt.subplots(len(images_to_show), 1, figsize=self._style.figure_size, dpi=self._style.dpi)
            if len(images_to_show) == 1:
                axes = [axes]
            
            for i, (ax, img) in enumerate(zip(axes, images_to_show)):
                prepared = self._prepare_image(img)
                ax.imshow(prepared, aspect="auto", interpolation="bilinear")
                ax.set_title(titles_to_use[i], color=self._style.fg_color, fontsize=self._style.font_size)
                ax.axis("off")
        
        plt.tight_layout()
        
        return self._figure_to_output(fig)
    
    def _render_zoom(
        self,
        image: np.ndarray,
        zoom_regions: List[Dict[str, Any]],
        zoom_factor: float = 2.0,
        connection_lines: bool = True,
        **kwargs
    ) -> RenderOutput:
        """渲染缩放框"""
        import matplotlib.pyplot as plt
        from matplotlib.patches import Rectangle
        from matplotlib.patches import ConnectionPatch
        
        fig, ax = self._create_figure()
        
        # 显示原图
        prepared = self._prepare_image(image)
        ax.imshow(prepared, aspect="auto", interpolation="bilinear")
        
        h, w = image.shape[:2]
        
        # 创建缩放区域
        zoom_axes = []
        
        for i, region in enumerate(zoom_regions):
            x, y, width, height = region["bbox"]
            
            # 在原图上绘制框
            if connection_lines:
                rect = Rectangle(
                    (x, y), width, height,
                    linewidth=2, edgecolor="red", facecolor="none"
                )
                ax.add_patch(rect)
            
            # 创建缩放图
            zoom_img = image[y:y+height, x:x+width]
            zoom_h, zoom_w = zoom_img.shape[:2]
            
            # 计算缩放后的位置
            zoom_x = 0.7 + i * 0.25
            zoom_y = 0.7
            zoom_width = 0.2
            zoom_height = zoom_width * (zoom_h / zoom_w) * (h / w)
            
            ax_zoom = fig.add_axes([zoom_x, zoom_y, zoom_width, zoom_height])
            zoom_prepared = self._prepare_image(zoom_img)
            ax_zoom.imshow(zoom_prepared, aspect="auto", interpolation="bilinear")
            ax_zoom.axis("off")
            
            # 连接线
            if connection_lines:
                # 从原图框到缩放图
                xyA = (x + width / 2, y + height / 2)
                xyB = (zoom_x + zoom_width / 2, zoom_y + zoom_height / 2)
                con = ConnectionPatch(
                    xyA, xyB, "data", "axes fraction",
                    arrowstyle="->", shrinkB=5, color="red", linewidth=2
                )
                fig.add_artist(con)
            
            zoom_axes.append(ax_zoom)
        
        ax.axis("off")
        plt.tight_layout()
        
        return self._figure_to_output(fig)
    
    def _render_channels(
        self,
        image: np.ndarray,
        mode: str = "separate",
        channel_names: Optional[List[str]] = None,
        **kwargs
    ) -> RenderOutput:
        """渲染通道"""
        import matplotlib.pyplot as plt
        
        if image.ndim == 2:
            # 灰度图
            return self._render_single(image, **kwargs)
        
        if image.ndim == 3:
            num_channels = image.shape[-1]
            
            if mode == "separate":
                # 分别显示
                if channel_names is None:
                    channel_names = [f"Channel {i}" for i in range(num_channels)]
                
                return self._render_grid(
                    [image[:, :, i] for i in range(num_channels)],
                    titles=channel_names,
                    **kwargs
                )
            elif mode == "composite":
                # 合成显示
                if num_channels == 3:
                    return self._render_single(image, colormap=None, **kwargs)
                elif num_channels == 4:
                    # RGBA
                    return self._render_single(image[:, :, :3], colormap=None, **kwargs)
                else:
                    # 选择前三个通道
                    return self._render_single(image[:, :, :3], colormap=None, **kwargs)
        
        raise RenderError(f"不支持的图像维度: {image.ndim}")
    
    def _render_volume(
        self,
        volume: np.ndarray,
        mode: str = "slices",
        slice_indices: Optional[List[int]] = None,
        orientation: str = "axial",
        **kwargs
    ) -> RenderOutput:
        """渲染 3D 体数据"""
        import matplotlib.pyplot as plt
        
        if volume.ndim != 3:
            raise RenderError(f"体数据必须是 3D，当前: {volume.ndim}")
        
        depth, height, width = volume.shape
        
        if mode == "slices":
            # 多切片显示
            if slice_indices is None:
                # 默认显示 9 个切片
                slice_indices = np.linspace(0, depth - 1, 9, dtype=int).tolist()
            
            slices = []
            for idx in slice_indices:
                if orientation == "axial":
                    slice_img = volume[idx, :, :]
                elif orientation == "coronal":
                    slice_img = volume[:, idx, :]
                elif orientation == "sagittal":
                    slice_img = volume[:, :, idx]
                else:
                    raise RenderError(f"未知的方向: {orientation}")
                
                slices.append(slice_img)
            
            titles = [f"Slice {idx}" for idx in slice_indices]
            return self._render_grid(slices, titles=titles, **kwargs)
        
        elif mode == "mip":
            # 最大密度投影
            mip = np.max(volume, axis=0)
            return self._render_single(mip, **kwargs)
        
        elif mode == "surface":
            # 表面渲染（简化版，显示轮廓）
            from skimage import measure
            
            # 使用阈值提取表面
            threshold = kwargs.get("threshold", volume.mean())
            verts, faces, normals, values = measure.marching_cubes(volume, threshold)
            
            from mpl_toolkits.mplot3d import Axes3D
            
            fig = plt.figure(figsize=self._style.figure_size, dpi=self._style.dpi)
            ax = fig.add_subplot(111, projection="3d")
            
            ax.plot_trisurf(verts[:, 0], verts[:, 1], faces, verts[:, 2], alpha=0.7)
            ax.set_xlabel("X")
            ax.set_ylabel("Y")
            ax.set_zlabel("Z")
            
            plt.tight_layout()
            return self._figure_to_output(fig)
        
        else:
            raise RenderError(f"未知的体渲染模式: {mode}")
    
    def _prepare_image(
        self,
        image: np.ndarray,
        colormap: Optional[str] = None,
        normalize: bool = False,
        vmin: Optional[float] = None,
        vmax: Optional[float] = None,
    ) -> np.ndarray:
        """准备图像用于显示"""
        # 处理维度
        if image.ndim == 2:
            # 单通道
            if colormap:
                return self._apply_colormap(image, colormap)
            else:
                # 转为 RGB
                img_rgb = np.stack([image, image, image], axis=-1)
                if img_rgb.dtype == np.uint8:
                    return img_rgb
                elif normalize or vmin is not None or vmax is not None:
                    if vmin is None:
                        vmin = image.min()
                    if vmax is None:
                        vmax = image.max()
                    img_rgb = ((img_rgb - vmin) / (vmax - vmin) * 255).clip(0, 255).astype(np.uint8)
                else:
                    img_rgb = ((img_rgb / img_rgb.max()) * 255).clip(0, 255).astype(np.uint8)
                return img_rgb
        elif image.ndim == 3:
            # 多通道
            if image.shape[-1] == 1:
                # 单通道伪装成 3 通道
                return self._prepare_image(image[:, :, 0], colormap, normalize, vmin, vmax)
            elif image.shape[-1] == 3 or image.shape[-1] == 4:
                # RGB/RGBA
                if image.dtype != np.uint8:
                    if normalize or vmin is not None or vmax is not None:
                        if vmin is None:
                            vmin = image.min()
                        if vmax is None:
                            vmax = image.max()
                        img = ((image - vmin) / (vmax - vmin) * 255).clip(0, 255).astype(np.uint8)
                    else:
                        img = ((image / image.max()) * 255).clip(0, 255).astype(np.uint8)
                else:
                    img = image
                
                if img.shape[-1] == 4:
                    # 处理 RGBA（简化：只返回 RGB）
                    return img[:, :, :3]
                return img
            else:
                raise RenderError(f"不支持的通道数: {image.shape[-1]}")
        else:
            raise RenderError(f"不支持的图像维度: {image.ndim}")
    
    def _apply_colormap(self, data: np.ndarray, colormap: Optional[str] = None) -> np.ndarray:
        """应用颜色映射（继承自基类）"""
        return super()._apply_colormap(data, colormap)
    
    def _figure_to_output(self, fig) -> RenderOutput:
        """将 Matplotlib figure 转换为输出"""
        import matplotlib.pyplot as plt
        
        fig.canvas.draw()
        buf = np.frombuffer(fig.canvas.tostring_rgb(), dtype=np.uint8)
        buf = buf.reshape(fig.canvas.get_width_height()[::-1] + (3,))
        
        width, height = fig.canvas.get_width_height()
        
        # 创建输出
        output = RenderOutput(
            data=fig,
            format="matplotlib",
            width=width,
            height=height,
            dpi=self._style.dpi,
        )
        
        return output
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ImageRenderer":
        """从字典反序列化"""
        style = RenderStyle.from_dict(data.get("style", {}))
        theme_data = data.get("theme")
        theme = RenderTheme.from_dict(theme_data) if theme_data else None
        
        renderer = cls(style=style, theme=theme)
        renderer.set_params(**data.get("params", {}))
        
        return renderer

