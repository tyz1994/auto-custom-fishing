#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
输入控制模块
"""

import time
import random
from pynput.mouse import Controller, Button
import logging

logger = logging.getLogger(__name__)

class InputController:
    """输入控制类"""
    
    def __init__(self):
        """初始化输入控制器"""
        self.mouse = Controller()
        logger.info("初始化输入控制器")
    
    def right_click(self):
        """执行鼠标右键点击"""
        try:
            # 添加随机延迟，模拟人类操作
            time.sleep(random.uniform(0.05, 0.15))
            # 执行右键点击
            self.mouse.press(Button.right)
            time.sleep(random.uniform(0.05, 0.1))
            self.mouse.release(Button.right)
            logger.info("执行右键点击")
        except Exception as e:
            logger.error(f"右键点击失败: {e}")
    
    def left_click(self):
        """执行鼠标左键点击"""
        try:
            # 添加随机延迟，模拟人类操作
            time.sleep(random.uniform(0.05, 0.15))
            # 执行左键点击
            self.mouse.press(Button.left)
            time.sleep(random.uniform(0.05, 0.1))
            self.mouse.release(Button.left)
            logger.info("执行左键点击")
        except Exception as e:
            logger.error(f"左键点击失败: {e}")
    
    def move_mouse(self, x, y):
        """移动鼠标到指定位置"""
        try:
            # 移动鼠标
            self.mouse.position = (x, y)
            logger.info(f"移动鼠标到 ({x}, {y})")
        except Exception as e:
            logger.error(f"移动鼠标失败: {e}")
