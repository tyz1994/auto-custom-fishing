#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
配置管理模块
"""

import configparser
import os
import logging

logger = logging.getLogger(__name__)

class ConfigManager:
    """配置管理类"""
    
    def __init__(self):
        """初始化配置管理器"""
        self.config = configparser.ConfigParser()
        self.config_file = "config.ini"
        self._load_config()
        logger.info("初始化配置管理器")
    
    def _load_config(self):
        """加载配置文件"""
        if os.path.exists(self.config_file):
            try:
                self.config.read(self.config_file)
                logger.info(f"加载配置文件: {self.config_file}")
            except Exception as e:
                logger.error(f"加载配置文件失败: {e}")
                self._create_default_config()
        else:
            self._create_default_config()
    
    def _create_default_config(self):
        """创建默认配置文件"""
        # 默认配置
        self.config['Screen'] = {
            'monitor': '1',  # 主显示器
            'region': '0,0,1920,1080'  # 默认屏幕分辨率
        }
        
        self.config['ImageProcessing'] = {
            'threshold': '0.8',  # 模板匹配阈值
            'green_low': '35,50,50',  # 绿色下限
            'green_high': '85,255,255'  # 绿色上限
        }
        
        self.config['Input'] = {
            'click_delay': '0.1',  # 点击延迟
            'random_delay': '0.05'  # 随机延迟范围
        }
        
        self.config['Prediction'] = {
            'reaction_time': '0.15',  # 预判反应时间（秒）
            'pointer_history_size': '5',  # 指针位置历史记录大小
            'min_velocity': '10',  # 最小速度阈值（像素/秒）
            'max_velocity': '2000',  # 最大速度阈值（像素/秒）
            'safety_factor': '1.5'  # 安全系数，用于动态调整反应时间
        }
        
        # 保存默认配置
        try:
            with open(self.config_file, 'w') as f:
                self.config.write(f)
            logger.info(f"创建默认配置文件: {self.config_file}")
        except Exception as e:
            logger.error(f"创建配置文件失败: {e}")
    
    def get(self, section, option, fallback=None):
        """获取配置值"""
        try:
            return self.config.get(section, option, fallback=fallback)
        except Exception as e:
            logger.error(f"获取配置失败: {e}")
            return fallback
    
    def getint(self, section, option, fallback=0):
        """获取整数配置值"""
        try:
            return self.config.getint(section, option, fallback=fallback)
        except Exception as e:
            logger.error(f"获取整数配置失败: {e}")
            return fallback
    
    def getfloat(self, section, option, fallback=0.0):
        """获取浮点数配置值"""
        try:
            return self.config.getfloat(section, option, fallback=fallback)
        except Exception as e:
            logger.error(f"获取浮点数配置失败: {e}")
            return fallback
    
    def getboolean(self, section, option, fallback=False):
        """获取布尔配置值"""
        try:
            return self.config.getboolean(section, option, fallback=fallback)
        except Exception as e:
            logger.error(f"获取布尔配置失败: {e}")
            return fallback
