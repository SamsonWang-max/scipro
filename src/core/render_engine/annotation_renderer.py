"""
标注渲染器
Annotation Renderer

提供边界框、分割掩码、关键点等标注的可视化渲染。
"""

from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np

from .base_renderer import BaseRenderer, RenderOutput, RenderStyle, RenderTheme, RenderError


class AnnotationRenderer(BaseRenderer):
    """
    标注渲染器
    
    支持边界框、分割掩码、关键点、热力图、光流等标注可视化。
    """
    
    def __init__(
        self,
        style: Optional[RenderStyle] = None,
        theme: Optional[RenderTheme] = None,
    ):
        """初始化标注渲染器"""
        super().__init__(style, theme)
    
    def render(
        self,
        image: np.ndarray,
        annotations: Dict[str, Any],
        **kwargs
    ) -> RenderOutput:
        """
        渲染标注
        
        Args:
            image: 背景图像
            annotations: 标注字典
            **kwargs: 额外参数
            
        Returns:
            渲染输出
        """
        import matplotlib.pyplot as plt
        from matplotlib.patches import Rectangle, Circle, FancyBboxPatch
        
        fig, ax = self._create_figure()
        
        # 显示背景图像
        ax.imshow(image, aspect="auto", interpolation="bilinear")
        
        # 渲染各种标注
        if "bboxes" in annotations:
            self._render_bboxes(ax, annotations["bboxes"])
        
        if "masks" in annotations:
            self._render_masks(ax, image, annotations["masks"])
        
        if "keypoints" in annotations:
            self._render_keypoints(ax, annotations["keypoints"])
        
        if "heatmap" in annotations:
            self._render_heatmap(ax, image, annotations["heatmap"])
        
        if "optical_flow" in annotations:
            self._render_optical_flow(ax, annotations["optical_flow"])
        
        if "text" in annotations:
            self._render_text(ax, annotations["text"])
        
        ax.axis("off")
        plt.tight_layout()
        
        return self._figure_to_output(fig)
    
    def _render_bboxes(
        self,
        ax,
        bboxes: List[Dict[str, Any]],
    ) -> None:
        """渲染边界框"""
        from matplotlib.patches import Rectangle
        
        for bbox in bboxes:
            x, y, w, h = bbox["bbox"]
            label = bbox.get("label", "")
            score = bbox.get("score", None)
            category_id = bbox.get("category_id", 0)
            
            # 颜色
            color = bbox.get("color", self._get_category_color(category_id))
            
            # 绘制框
            rect = Rectangle(
                (x, y), w, h,
                linewidth=bbox.get("linewidth", 2),
                edgecolor=color,
                facecolor="none"
            )
            ax.add_patch(rect)
            
            # 标签文本
            text = label
            if score is not None:
                text += f" {score:.2f}"
            
            ax.text(
                x, y - 5,
                text,
                color=color,
                fontsize=self._style.font_size,
                bbox=dict(boxstyle="round,pad=0.3", facecolor="black", alpha=0.7, edgecolor="none")
            )
    
    def _render_masks(
        self,
        ax,
        image: np.ndarray,
        masks: List[Dict[str, Any]],
    ) -> None:
        """渲染分割掩码"""
        import matplotlib.patches as mpatches
        from matplotlib.colors import ListedColormap
        
        # 创建合成掩码
        h, w = image.shape[:2]
        mask_overlay = np.zeros((h, w, 4), dtype=np.float32)
        
        for i, mask_data in enumerate(masks):
            mask = mask_data["mask"]
            label = mask_data.get("label", f"Class {i}")
            category_id = mask_data.get("category_id", i)
            alpha = mask_data.get("alpha", 0.5)
            edge = mask_data.get("edge", True)
            
            color = mask_data.get("color", self._get_category_color(category_id))
            color_rgb = self._hex_to_rgb(color)
            
            # 转换为 RGBA
            if mask.ndim == 3 and mask.shape[-1] > 1:
                mask_binary = mask[:, :, 0] > 0
            else:
                mask_binary = mask > 0
            
            # 应用掩码
            mask_overlay[mask_binary, 0] = color_rgb[0] / 255.0
            mask_overlay[mask_binary, 1] = color_rgb[1] / 255.0
            mask_overlay[mask_binary, 2] = color_rgb[2] / 255.0
            mask_overlay[mask_binary, 3] = alpha
            
            # 边缘高亮
            if edge:
                from scipy import ndimage
                edges = ndimage.binary_dilation(mask_binary) & ~mask_binary
                mask_overlay[edges, 3] = 1.0
        
        # 叠加显示
        ax.imshow(mask_overlay, aspect="auto", interpolation="bilinear")
    
    def _render_keypoints(
        self,
        ax,
        keypoints: List[Dict[str, Any]],
    ) -> None:
        """渲染关键点和骨架"""
        import matplotlib.patches as mpatches
        
        for kp_data in keypoints:
            points = kp_data["points"]  # [(x, y), ...]
            connections = kp_data.get("connections", [])  # [(i, j), ...]
            labels = kp_data.get("labels", [])
            category_id = kp_data.get("category_id", 0)
            
            color = kp_data.get("color", self._get_category_color(category_id))
            
            # 绘制连接
            for i, j in connections:
                if i < len(points) and j < len(points):
                    x1, y1 = points[i]
                    x2, y2 = points[j]
                    ax.plot([x1, x2], [y1, y2], color=color, linewidth=2, alpha=0.7)
            
            # 绘制关键点
            for i, (x, y) in enumerate(points):
                circle = mpatches.Circle(
                    (x, y),
                    radius=5,
                    color=color,
                    fill=True,
                    edgecolor="white",
                    linewidth=1
                )
                ax.add_patch(circle)
                
                # 标签
                if labels and i < len(labels):
                    ax.text(x + 8, y, labels[i], color=color, fontsize=self._style.font_size - 2)
    
    def _render_heatmap(
        self,
        ax,
        image: np.ndarray,
        heatmap_data: Dict[str, Any],
    ) -> None:
        """渲染热力图/注意力图"""
        heatmap = heatmap_data["heatmap"]
        colormap = heatmap_data.get("colormap", "jet")
        alpha = heatmap_data.get("alpha", 0.6)
        
        # 归一化
        if heatmap.ndim == 3:
            heatmap = heatmap[:, :, 0]
        
        heatmap_norm = (heatmap - heatmap.min()) / (heatmap.max() - heatmap.min() + 1e-10)
        
        # 应用颜色映射
        import matplotlib.cm as cm
        cmap = cm.get_cmap(colormap)
        heatmap_colored = cmap(heatmap_norm)
        heatmap_colored[:, :, 3] = alpha  # 设置透明度
        
        # 叠加
        ax.imshow(heatmap_colored, aspect="auto", interpolation="bilinear")
    
    def _render_optical_flow(
        self,
        ax,
        flow_data: Dict[str, Any],
    ) -> None:
        """渲染光流/位移场"""
        flow = flow_data["flow"]  # (H, W, 2) - (dx, dy)
        method = flow_data.get("method", "arrows")  # "arrows" 或 "colorwheel"
        
        if method == "arrows":
            # 箭头图
            h, w = flow.shape[:2]
            step = flow_data.get("step", max(1, min(h, w) // 20))
            
            x = np.arange(0, w, step)
            y = np.arange(0, h, step)
            X, Y = np.meshgrid(x, y)
            
            U = flow[::step, ::step, 0]
            V = flow[::step, ::step, 1]
            
            ax.quiver(X, Y, U, -V, angles="xy", scale_units="xy", scale=1, color="red", width=0.003)
        
        elif method == "colorwheel":
            # 色轮编码
            h, w = flow.shape[:2]
            
            # 计算幅度和方向
            magnitude = np.sqrt(flow[:, :, 0] ** 2 + flow[:, :, 1] ** 2)
            angle = np.arctan2(flow[:, :, 1], flow[:, :, 0])
            
            # 归一化
            magnitude_norm = magnitude / (magnitude.max() + 1e-10)
            
            # 转换为 HSV
            import matplotlib.colors as mcolors
            
            hsv = np.zeros((h, w, 3))
            hsv[:, :, 0] = (angle + np.pi) / (2 * np.pi)  # 色调
            hsv[:, :, 1] = 1.0  # 饱和度
            hsv[:, :, 2] = magnitude_norm  # 亮度
            
            rgb = mcolors.hsv_to_rgb(hsv)
            ax.imshow(rgb, aspect="auto", interpolation="bilinear")
    
    def _render_text(
        self,
        ax,
        text_data: List[Dict[str, Any]],
    ) -> None:
        """渲染文字标注"""
        for txt_info in text_data:
            x, y = txt_info["position"]
            text = txt_info["text"]
            fontsize = txt_info.get("fontsize", self._style.font_size)
            color = txt_info.get("color", self._style.fg_color)
            
            # 处理中文字体
            font_prop = None
            if self._needs_chinese_font(text):
                font_prop = self._get_chinese_font_prop()
            
            ax.text(
                x, y,
                text,
                color=color,
                fontsize=fontsize,
                fontproperties=font_prop,
                bbox=dict(
                    boxstyle="round,pad=0.3",
                    facecolor="white",
                    alpha=0.8,
                    edgecolor="none"
                )
            )
    
    def _get_category_color(self, category_id: int) -> str:
        """获取类别颜色"""
        if self._theme and self._theme.color_palette:
            colors = self._theme.color_palette
            return colors[category_id % len(colors)]
        
        # 默认颜色
        default_colors = [
            "#FF0000", "#00FF00", "#0000FF", "#FFFF00", "#FF00FF",
            "#00FFFF", "#FFA500", "#800080", "#FFC0CB", "#A52A2A"
        ]
        return default_colors[category_id % len(default_colors)]
    
    def _hex_to_rgb(self, hex_color: str) -> Tuple[int, int, int]:
        """十六进制颜色转 RGB"""
        hex_color = hex_color.lstrip("#")
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def _needs_chinese_font(self, text: str) -> bool:
        """检查是否需要中文字体"""
        for char in text:
            if '\u4e00' <= char <= '\u9fff':
                return True
        return False
    
    def _get_chinese_font_prop(self):
        """获取中文字体属性"""
        try:
            from matplotlib import font_manager
            import platform
            
            system = platform.system()
            
            if system == "Windows":
                font_paths = [
                    "C:/Windows/Fonts/simhei.ttf",
                    "C:/Windows/Fonts/msyh.ttc",
                    "C:/Windows/Fonts/simsun.ttc",
                ]
            elif system == "Darwin":  # macOS
                font_paths = [
                    "/System/Library/Fonts/STHeiti Light.ttc",
                    "/System/Library/Fonts/PingFang.ttc",
                ]
            else:  # Linux
                font_paths = [
                    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                ]
            
            for font_path in font_paths:
                import os
                if os.path.exists(font_path):
                    return font_manager.FontProperties(fname=font_path)
            
            # 回退到默认
            return None
        except Exception:
            return None
    
    def _figure_to_output(self, fig) -> RenderOutput:
        """将 figure 转换为输出"""
        fig.canvas.draw()
        width, height = fig.canvas.get_width_height()
        
        return RenderOutput(
            data=fig,
            format="matplotlib",
            width=width,
            height=height,
            dpi=self._style.dpi,
        )
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AnnotationRenderer":
        """从字典反序列化"""
        style = RenderStyle.from_dict(data.get("style", {}))
        theme_data = data.get("theme")
        theme = RenderTheme.from_dict(theme_data) if theme_data else None
        
        renderer = cls(style=style, theme=theme)
        renderer.set_params(**data.get("params", {}))
        
        return renderer

