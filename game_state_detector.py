#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
游戏状态识别模块
"""

import cv2
import numpy as np
import logging
import time
from collections import deque

logger = logging.getLogger(__name__)

class GameStateDetector:
    """游戏状态检测类"""
    
    def __init__(self, config_manager=None):
        """初始化游戏状态检测器"""
        logger.info("初始化游戏状态检测器")
        self.config_manager = config_manager
        
        # 加载指针模板
        self.pointer_template = self._load_pointer_template()
        
        # 从配置文件读取预判参数
        if config_manager:
            self.base_reaction_time = config_manager.getfloat('Prediction', 'reaction_time', fallback=0.15)
            self.pointer_history_size = config_manager.getint('Prediction', 'pointer_history_size', fallback=5)
            self.min_velocity = config_manager.getfloat('Prediction', 'min_velocity', fallback=10)
            self.max_velocity = config_manager.getfloat('Prediction', 'max_velocity', fallback=2000)
            self.safety_factor = config_manager.getfloat('Prediction', 'safety_factor', fallback=1.5)
        else:
            # 默认值
            self.base_reaction_time = 0.15
            self.pointer_history_size = 5
            self.min_velocity = 10
            self.max_velocity = 2000
            self.safety_factor = 1.5
        
        # 指针位置历史记录（用于计算速度）
        self.pointer_history = deque(maxlen=self.pointer_history_size)
        self.last_pointer_time = None
        
        # 帧处理时间历史记录（用于动态调整反应时间）
        self.frame_time_history = deque(maxlen=3)
        self.current_reaction_time = self.base_reaction_time
        
        logger.info(f"预判参数: 基础反应时间={self.base_reaction_time}秒, 历史记录大小={self.pointer_history_size}, 最小速度={self.min_velocity}, 最大速度={self.max_velocity}, 安全系数={self.safety_factor}")
    
    def detect(self, screenshot, frame_time=None):
        """检测游戏状态
        
        Args:
            screenshot: 屏幕截图
            frame_time: 当前帧的处理时间（秒），用于动态调整反应时间
        """
        if screenshot is None:
            return "unknown"
        
        # 更新帧处理时间历史记录
        if frame_time is not None:
            self._update_frame_time_history(frame_time)
        
        try:
            # 检测是否存在钓鱼小游戏界面
            progress_bar = self.locate_progress_bar(screenshot)
            if progress_bar is not None:
                # 检测指针是否在绿色区域（优化：传递进度条位置，避免重复计算）
                if self._is_pointer_in_green_zone(screenshot, progress_bar):
                    return "fishing_game_green_zone"
                else:
                    return "fishing_game"
            else:
                return "normal"
        except Exception as e:
            logger.error(f"游戏状态检测失败: {e}")
            return "unknown"
    
    def _load_pointer_template(self):
        """加载指针模板"""
        try:
            template_path = "pointer_template.png"
            template = cv2.imread(template_path, cv2.IMREAD_COLOR)
            if template is None:
                logger.warning(f"无法加载指针模板: {template_path}")
                return None
            logger.debug(f"成功加载指针模板: {template_path}, 尺寸: {template.shape}")
            return template
        except Exception as e:
            logger.error(f"加载指针模板失败: {e}")
            return None
    
    def _detect_fishing_game(self, screenshot):
        """检测钓鱼小游戏"""
        try:
            # 定位进度条
            progress_bar = self.locate_progress_bar(screenshot)
            if progress_bar is not None:
                # logger.info(f"检测到钓鱼小游戏，进度条位置: {progress_bar}")
                return True
            return False
        except Exception as e:
            logger.error(f"钓鱼小游戏检测失败: {e}")
            return False
    
    def locate_progress_bar(self, screenshot):
        """定位进度条位置"""
        try:
            # 只处理图像中间40%的区域
            height, width = screenshot.shape[:2]
            top_30_percent = int(height * 0.3)
            bottom_30_percent = int(height * 0.7)
            
            # 裁剪出中间40%的区域
            middle_region = screenshot[top_30_percent:bottom_30_percent, :]
            
            # 转换为HSV颜色空间
            hsv = cv2.cvtColor(middle_region, cv2.COLOR_BGR2HSV)
            
            # 定义红色范围（进度条两侧）
            lower_red1 = np.array([0, 50, 50])
            upper_red1 = np.array([10, 255, 255])
            lower_red2 = np.array([170, 50, 50])
            upper_red2 = np.array([180, 255, 255])
            
            # 定义橙色范围（进度条中间，占主导地位）
            lower_orange = np.array([10, 50, 50])
            upper_orange = np.array([25, 255, 255])
            
            # 定义绿色范围（进度条中间）
            lower_green = np.array([35, 50, 50])
            upper_green = np.array([85, 255, 255])
            
            # 创建掩码
            mask_red1 = cv2.inRange(hsv, lower_red1, upper_red1)
            mask_red2 = cv2.inRange(hsv, lower_red2, upper_red2)
            mask_orange = cv2.inRange(hsv, lower_orange, upper_orange)
            mask_green = cv2.inRange(hsv, lower_green, upper_green)
            
            # 合并掩码
            mask = mask_red1 | mask_red2 | mask_orange | mask_green
            
            # 形态学操作，去除噪声
            kernel = np.ones((5, 5), np.uint8)
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
            
            # 查找轮廓
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # 过滤出进度条轮廓
            for contour in contours:
                x, y, w, h = cv2.boundingRect(contour)
                # 进度条的宽高比特征
                aspect_ratio = w / h
                if aspect_ratio > 10 :
                    # 将坐标转换回原始图像的坐标系
                    original_x = x
                    original_y = top_30_percent + y
                    # 计算中心点
                    center_x = original_x + w // 2
                    center_y = original_y + h // 2
                    
                    return (original_x, original_y, w, h)
            
            return None
        except Exception as e:
            logger.error(f"进度条定位失败: {e}")
            return None
    
    def locate_pointer(self, screenshot, progress_bar=None):
        """定位指针位置
        
        Args:
            screenshot: 屏幕截图
            progress_bar: 进度条位置（可选，如果提供则避免重复计算）
        """
        try:
            # 检查是否有指针模板
            if self.pointer_template is None:
                logger.warning("指针模板未加载，无法使用模板匹配")
                return None
            
            # 如果没有提供进度条位置，则定位进度条
            if progress_bar is None:
                progress_bar = self.locate_progress_bar(screenshot)
                if progress_bar is None:
                    return None
            
            x, y, w, h = progress_bar
            
            # 只在进度条附近搜索指针（优化：缩小搜索区域）
            # 扩大搜索范围，确保能覆盖指针移动范围
            search_margin_x = int(w * 0.8)  # 左右各扩展80%的进度条宽度
            search_margin_y = int(h * 3)    # 上下各扩展3倍的进度条高度
            
            search_left = max(0, x - search_margin_x)
            search_right = min(screenshot.shape[1], x + w + search_margin_x)
            search_top = max(0, y - search_margin_y)
            search_bottom = min(screenshot.shape[0], y + h + search_margin_y)
            
            search_region = screenshot[search_top:search_bottom, search_left:search_right]
            
            # 转换为灰度图进行模板匹配
            gray_region = cv2.cvtColor(search_region, cv2.COLOR_BGR2GRAY)
            gray_template = cv2.cvtColor(self.pointer_template, cv2.COLOR_BGR2GRAY)
            
            # 多尺度模板匹配（优化：减少缩放比例从15个到7个，使用对数间隔）
            template_h, template_w = gray_template.shape[:2]
            found = None
            
            # 使用对数间隔，覆盖关键缩放范围
            scales = np.array([0.3, 0.4, 0.5, 0.6, 0.7, 0.85, 1.0])
            
            for scale in scales:
                # 缩放模板
                scaled_template = cv2.resize(gray_template, (int(template_w * scale), int(template_h * scale)))
                
                # 检查缩放后的模板是否小于搜索区域
                if scaled_template.shape[0] > search_region.shape[0] or scaled_template.shape[1] > search_region.shape[1]:
                    continue
                
                # 模板匹配
                result = cv2.matchTemplate(gray_region, scaled_template, cv2.TM_CCOEFF_NORMED)
                min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
                
                # 设置匹配阈值
                threshold = 0.3
                if max_val >= threshold:
                    if found is None or max_val > found[0]:
                        found = (max_val, max_loc, scale)
            
            if found is not None:
                # 计算指针在原始图像中的位置
                scale = found[2]
                scaled_template_w = int(template_w * scale)
                scaled_template_h = int(template_h * scale)
                pointer_x = search_left + found[1][0] + scaled_template_w // 2
                pointer_y = search_top + found[1][1] + scaled_template_h // 2
                return (pointer_x, pointer_y)
            else:
                return None
        except Exception as e:
            logger.error(f"指针定位失败: {e}")
            return None
    
    def _is_pointer_in_green_zone(self, screenshot, progress_bar=None):
        """判断指针是否在绿色区域
        
        Args:
            screenshot: 屏幕截图
            progress_bar: 进度条位置（可选，如果提供则避免重复计算）
        """
        try:
            # 如果没有提供进度条位置，则定位进度条
            if progress_bar is None:
                progress_bar = self.locate_progress_bar(screenshot)
                if progress_bar is None:
                    return False
            
            # 定位指针（优化：传递进度条位置，避免重复计算）
            pointer_pos = self.locate_pointer(screenshot, progress_bar)
            if pointer_pos is None:
                return False
            
            # 检测绿色区域
            green_zone = self.detect_green_zone(screenshot, progress_bar)
            if green_zone is None:
                return False
            
            # 判断指针是否在绿色区域
            px, py = pointer_pos
            gx, gy, gw, gh = green_zone
            
            # 检查指针的x坐标是否在绿色区域的x范围内
            # 由于指针是垂直的，主要检查x坐标
            if gx <= px <= gx + gw:
                return True
            else:
                return False
        except Exception as e:
            logger.error(f"判断指针是否在绿色区域失败: {e}")
            return False
    
    def detect_green_zone(self, image, progress_bar):
        """检测绿色区域"""
        try:
            x, y, w, h = progress_bar
            
            # 截取进度条区域
            bar_region = image[y-5:y+h+5, x-5:x+w+5]
            
            # 转换为HSV颜色空间
            hsv = cv2.cvtColor(bar_region, cv2.COLOR_BGR2HSV)
            
            # 定义绿色范围（根据实际分析结果优化）
            lower_green = np.array([35, 50, 50])
            upper_green = np.array([85, 255, 255])
            
            # 创建掩码
            mask = cv2.inRange(hsv, lower_green, upper_green)
            
            # 形态学操作，去除噪声
            kernel = np.ones((3, 3), np.uint8)
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
            
            # 查找轮廓
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # 找到最大的绿色区域（应该是进度条中的绿色部分）
            max_area = 0
            green_contour = None
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > max_area:
                    max_area = area
                    green_contour = contour
            
            if green_contour is not None:
                # 计算绿色区域的边界框
                gx, gy, gw, gh = cv2.boundingRect(green_contour)
                # 转换为整个屏幕中的坐标
                green_zone = (x - 5 + gx, y - 5 + gy, gw, gh)
                return green_zone
            
            return None
        except Exception as e:
            logger.error(f"绿色区域检测失败: {e}")
            return None
    
    def _update_pointer_history(self, pointer_pos):
        """更新指针位置历史记录"""
        current_time = time.time()
        if pointer_pos is not None:
            self.pointer_history.append((pointer_pos, current_time))
            self.last_pointer_time = current_time
    
    def _update_frame_time_history(self, frame_time):
        """更新帧处理时间历史记录，并动态调整反应时间"""
        self.frame_time_history.append(frame_time)
        
        # 计算平均帧处理时间
        if len(self.frame_time_history) >= 2:
            avg_frame_time = sum(self.frame_time_history) / len(self.frame_time_history)
            
            # 动态调整反应时间：基础反应时间 + 平均帧处理时间 * 安全系数
            self.current_reaction_time = self.base_reaction_time + avg_frame_time * self.safety_factor
            
            # 限制反应时间的范围
            self.current_reaction_time = max(0.05, min(self.current_reaction_time, 0.5))
    
    def _get_pointer_velocity(self):
        """计算指针移动速度（像素/秒）"""
        if len(self.pointer_history) < 2:
            return None
        
        # 使用最近的两个位置计算速度
        (pos1, time1), (pos2, time2) = self.pointer_history[-2], self.pointer_history[-1]
        
        if time2 - time1 <= 0:
            return None
        
        x1, y1 = pos1
        x2, y2 = pos2
        
        # 计算x方向的速度（指针主要在x方向移动）
        velocity_x = (x2 - x1) / (time2 - time1)
        
        # 过滤异常速度值
        if abs(velocity_x) < self.min_velocity:
            logger.debug(f"速度过小，忽略: {velocity_x:.2f} 像素/秒 (最小值: {self.min_velocity})")
            return None
        
        if abs(velocity_x) > self.max_velocity:
            return None
        
        return velocity_x
    
    def _predict_time_to_green_zone(self, screenshot):
        """预判指针到达绿色区域所需的时间（秒）"""
        try:
            # 获取指针位置
            pointer_pos = self.locate_pointer(screenshot)
            if pointer_pos is None:
                return None
            
            # 获取绿色区域
            progress_bar = self.locate_progress_bar(screenshot)
            if progress_bar is None:
                return None
            
            green_zone = self.detect_green_zone(screenshot, progress_bar)
            if green_zone is None:
                return None
            
            px, py = pointer_pos
            gx, gy, gw, gh = green_zone
            
            # 计算指针到绿色区域左边缘的距离
            distance = gx - px
            
            # 获取指针速度
            velocity = self._get_pointer_velocity()
            if velocity is None:
                return None
            
            # 检查指针移动方向是否朝向绿色区域
            # 如果指针在绿色区域左侧（distance > 0），需要向右移动（velocity > 0）
            # 如果指针在绿色区域右侧（distance < 0），需要向左移动（velocity < 0）
            if distance > 0 and velocity <= 0:
                return None
            if distance < 0 and velocity >= 0:
                return None
            
            # 如果指针已经在绿色区域内或已经过了绿色区域
            if abs(distance) <= 0:
                return 0
            
            # 计算到达时间（使用绝对值，因为distance和velocity的符号已经匹配）
            time_to_green = abs(distance / velocity)
            
            logger.info(f"指针位置x={px}, 绿色区域左边缘x={gx}, 距离={distance:.1f}像素, 速度={velocity:.1f}像素/秒, 预计{time_to_green:.3f}秒后到达")
            return time_to_green
            
        except Exception as e:
            logger.error(f"预判时间失败: {e}")
            return None
    
    def should_click_for_green_zone(self, screenshot, reaction_time=None):
        """
        判断是否应该点击（基于预判）
        
        Args:
            screenshot: 屏幕截图
            reaction_time: 预留的反应时间（秒），如果为None则使用动态计算的反应时间
        
        Returns:
            bool: 如果应该点击返回True，否则返回False
        """
        try:
            # 使用动态计算的反应时间，如果没有提供
            if reaction_time is None:
                reaction_time = self.current_reaction_time
            
            # 更新指针历史
            pointer_pos = self.locate_pointer(screenshot)
            self._update_pointer_history(pointer_pos)
            
            # 预判到达时间
            time_to_green = self._predict_time_to_green_zone(screenshot)
            
            if time_to_green is None:
                return False
            
            # 如果预计到达时间小于等于反应时间，说明应该立即点击
            if time_to_green <= reaction_time:
                logger.info(f"预判指针将在{time_to_green:.3f}秒后到达绿色区域，动态反应时间{reaction_time:.3f}秒，执行点击")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"判断是否点击失败: {e}")
            return False

