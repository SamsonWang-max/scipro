"""
图表渲染器
Chart Renderer

基于 Matplotlib 的图表可视化渲染。
"""

from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np

from .base_renderer import BaseRenderer, RenderOutput, RenderStyle, RenderTheme, RenderError


class ChartRenderer(BaseRenderer):
    """
    图表渲染器
    
    提供折线图、柱状图、散点图、箱线图、热力图等各种图表渲染。
    """
    
    def __init__(
        self,
        style: Optional[RenderStyle] = None,
        theme: Optional[RenderTheme] = None,
    ):
        """初始化图表渲染器"""
        super().__init__(style, theme)
    
    def render(
        self,
        data: Any,
        chart_type: str = "line",
        **kwargs
    ) -> RenderOutput:
        """
        渲染图表
        
        Args:
            data: 图表数据
            chart_type: 图表类型
            **kwargs: 额外参数
            
        Returns:
            渲染输出
        """
        if chart_type == "line":
            return self._render_line(data, **kwargs)
        elif chart_type == "bar":
            return self._render_bar(data, **kwargs)
        elif chart_type == "scatter":
            return self._render_scatter(data, **kwargs)
        elif chart_type == "box":
            return self._render_box(data, **kwargs)
        elif chart_type == "violin":
            return self._render_violin(data, **kwargs)
        elif chart_type == "heatmap":
            return self._render_heatmap(data, **kwargs)
        elif chart_type == "roc":
            return self._render_roc(data, **kwargs)
        elif chart_type == "pr":
            return self._render_pr(data, **kwargs)
        elif chart_type == "radar":
            return self._render_radar(data, **kwargs)
        elif chart_type == "histogram":
            return self._render_histogram(data, **kwargs)
        else:
            raise RenderError(f"未知的图表类型: {chart_type}")
    
    def _render_line(
        self,
        data: Dict[str, Any],
        **kwargs
    ) -> RenderOutput:
        """渲染折线图"""
        import matplotlib.pyplot as plt
        
        fig, ax = self._create_figure()
        
        x = data.get("x")
        y = data.get("y")  # 可以是数组或列表的数组
        
        labels = data.get("labels", [])
        confidence_intervals = data.get("confidence_intervals", None)
        
        if isinstance(y, list) and len(y) > 0 and isinstance(y[0], (list, np.ndarray)):
            # 多条曲线
            colors = self._theme.color_palette if self._theme else None
            
            for i, y_data in enumerate(y):
                label = labels[i] if i < len(labels) else f"Series {i+1}"
                color = colors[i % len(colors)] if colors else None
                
                ax.plot(x, y_data, label=label, color=color, linewidth=self._style.line_width)
                
                # 置信区间
                if confidence_intervals and i < len(confidence_intervals):
                    ci = confidence_intervals[i]
                    ax.fill_between(x, ci[0], ci[1], alpha=0.3, color=color)
        else:
            # 单条曲线
            ax.plot(x, y, linewidth=self._style.line_width)
        
        ax.set_xlabel(data.get("xlabel", ""), color=self._style.fg_color)
        ax.set_ylabel(data.get("ylabel", ""), color=self._style.fg_color)
        ax.set_title(data.get("title", ""), color=self._style.fg_color, fontsize=self._style.font_size)
        
        if labels:
            ax.legend()
        
        if self._style.grid:
            ax.grid(alpha=self._style.grid_alpha)
        
        ax.tick_params(colors=self._style.fg_color)
        plt.tight_layout()
        
        return self._figure_to_output(fig)
    
    def _render_bar(
        self,
        data: Dict[str, Any],
        **kwargs
    ) -> RenderOutput:
        """渲染柱状图"""
        import matplotlib.pyplot as plt
        
        fig, ax = self._create_figure()
        
        x = data.get("x")
        y = data.get("y")
        labels = data.get("labels", [])
        group_labels = data.get("group_labels", [])
        
        if isinstance(y, list) and len(y) > 0 and isinstance(y[0], (list, np.ndarray)):
            # 分组柱状图
            x_pos = np.arange(len(x))
            width = 0.8 / len(y)
            
            colors = self._theme.color_palette if self._theme else None
            
            for i, y_data in enumerate(y):
                offset = (i - len(y) / 2 + 0.5) * width
                label = group_labels[i] if i < len(group_labels) else f"Group {i+1}"
                color = colors[i % len(colors)] if colors else None
                
                ax.bar(x_pos + offset, y_data, width, label=label, color=color, alpha=self._style.alpha)
        else:
            # 单组柱状图
            ax.bar(x, y, alpha=self._style.alpha)
        
        ax.set_xlabel(data.get("xlabel", ""), color=self._style.fg_color)
        ax.set_ylabel(data.get("ylabel", ""), color=self._style.fg_color)
        ax.set_title(data.get("title", ""), color=self._style.fg_color, fontsize=self._style.font_size)
        
        if labels:
            ax.set_xticks(x)
            ax.set_xticklabels(labels, color=self._style.fg_color)
        
        if group_labels:
            ax.legend()
        
        if self._style.grid:
            ax.grid(axis="y", alpha=self._style.grid_alpha)
        
        ax.tick_params(colors=self._style.fg_color)
        plt.tight_layout()
        
        return self._figure_to_output(fig)
    
    def _render_scatter(
        self,
        data: Dict[str, Any],
        **kwargs
    ) -> RenderOutput:
        """渲染散点图"""
        import matplotlib.pyplot as plt
        
        fig, ax = self._create_figure()
        
        x = data.get("x")
        y = data.get("y")
        c = data.get("c", None)  # 颜色/密度
        s = data.get("s", self._style.marker_size)  # 大小
        trend_line = data.get("trend_line", False)
        
        scatter = ax.scatter(x, y, c=c, s=s, alpha=self._style.alpha, cmap=self._style.colormap)
        
        # 趋势线
        if trend_line:
            z = np.polyfit(x, y, 1)
            p = np.poly1d(z)
            ax.plot(x, p(x), "r--", alpha=0.7, linewidth=2, label="Trend")
            ax.legend()
        
        if c is not None:
            plt.colorbar(scatter, ax=ax)
        
        ax.set_xlabel(data.get("xlabel", ""), color=self._style.fg_color)
        ax.set_ylabel(data.get("ylabel", ""), color=self._style.fg_color)
        ax.set_title(data.get("title", ""), color=self._style.fg_color, fontsize=self._style.font_size)
        
        if self._style.grid:
            ax.grid(alpha=self._style.grid_alpha)
        
        ax.tick_params(colors=self._style.fg_color)
        plt.tight_layout()
        
        return self._figure_to_output(fig)
    
    def _render_box(
        self,
        data: Dict[str, Any],
        **kwargs
    ) -> RenderOutput:
        """渲染箱线图"""
        import matplotlib.pyplot as plt
        
        fig, ax = self._create_figure()
        
        data_list = data.get("data")  # 列表的列表
        labels = data.get("labels", [])
        
        bp = ax.boxplot(data_list, labels=labels, patch_artist=True)
        
        # 设置颜色
        colors = self._theme.color_palette if self._theme else None
        for i, patch in enumerate(bp["boxes"]):
            color = colors[i % len(colors)] if colors else "lightblue"
            patch.set_facecolor(color)
            patch.set_alpha(self._style.alpha)
        
        ax.set_ylabel(data.get("ylabel", ""), color=self._style.fg_color)
        ax.set_title(data.get("title", ""), color=self._style.fg_color, fontsize=self._style.font_size)
        
        if self._style.grid:
            ax.grid(axis="y", alpha=self._style.grid_alpha)
        
        ax.tick_params(colors=self._style.fg_color)
        plt.tight_layout()
        
        return self._figure_to_output(fig)
    
    def _render_violin(
        self,
        data: Dict[str, Any],
        **kwargs
    ) -> RenderOutput:
        """渲染小提琴图"""
        import matplotlib.pyplot as plt
        
        fig, ax = self._create_figure()
        
        data_list = data.get("data")
        labels = data.get("labels", [])
        
        parts = ax.violinplot(data_list, positions=range(len(data_list)), showmeans=True)
        
        # 设置颜色
        colors = self._theme.color_palette if self._theme else None
        for i, pc in enumerate(parts["bodies"]):
            color = colors[i % len(colors)] if colors else "lightblue"
            pc.set_facecolor(color)
            pc.set_alpha(self._style.alpha)
        
        ax.set_xticks(range(len(labels)))
        ax.set_xticklabels(labels, color=self._style.fg_color)
        ax.set_ylabel(data.get("ylabel", ""), color=self._style.fg_color)
        ax.set_title(data.get("title", ""), color=self._style.fg_color, fontsize=self._style.font_size)
        
        if self._style.grid:
            ax.grid(axis="y", alpha=self._style.grid_alpha)
        
        ax.tick_params(colors=self._style.fg_color)
        plt.tight_layout()
        
        return self._figure_to_output(fig)
    
    def _render_heatmap(
        self,
        data: Dict[str, Any],
        **kwargs
    ) -> RenderOutput:
        """渲染热力图/混淆矩阵"""
        import matplotlib.pyplot as plt
        
        fig, ax = self._create_figure()
        
        matrix = data.get("matrix")
        xlabels = data.get("xlabels", [])
        ylabels = data.get("ylabels", [])
        annotate = data.get("annotate", False)
        
        im = ax.imshow(matrix, cmap=self._style.colormap, aspect="auto")
        
        # 标签
        if xlabels:
            ax.set_xticks(range(len(xlabels)))
            ax.set_xticklabels(xlabels, rotation=45, ha="right", color=self._style.fg_color)
        
        if ylabels:
            ax.set_yticks(range(len(ylabels)))
            ax.set_yticklabels(ylabels, color=self._style.fg_color)
        
        # 标注数值
        if annotate:
            for i in range(matrix.shape[0]):
                for j in range(matrix.shape[1]):
                    text = ax.text(
                        j, i, f"{matrix[i, j]:.2f}",
                        ha="center", va="center",
                        color="white" if matrix[i, j] > matrix.max() / 2 else "black"
                    )
        
        plt.colorbar(im, ax=ax)
        ax.set_title(data.get("title", ""), color=self._style.fg_color, fontsize=self._style.font_size)
        
        plt.tight_layout()
        
        return self._figure_to_output(fig)
    
    def _render_roc(
        self,
        data: Dict[str, Any],
        **kwargs
    ) -> RenderOutput:
        """渲染 ROC 曲线"""
        import matplotlib.pyplot as plt
        
        fig, ax = self._create_figure()
        
        fpr = data.get("fpr")
        tpr = data.get("tpr")
        auc = data.get("auc", None)
        labels = data.get("labels", [])
        
        if isinstance(fpr, list):
            # 多条曲线
            colors = self._theme.color_palette if self._theme else None
            
            for i, (f, t) in enumerate(zip(fpr, tpr)):
                label = labels[i] if i < len(labels) else f"ROC {i+1}"
                auc_val = auc[i] if auc and i < len(auc) else None
                color = colors[i % len(colors)] if colors else None
                
                label_text = label
                if auc_val is not None:
                    label_text += f" (AUC = {auc_val:.3f})"
                
                ax.plot(f, t, label=label_text, color=color, linewidth=self._style.line_width)
        else:
            # 单条曲线
            label = f"ROC"
            if auc:
                label += f" (AUC = {auc:.3f})"
            ax.plot(fpr, tpr, label=label, linewidth=self._style.line_width)
        
        # 对角线
        ax.plot([0, 1], [0, 1], "k--", alpha=0.5, label="Random")
        
        ax.set_xlabel("False Positive Rate", color=self._style.fg_color)
        ax.set_ylabel("True Positive Rate", color=self._style.fg_color)
        ax.set_title(data.get("title", "ROC Curve"), color=self._style.fg_color, fontsize=self._style.font_size)
        ax.legend()
        ax.set_xlim([0, 1])
        ax.set_ylim([0, 1])
        
        if self._style.grid:
            ax.grid(alpha=self._style.grid_alpha)
        
        ax.tick_params(colors=self._style.fg_color)
        plt.tight_layout()
        
        return self._figure_to_output(fig)
    
    def _render_pr(
        self,
        data: Dict[str, Any],
        **kwargs
    ) -> RenderOutput:
        """渲染 PR 曲线"""
        import matplotlib.pyplot as plt
        
        fig, ax = self._create_figure()
        
        precision = data.get("precision")
        recall = data.get("recall")
        ap = data.get("ap", None)  # Average Precision
        
        if isinstance(precision, list):
            # 多条曲线
            colors = self._theme.color_palette if self._theme else None
            
            for i, (p, r) in enumerate(zip(precision, recall)):
                label = f"PR {i+1}"
                ap_val = ap[i] if ap and i < len(ap) else None
                color = colors[i % len(colors)] if colors else None
                
                label_text = label
                if ap_val is not None:
                    label_text += f" (AP = {ap_val:.3f})"
                
                ax.plot(r, p, label=label_text, color=color, linewidth=self._style.line_width)
        else:
            label = "PR"
            if ap:
                label += f" (AP = {ap:.3f})"
            ax.plot(recall, precision, label=label, linewidth=self._style.line_width)
        
        ax.set_xlabel("Recall", color=self._style.fg_color)
        ax.set_ylabel("Precision", color=self._style.fg_color)
        ax.set_title(data.get("title", "PR Curve"), color=self._style.fg_color, fontsize=self._style.font_size)
        ax.legend()
        ax.set_xlim([0, 1])
        ax.set_ylim([0, 1])
        
        if self._style.grid:
            ax.grid(alpha=self._style.grid_alpha)
        
        ax.tick_params(colors=self._style.fg_color)
        plt.tight_layout()
        
        return self._figure_to_output(fig)
    
    def _render_radar(
        self,
        data: Dict[str, Any],
        **kwargs
    ) -> RenderOutput:
        """渲染雷达图"""
        import matplotlib.pyplot as plt
        import math
        
        fig, ax = self._create_figure()
        ax = plt.subplot(111, projection="polar")
        
        categories = data.get("categories", [])
        values = data.get("values")  # 可以是单组或多组
        
        angles = [n / len(categories) * 2 * math.pi for n in range(len(categories))]
        angles += angles[:1]  # 闭合
        
        if isinstance(values, list) and len(values) > 0 and isinstance(values[0], (list, np.ndarray)):
            # 多组数据
            colors = self._theme.color_palette if self._theme else None
            labels = data.get("labels", [])
            
            for i, vals in enumerate(values):
                vals_list = list(vals) + [vals[0]]  # 闭合
                color = colors[i % len(colors)] if colors else None
                label = labels[i] if i < len(labels) else f"Series {i+1}"
                
                ax.plot(angles, vals_list, "o-", linewidth=self._style.line_width, label=label, color=color)
                ax.fill(angles, vals_list, alpha=0.25, color=color)
        else:
            # 单组数据
            values_list = list(values) + [values[0]]
            ax.plot(angles, values_list, "o-", linewidth=self._style.line_width)
            ax.fill(angles, values_list, alpha=0.25)
        
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(categories, color=self._style.fg_color)
        ax.set_ylim(0, 1)
        
        if isinstance(values, list) and len(values) > 0 and isinstance(values[0], (list, np.ndarray)):
            ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1))
        
        ax.set_title(data.get("title", ""), color=self._style.fg_color, fontsize=self._style.font_size, pad=20)
        
        plt.tight_layout()
        
        return self._figure_to_output(fig)
    
    def _render_histogram(
        self,
        data: Dict[str, Any],
        **kwargs
    ) -> RenderOutput:
        """渲染直方图"""
        import matplotlib.pyplot as plt
        
        fig, ax = self._create_figure()
        
        values = data.get("values")
        bins = data.get("bins", 30)
        density = data.get("density", False)
        
        if isinstance(values, list) and len(values) > 0 and isinstance(values[0], (list, np.ndarray)):
            # 多个直方图
            colors = self._theme.color_palette if self._theme else None
            labels = data.get("labels", [])
            
            for i, vals in enumerate(values):
                label = labels[i] if i < len(labels) else f"Series {i+1}"
                color = colors[i % len(colors)] if colors else None
                
                ax.hist(vals, bins=bins, density=density, label=label, alpha=self._style.alpha, color=color)
        else:
            ax.hist(values, bins=bins, density=density, alpha=self._style.alpha)
        
        ax.set_xlabel(data.get("xlabel", ""), color=self._style.fg_color)
        ax.set_ylabel(data.get("ylabel", "Frequency" if not density else "Density"), color=self._style.fg_color)
        ax.set_title(data.get("title", ""), color=self._style.fg_color, fontsize=self._style.font_size)
        
        if isinstance(values, list) and len(values) > 0 and isinstance(values[0], (list, np.ndarray)):
            ax.legend()
        
        if self._style.grid:
            ax.grid(alpha=self._style.grid_alpha)
        
        ax.tick_params(colors=self._style.fg_color)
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
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ChartRenderer":
        """从字典反序列化"""
        style = RenderStyle.from_dict(data.get("style", {}))
        theme_data = data.get("theme")
        theme = RenderTheme.from_dict(theme_data) if theme_data else None
        
        renderer = cls(style=style, theme=theme)
        renderer.set_params(**data.get("params", {}))
        
        return renderer

