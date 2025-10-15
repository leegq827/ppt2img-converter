#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置模块测试
"""

import pytest
import tempfile
import os
import yaml
from pathlib import Path
import sys

# 添加项目根目录到Python路径
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT / 'src'))

from utils.config import get_config, get_default_config, merge_configs, load_config_file


def test_get_default_config():
    """测试默认配置"""
    config = get_default_config()
    
    assert 'api' in config
    assert 'flask' in config
    assert 'converter' in config
    assert 'paths' in config
    assert 'logging' in config
    
    # 检查关键配置项
    assert config['api']['version'] == 'v1'
    assert config['flask']['port'] == 5000
    assert isinstance(config['converter']['max_file_size'], int)


def test_merge_configs():
    """测试配置合并"""
    base = {
        'a': 1,
        'b': {
            'c': 2,
            'd': 3
        }
    }
    
    override = {
        'b': {
            'd': 4
        },
        'e': 5
    }
    
    result = merge_configs(base, override)
    
    assert result['a'] == 1
    assert result['b']['c'] == 2
    assert result['b']['d'] == 4  # 被覆盖
    assert result['e'] == 5


def test_load_config_file_not_exist():
    """测试加载不存在的配置文件"""
    config = load_config_file('/nonexistent/path')
    assert config == {}


def test_load_config_file_yaml():
    """测试加载YAML配置文件"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yml', delete=False) as tmp:
        yaml.dump({'test': 'value'}, tmp)
        tmp_path = tmp.name
    
    try:
        config = load_config_file(tmp_path)
        assert config == {'test': 'value'}
    finally:
        os.unlink(tmp_path)


def test_get_config():
    """测试获取配置"""
    config = get_config()
    
    # 应该包含所有默认配置项
    assert 'api' in config
    assert 'flask' in config
    assert 'converter' in config
    assert 'paths' in config
    assert 'logging' in config
    
    # 检查环境变量是否被正确处理
    assert isinstance(config['flask']['port'], int)
    assert isinstance(config['flask']['host'], str)


def test_environment_variable_override(monkeypatch):
    """测试环境变量覆盖"""
    # 设置环境变量
    monkeypatch.setenv('PORT', '8080')
    monkeypatch.setenv('HOST', '127.0.0.1')
    
    config = get_config()
    
    assert config['flask']['port'] == 8080
    assert config['flask']['host'] == '127.0.0.1'