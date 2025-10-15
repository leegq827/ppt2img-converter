#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日志管理模块
"""

import os
import logging
import logging.handlers
from pathlib import Path
from typing import Optional

from .config import get_config


def setup_logger(name: str, config: Optional[dict] = None) -> logging.Logger:
    """设置日志记录器"""
    if config is None:
        config = get_config()
    
    logger = logging.getLogger(name)
    
    # 如果已经设置过，直接返回
    if logger.handlers:
        return logger
    
    # 设置日志级别
    log_level = getattr(logging, config['logging']['level'].upper(), logging.INFO)
    logger.setLevel(log_level)
    
    # 创建格式化器
    formatter = logging.Formatter(config['logging']['format'])
    
    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # 文件处理器（如果配置了日志目录）
    log_dir = config['paths']['log_dir']
    if log_dir and log_dir != '/dev/null':
        try:
            # 创建日志目录
            Path(log_dir).mkdir(parents=True, exist_ok=True)
            
            # 轮转文件处理器
            log_file = os.path.join(log_dir, 'ppt-converter.log')
            file_handler = logging.handlers.RotatingFileHandler(
                log_file,
                maxBytes=config['logging']['file_max_bytes'],
                backupCount=config['logging']['file_backup_count'],
                encoding='utf-8'
            )
            file_handler.setLevel(log_level)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
            
        except (PermissionError, OSError) as e:
            # 如果无法创建日志文件，只记录到控制台
            logger.warning(f"无法创建日志文件: {e}")
    
    return logger


def get_request_logger() -> logging.Logger:
    """获取请求日志记录器"""
    return setup_logger('ppt_converter.request')


def get_converter_logger() -> logging.Logger:
    """获取转换器日志记录器"""
    return setup_logger('ppt_converter.converter')


def get_api_logger() -> logging.Logger:
    """获取API日志记录器"""
    return setup_logger('ppt_converter.api')


if __name__ == '__main__':
    # 测试日志
    logger = setup_logger('test')
    logger.info("这是一条测试信息")
    logger.warning("这是一条警告信息")
    logger.error("这是一条错误信息")