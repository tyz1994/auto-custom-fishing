#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试性能统计功能
"""

import time
import logging
from screen_monitor import ScreenMonitor
from game_state_detector import GameStateDetector
from config_manager import ConfigManager

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_performance():
    """测试性能统计"""
    logger.info("开始性能测试")
    
    config_manager = ConfigManager()
    screen_monitor = ScreenMonitor(config_manager)
    game_state_detector = GameStateDetector()
    
    frame_count = 0
    total_frame_time = 0
    min_frame_time = float('inf')
    max_frame_time = 0
    
    test_frames = 1000
    
    logger.info(f"将测试 {test_frames} 帧的性能")
    
    for i in range(test_frames):
        logger.info(f"处理第 {i+1} 帧")
        
        start_time = time.perf_counter()
        
        # 捕获屏幕
        capture_start = time.perf_counter()
        screenshot = screen_monitor.capture()
        capture_time = time.perf_counter() - capture_start
        
        if screenshot is None:
            logger.error("捕获屏幕失败")
            continue
        
        # 检测游戏状态
        detect_start = time.perf_counter()
        game_state = game_state_detector.detect(screenshot)
        detect_time = time.perf_counter() - detect_start
        
        end_time = time.perf_counter()
        frame_time = end_time - start_time
        
        # 更新统计
        frame_count += 1
        total_frame_time += frame_time
        min_frame_time = min(min_frame_time, frame_time)
        max_frame_time = max(max_frame_time, frame_time)
        
        logger.info(f"  游戏状态: {game_state}")
        logger.info(f"  捕获耗时: {capture_time:.3f}秒")
        logger.info(f"  检测耗时: {detect_time:.3f}秒")
        logger.info(f"  总耗时: {frame_time:.3f}秒")
        logger.info("-" * 50)
    
    # 输出统计结果
    if frame_count > 0:
        avg_frame_time = total_frame_time / frame_count
        fps = 1.0 / avg_frame_time if avg_frame_time > 0 else 0
        
        logger.info("=" * 50)
        logger.info("性能统计结果:")
        logger.info(f"  总帧数: {frame_count}")
        logger.info(f"  平均帧耗时: {avg_frame_time:.3f}秒 ({fps:.1f} FPS)")
        logger.info(f"  最小帧耗时: {min_frame_time:.3f}秒")
        logger.info(f"  最大帧耗时: {max_frame_time:.3f}秒")
        logger.info(f"  总耗时: {total_frame_time:.3f}秒")
        logger.info("=" * 50)

if __name__ == "__main__":
    test_performance()
