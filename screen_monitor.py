#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
屏幕监控模块
"""
import cv2 
import mss
import numpy as np
from PIL import Image
import logging
import pygetwindow as gw

logger = logging.getLogger(__name__)

class ScreenMonitor:
    """屏幕监控类"""
    
    def __init__(self, config_manager):
        """初始化屏幕监控器"""
        self.config_manager = config_manager
        self.sct = mss.mss()
        # 从配置中获取屏幕区域
        self.monitor = self._get_monitor_config()
        logger.info(f"初始化屏幕监控器，监控区域: {self.monitor}")
    
    def _get_monitor_config(self):
        """获取监控区域配置"""
        # 尝试自动检测Minecraft游戏窗口
        minecraft_window = self._find_minecraft_window()
        if minecraft_window:
            logger.info(f"自动检测到Minecraft游戏窗口: {minecraft_window}")
            return minecraft_window
        
        # 尝试从配置文件读取游戏窗口位置
        region_str = self.config_manager.get('Screen', 'region', fallback=None)
        if region_str:
            try:
                region = list(map(int, region_str.split(',')))
                if len(region) == 4:
                    # 使用配置的区域
                    monitor = {
                        "top": region[0],
                        "left": region[1],
                        "width": region[2],
                        "height": region[3]
                    }
                    logger.info(f"使用配置文件中的区域: {monitor}")
                    return monitor
            except Exception as e:
                logger.error(f"解析区域配置失败: {e}")
        
        # 默认监控整个屏幕
        logger.info("使用默认区域: 整个主显示器")
        return self.sct.monitors[1]  # 1表示主显示器
    
    def _find_minecraft_window(self):
        """自动查找Minecraft游戏窗口"""
        try:
            # 尝试使用pygetwindow的getWindowsWithTitle方法
            # 注意：不同版本的pygetwindow API可能不同
            try:
                # 尝试查找标题包含Minecraft的窗口
                minecraft_windows = gw.getWindowsWithTitle('Minecraft')
                if minecraft_windows:
                    for window in minecraft_windows:
                        if hasattr(window, 'visible') and getattr(window, 'visible', True):
                            if hasattr(window, 'width') and hasattr(window, 'height'):
                                monitor = {
                                    "top": window.top,
                                    "left": window.left,
                                    "width": window.width,
                                    "height": window.height
                                }
                                if monitor['width'] > 100 and monitor['height'] > 100:
                                    logger.info(f"通过pygetwindow找到Minecraft窗口: {monitor}")
                                    return monitor
                
                # 尝试查找标题包含Java的窗口
                java_windows = gw.getWindowsWithTitle('Java')
                if java_windows:
                    for window in java_windows:
                        if hasattr(window, 'visible') and getattr(window, 'visible', True):
                            if hasattr(window, 'width') and hasattr(window, 'height'):
                                monitor = {
                                    "top": window.top,
                                    "left": window.left,
                                    "width": window.width,
                                    "height": window.height
                                }
                                if monitor['width'] > 100 and monitor['height'] > 100:
                                    logger.info(f"通过pygetwindow找到Java窗口: {monitor}")
                                    return monitor
                
            except Exception as e:
                logger.debug(f"使用pygetwindow API失败: {e}")
                # 尝试其他方法
                pass
            
            # 根据操作系统使用不同的方法
            import platform
            os_name = platform.system()
            
            if os_name == 'Darwin':  # macOS
                try:
                    logger.info("在macOS上尝试查找Minecraft窗口")
                    # 使用Quartz框架获取窗口信息
                    import Quartz
                    from AppKit import NSWorkspace
                    
                    # 获取所有运行中的应用程序
                    running_apps = NSWorkspace.sharedWorkspace().runningApplications()

                    for app in running_apps:
                        app_name = app.localizedName().lower()
                        if 'java' in app_name :
                            # 获取应用程序的进程ID
                            pid = app.processIdentifier()
                            # 检查内存占用是否大于1GB
                            try:
                                import psutil
                                process = psutil.Process(pid)
                                memory = process.memory_info().rss
                                logger.info(f"Java进程 {pid} 内存占用: {memory / (1024 * 1024):.2f} MB")
                                if memory < 512 * 1024 * 1024:
                                    continue
                            except Exception as e:
                                logger.debug(f"无法获取进程 {pid} 内存信息: {e}")
                            # 使用Quartz获取窗口列表
                            window_list = Quartz.CGWindowListCopyWindowInfo(
                                Quartz.kCGNullWindowID,
                                Quartz.kCGNullWindowID
                            )
                            
                            for window_info in window_list:
                                window_pid = window_info.get('kCGWindowOwnerPID', 0)
                                if window_pid == pid:
                                    # 获取窗口位置和大小
                                    bounds = window_info.get('kCGWindowBounds', {})
                                    x = bounds.get('X', 0)
                                    y = bounds.get('Y', 0)
                                    width = bounds.get('Width', 0)
                                    height = bounds.get('Height', 0)
                                    
                                    # 确保窗口大小合理
                                    if width > 100 and height > 100:
                                        monitor = {
                                            "top": y,
                                            "left": x,
                                            "width": width,
                                            "height": height
                                        }
                                        logger.info(f"通过Quartz找到Minecraft窗口: {monitor} {app_name}")
                                        return monitor
                except Exception as e:
                    logger.debug(f"macOS窗口查找失败: {e}")
                    logger.info("macOS窗口查找: 使用配置文件或默认设置")
            
            elif os_name == 'Windows':
                try:
                    # 尝试使用win32gui
                    import win32gui
                    
                    def callback(hwnd, windows):
                        if win32gui.IsWindowVisible(hwnd):
                            title = win32gui.GetWindowText(hwnd)
                            if title:
                                windows.append((hwnd, title))
                        return True
                    
                    windows = []
                    win32gui.EnumWindows(callback, windows)
                    
                    for hwnd, title in windows:
                        title_lower = title.lower()
                        if 'minecraft' in title_lower or 'java' in title_lower:
                            # 获取窗口位置和大小
                            rect = win32gui.GetWindowRect(hwnd)
                            left, top, right, bottom = rect
                            width = right - left
                            height = bottom - top
                            
                            if width > 100 and height > 100:
                                monitor = {
                                    "top": top,
                                    "left": left,
                                    "width": width,
                                    "height": height
                                }
                                logger.info(f"通过win32gui找到窗口: {monitor}")
                                return monitor
                except Exception as e:
                    logger.debug(f"使用win32gui失败: {e}")
                    # 继续使用默认方法
                    pass
            
            logger.info("未找到Minecraft游戏窗口，使用配置文件或默认设置")
            return None
        except Exception as e:
            logger.error(f"查找Minecraft窗口失败: {e}")
            return None
    
    def capture(self):
        """捕获屏幕图像（优化：直接使用numpy数组，避免中间转换）"""
        try:
            # 使用mss捕获屏幕
            screenshot = self.sct.grab(self.monitor)
            
            # 优化：直接转换为numpy数组，避免PIL Image中间转换
            # mss返回的是BGRA格式，直接转换为numpy数组
            img_array = np.array(screenshot)
            
            # 转换BGRA到BGR（去除alpha通道）
            img_array = cv2.cvtColor(img_array, cv2.COLOR_BGRA2BGR)
            
            return img_array
        except Exception as e:
            logger.error(f"屏幕捕获失败: {e}")
            return None
