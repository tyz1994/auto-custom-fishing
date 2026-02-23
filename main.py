#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Minecraft自动钓鱼程序主控制模块
"""

import time
import logging
from screen_monitor import ScreenMonitor
from game_state_detector import GameStateDetector
from input_controller import InputController
from config_manager import ConfigManager

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename='autofishing.log'
)
logger = logging.getLogger(__name__)

class AutoFishing:
    """自动钓鱼主类"""
    
    def __init__(self):
        """初始化各个模块"""
        logger.info("初始化自动钓鱼程序")
        self.config_manager = ConfigManager()
        self.screen_monitor = ScreenMonitor(self.config_manager)
        self.game_state_detector = GameStateDetector(self.config_manager)
        self.input_controller = InputController()
        self.running = False
        # 性能统计
        self.frame_count = 0
        self.total_frame_time = 0
        self.min_frame_time = float('inf')
        self.max_frame_time = 0
    
    def start(self):
        """启动自动钓鱼程序"""
        logger.info("启动自动钓鱼程序")
        self.running = True
        try:
            self.main_loop()
        except KeyboardInterrupt:
            logger.info("用户中断程序")
        except Exception as e:
            logger.error(f"程序异常: {e}")
        finally:
            self.stop()
    
    def stop(self):
        """停止自动钓鱼程序"""
        logger.info("停止自动钓鱼程序")
        self.running = False
    
    def main_loop(self):
        """主循环"""
        logger.info("进入主循环")
        while self.running:
            try:
                # 记录开始时间
                start_time = time.perf_counter()
                
                # 1. 捕获屏幕
                capture_start = time.perf_counter()
                screenshot = self.screen_monitor.capture()
                capture_time = time.perf_counter() - capture_start
                
                if screenshot is None:
                    logger.error("捕获屏幕时捕获失败")
                    time.sleep(0.1)
                    continue
                
                # 2. 检测游戏状态
                detect_start = time.perf_counter()
                game_state = self.game_state_detector.detect(screenshot)
                detect_time = time.perf_counter() - detect_start
                
                # 记录结束时间并计算总耗时
                end_time = time.perf_counter()
                frame_time = end_time - start_time
                
                # 将帧处理时间传递给检测器（用于动态调整反应时间）
                self.game_state_detector._update_frame_time_history(frame_time)
                
                # 更新性能统计
                self.frame_count += 1
                self.total_frame_time += frame_time
                self.min_frame_time = min(self.min_frame_time, frame_time)
                self.max_frame_time = max(self.max_frame_time, frame_time)
                
                # 每100帧输出一次性能统计
                # if self.frame_count % 100 == 0:
                #     avg_frame_time = self.total_frame_time / self.frame_count
                #     fps = 1.0 / avg_frame_time if avg_frame_time > 0 else 0
                #     logger.info(f"性能统计 [第{self.frame_count}帧]:")
                #     logger.info(f"  平均帧耗时: {avg_frame_time:.3f}秒 ({fps:.1f} FPS)")
                #     logger.info(f"  最小帧耗时: {self.min_frame_time:.3f}秒")
                #     logger.info(f"  最大帧耗时: {self.max_frame_time:.3f}秒")
                #     logger.info(f"  捕获耗时: {capture_time:.3f}秒")
                #     logger.info(f"  检测耗时: {detect_time:.3f}秒")
                
                # 3. 根据游戏状态执行操作
                if game_state == "fishing_game":
                    # 使用预判逻辑判断是否应该点击（使用配置文件中的反应时间）
                    should_click = self.game_state_detector.should_click_for_green_zone(screenshot)
                    if should_click:
                        logger.info("预判指针即将到达绿色区域，执行右键点击")
                        self.input_controller.right_click()
                        # 点击后添加较长延迟，避免重复点击
                        time.sleep(1.0)
                # elif game_state == "fishing_game_green_zone":
                #     # 如果指针已经在绿色区域（预判失败的情况），也执行点击
                #     logger.info("指针已在绿色区域，执行右键点击")
                #     self.input_controller.right_click()
                #     # 点击后添加较长延迟，避免重复点击
                #     time.sleep(1.0)
                
                # 添加延迟，避免CPU占用过高
                # time.sleep(0.1)
                
            except Exception as e:
                logger.error(f"主循环异常: {e}")
                time.sleep(1)

if __name__ == "__main__":
    autofishing = AutoFishing()
    autofishing.start()
