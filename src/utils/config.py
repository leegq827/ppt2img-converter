#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置管理模块
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any


def load_config_file(config_path: str) -> Dict[str, Any]:
    """从文件加载配置"""
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        return {}
    except Exception as e:
        print(f"配置文件加载失败: {e}")
        return {}


def get_default_config() -> Dict[str, Any]:
    """获取默认配置"""
    return {
        'api': {
            'version': 'v1',
        },
        'flask': {
            'MAX_CONTENT_LENGTH': 100 * 1024 * 1024,  # 100MB
            'port': 5000,
            'host': '0.0.0.0',
        },
        'converter': {
            'temp_dir': '/tmp/ppt_converter',
            'max_file_size': 100 * 1024 * 1024,  # 100MB
            'timeout': 300,  # 5分钟
            'cleanup_after': 3600,  # 1小时
            'cleanup_interval': 3600,  # 1小时清理一次
            'file_retention': 24 * 3600,  # 24小时保留时间
            'allowed_extensions': {'ppt', 'pptx', 'odp'},
        },
        'paths': {
            'upload_dir': '/tmp/ppt_uploads',
            'output_dir': '/tmp/ppt_outputs',
            'log_dir': '/var/log/ppt-converter',
        },
        'logging': {
            'level': 'INFO',
            'format': '%(asctime)s [%(levelname)s] %(name)s: %(message)s',
            'file_max_bytes': 10 * 1024 * 1024,  # 10MB
            'file_backup_count': 5,
        }
    }


def merge_configs(default: Dict[str, Any], custom: Dict[str, Any]) -> Dict[str, Any]:
    """合并配置"""
    result = default.copy()
    
    for key, value in custom.items():
        if isinstance(value, dict) and key in result and isinstance(result[key], dict):
            result[key] = merge_configs(result[key], value)
        else:
            result[key] = value
    
    return result


def get_config() -> Dict[str, Any]:
    """获取配置"""
    # 默认配置
    config = get_default_config()
    
    # 项目根目录
    project_root = Path(__file__).parent.parent.parent
    
    # 加载配置文件
    config_files = [
        project_root / 'config' / 'default.yml',
        project_root / 'config' / 'development.yml',  # 开发环境配置
        os.path.expanduser('~/.ppt-converter/config.yml'),
        '/etc/ppt-converter/config.yml',
    ]
    
    # 只在生产环境加载生产配置
    if os.environ.get('ENVIRONMENT') == 'production':
        config_files.insert(-2, project_root / 'config' / 'production.yml')
    
    for config_file in config_files:
        if os.path.exists(config_file):
            file_config = load_config_file(str(config_file))
            config = merge_configs(config, file_config)
    
    # 环境变量覆盖
    env_overrides = {
        'flask': {
            'port': int(os.environ.get('PORT', config['flask']['port'])),
            'host': os.environ.get('HOST', config['flask']['host']),
        },
        'converter': {
            'temp_dir': os.environ.get('TEMP_DIR', config['converter']['temp_dir']),
            'timeout': int(os.environ.get('TIMEOUT', config['converter']['timeout'])),
        },
        'paths': {
            'upload_dir': os.environ.get('UPLOAD_DIR', config['paths']['upload_dir']),
            'output_dir': os.environ.get('OUTPUT_DIR', config['paths']['output_dir']),
            'log_dir': os.environ.get('LOG_DIR', config['paths']['log_dir']),
        }
    }
    
    config = merge_configs(config, env_overrides)
    
    return config


if __name__ == '__main__':
    # 测试配置
    import json
    config = get_config()
    print(json.dumps(config, indent=2, ensure_ascii=False))