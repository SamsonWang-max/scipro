#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SciVis Pro - 专业科研绘图软件
Professional Scientific Visualization Software

主入口文件 / Main Entry Point
"""

import sys
import os
from pathlib import Path

# 确保项目根目录在 Python 路径中
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))


def setup_environment() -> None:
    """设置运行环境"""
    # 设置高 DPI 支持
    os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"
    os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "1"
    
    # 设置 OpenGL 相关
    os.environ["QT_OPENGL"] = "desktop"


def main() -> int:
    """应用程序主入口"""
    setup_environment()
    
    # 导入必须在环境设置之后
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QFont
    
    from src.utils.logger import setup_logger, get_logger
    from src.utils.config import ConfigManager
    from src.ui.main_window import MainWindow
    from src.plugins.plugin_manager import PluginManager
    
    # 初始化日志系统
    setup_logger()
    logger = get_logger(__name__)
    logger.info("=" * 60)
    logger.info("SciVis Pro 启动中...")
    logger.info("=" * 60)
    
    # 创建应用程序实例
    app = QApplication(sys.argv)
    app.setApplicationName("SciVis Pro")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("SciVis Team")
    app.setOrganizationDomain("scivis.pro")
    
    # 设置默认字体
    font = QFont("Microsoft YaHei UI", 10)
    app.setFont(font)
    
    try:
        # 加载配置
        logger.info("加载配置文件...")
        config_manager = ConfigManager()
        config_manager.load()
        logger.info("配置加载完成")
        
        # 加载样式表
        logger.info("加载样式表...")
        stylesheet_path = PROJECT_ROOT / "src" / "resources" / "styles" / "main.qss"
        if stylesheet_path.exists():
            with open(stylesheet_path, "r", encoding="utf-8") as f:
                app.setStyleSheet(f.read())
            logger.info("样式表加载完成")
        else:
            logger.warning(f"样式表文件不存在: {stylesheet_path}")
        
        # 初始化插件系统
        logger.info("初始化插件系统...")
        plugin_manager = PluginManager()
        plugin_manager.discover_plugins()
        plugin_manager.load_enabled_plugins()
        logger.info("插件系统初始化完成")
        
        # 创建并显示主窗口
        logger.info("创建主窗口...")
        try:
            main_window = MainWindow(config_manager, plugin_manager)
            logger.info("主窗口创建成功")
        except Exception as e:
            logger.exception(f"创建主窗口失败: {e}")
            raise
        
        main_window.show()
        logger.info("主窗口已显示")
        
        logger.info("SciVis Pro 启动完成")
        
        # 运行事件循环
        exit_code = app.exec()
        
        # 清理资源
        logger.info("正在关闭...")
        try:
            plugin_manager.unload_all_plugins()
            config_manager.save()
        except Exception as e:
            logger.exception(f"清理资源时出错: {e}")
        
        logger.info("SciVis Pro 已退出")
        return exit_code
        
    except ImportError as e:
        logger.exception(f"导入错误: {e}")
        import traceback
        traceback.print_exc()
        return 1
    except Exception as e:
        logger.exception(f"启动失败: {e}")
        import traceback
        traceback.print_exc()
        # 尝试显示错误对话框
        try:
            from PyQt6.QtWidgets import QMessageBox
            msg = QMessageBox()
            msg.setIcon(QMessageBox.Icon.Critical)
            msg.setWindowTitle("启动错误")
            msg.setText(f"应用启动失败:\n{str(e)}")
            msg.setDetailedText(traceback.format_exc())
            msg.exec()
        except:
            pass
        return 1


if __name__ == "__main__":
    sys.exit(main())

