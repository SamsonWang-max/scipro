"""
组合渲染器
Composite Renderer

支持多渲染器组合、分层渲染管理、Z-order 控制。
"""

from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np

from .base_renderer import BaseRenderer, RenderOutput, RenderStyle, RenderTheme, RenderError


class Layer:
    """渲染层"""
    
    def __init__(
        self,
        renderer: BaseRenderer,
        z_order: int = 0,
        visible: bool = True,
        opacity: float = 1.0,
        name: Optional[str] = None,
    ):
        """
        初始化层
        
        Args:
            renderer: 渲染器
            z_order: Z 顺序（越大越靠上）
            visible: 是否可见
            opacity: 透明度
            name: 层名称
        """
        self.renderer = renderer
        self.z_order = z_order
        self.visible = visible
        self.opacity = opacity
        self.name = name or f"Layer_{z_order}"


class CompositeRenderer(BaseRenderer):
    """
    组合渲染器
    
    支持多个渲染器的组合和分层渲染。
    """
    
    def __init__(
        self,
        style: Optional[RenderStyle] = None,
        theme: Optional[RenderTheme] = None,
        coordinate_system: str = "image",  # "image" 或 "normalized"
    ):
        """
        初始化组合渲染器
        
        Args:
            style: 渲染样式
            theme: 渲染主题
            coordinate_system: 坐标系统
        """
        super().__init__(style, theme)
        self._layers: List[Layer] = []
        self._coordinate_system = coordinate_system
    
    def add_layer(
        self,
        renderer: BaseRenderer,
        z_order: int = 0,
        visible: bool = True,
        opacity: float = 1.0,
        name: Optional[str] = None,
    ) -> str:
        """
        添加渲染层
        
        Args:
            renderer: 渲染器
            z_order: Z 顺序
            visible: 是否可见
            opacity: 透明度
            name: 层名称
            
        Returns:
            层名称
        """
        layer = Layer(renderer, z_order, visible, opacity, name)
        self._layers.append(layer)
        
        # 按 Z-order 排序
        self._layers.sort(key=lambda l: l.z_order)
        
        return layer.name
    
    def remove_layer(self, name: str) -> bool:
        """
        移除层
        
        Args:
            name: 层名称
            
        Returns:
            是否成功
        """
        for i, layer in enumerate(self._layers):
            if layer.name == name:
                del self._layers[i]
                return True
        return False
    
    def set_layer_visible(self, name: str, visible: bool) -> bool:
        """设置层可见性"""
        for layer in self._layers:
            if layer.name == name:
                layer.visible = visible
                return True
        return False
    
    def set_layer_opacity(self, name: str, opacity: float) -> bool:
        """设置层透明度"""
        for layer in self._layers:
            if layer.name == name:
                layer.opacity = opacity
                return True
        return False
    
    def set_layer_z_order(self, name: str, z_order: int) -> bool:
        """设置层 Z 顺序"""
        for layer in self._layers:
            if layer.name == name:
                layer.z_order = z_order
                # 重新排序
                self._layers.sort(key=lambda l: l.z_order)
                return True
        return False
    
    def get_layer(self, name: str) -> Optional[Layer]:
        """获取层"""
        for layer in self._layers:
            if layer.name == name:
                return layer
        return None
    
    def get_all_layers(self) -> List[Layer]:
        """获取所有层"""
        return self._layers.copy()
    
    def render(
        self,
        data: Any,
        **kwargs
    ) -> RenderOutput:
        """
        组合渲染
        
        Args:
            data: 数据（可以是字典，包含每层的数据）
            **kwargs: 额外参数
            
        Returns:
            组合渲染输出
        """
        import matplotlib.pyplot as plt
        
        if not self._layers:
            raise RenderError("没有可渲染的层")
        
        # 创建画布
        fig, ax = self._create_figure()
        
        # 获取第一个层的输出尺寸作为基准
        first_layer = self._layers[0]
        if first_layer.visible:
            # 获取第一个层的渲染结果
            layer_data = data if not isinstance(data, dict) else data.get(first_layer.name, data)
            first_output = first_layer.renderer.render(layer_data, **kwargs)
            
            # 转换为数组
            if first_output.format == "matplotlib":
                # 需要从 figure 提取
                first_fig = first_output.data
                first_fig.canvas.draw()
                base_image = np.frombuffer(
                    first_fig.canvas.tostring_rgb(),
                    dtype=np.uint8
                ).reshape(first_fig.canvas.get_width_height()[::-1] + (3,))
                plt.close(first_fig)
            else:
                base_image = first_output.to_numpy()
            
            # 设置透明度
            if first_layer.opacity < 1.0:
                base_image = base_image.astype(np.float32) * first_layer.opacity
            
            # 显示基础图像
            ax.imshow(base_image, aspect="auto", interpolation="bilinear")
        else:
            # 创建空白画布
            base_image = np.ones((800, 600, 3), dtype=np.uint8) * 255
            ax.imshow(base_image, aspect="auto")
        
        # 叠加其他层
        for layer in self._layers[1:]:
            if not layer.visible:
                continue
            
            # 渲染层
            layer_data = data if not isinstance(data, dict) else data.get(layer.name, data)
            layer_output = layer.renderer.render(layer_data, **kwargs)
            
            # 转换为数组
            if layer_output.format == "matplotlib":
                layer_fig = layer_output.data
                layer_fig.canvas.draw()
                layer_image = np.frombuffer(
                    layer_fig.canvas.tostring_rgb(),
                    dtype=np.uint8
                ).reshape(layer_fig.canvas.get_width_height()[::-1] + (3,))
                plt.close(layer_fig)
            else:
                layer_image = layer_output.to_numpy()
            
            # 调整大小以匹配
            if layer_image.shape[:2] != base_image.shape[:2]:
                from PIL import Image
                import cv2
                
                layer_pil = Image.fromarray(layer_image)
                layer_pil = layer_pil.resize((base_image.shape[1], base_image.shape[0]))
                layer_image = np.array(layer_pil)
            
            # 应用透明度并叠加
            if layer.opacity < 1.0:
                layer_image = layer_image.astype(np.float32) * layer.opacity
                base_image = base_image.astype(np.float32) * (1 - layer.opacity)
            
            # 叠加
            if layer_image.dtype != base_image.dtype:
                layer_image = layer_image.astype(base_image.dtype)
            
            # Alpha 混合
            if layer_image.shape[2] == 4:
                alpha = layer_image[:, :, 3:4] / 255.0
                layer_rgb = layer_image[:, :, :3]
                base_image = (1 - alpha) * base_image + alpha * layer_rgb
            else:
                if layer.opacity < 1.0:
                    base_image = (base_image.astype(np.float32) + layer_image.astype(np.float32)).clip(0, 255).astype(np.uint8)
                else:
                    base_image = layer_image
        
        # 更新显示
        ax.clear()
        ax.imshow(base_image, aspect="auto", interpolation="bilinear")
        ax.axis("off")
        plt.tight_layout()
        
        return self._figure_to_output(fig)
    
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
    
    def clear_layers(self) -> None:
        """清空所有层"""
        self._layers.clear()
    
    def to_dict(self) -> Dict[str, Any]:
        """序列化为字典"""
        base_dict = super().to_dict()
        base_dict.update({
            "layers": [
                {
                    "name": layer.name,
                    "z_order": layer.z_order,
                    "visible": layer.visible,
                    "opacity": layer.opacity,
                    "renderer": layer.renderer.to_dict(),
                }
                for layer in self._layers
            ],
            "coordinate_system": self._coordinate_system,
        })
        return base_dict
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CompositeRenderer":
        """从字典反序列化"""
        from . import ImageRenderer, AnnotationRenderer, ChartRenderer
        
        style = RenderStyle.from_dict(data.get("style", {}))
        theme_data = data.get("theme")
        theme = RenderTheme.from_dict(theme_data) if theme_data else None
        
        renderer = cls(
            style=style,
            theme=theme,
            coordinate_system=data.get("coordinate_system", "image"),
        )
        
        # 恢复层
        renderer_map = {
            "ImageRenderer": ImageRenderer,
            "AnnotationRenderer": AnnotationRenderer,
            "ChartRenderer": ChartRenderer,
        }
        
        for layer_data in data.get("layers", []):
            renderer_type = layer_data["renderer"].get("__class__")
            if renderer_type and renderer_type in renderer_map:
                layer_renderer = renderer_map[renderer_type].from_dict(layer_data["renderer"])
                renderer.add_layer(
                    layer_renderer,
                    z_order=layer_data["z_order"],
                    visible=layer_data["visible"],
                    opacity=layer_data["opacity"],
                    name=layer_data["name"],
                )
        
        renderer.set_params(**data.get("params", {}))
        
        return renderer

