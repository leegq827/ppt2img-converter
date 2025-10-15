#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API接口测试
"""

import pytest
import tempfile
import os
from pathlib import Path
import sys

# 添加项目根目录到Python路径
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT / 'src'))

from api.server import app


@pytest.fixture
def client():
    """测试客户端"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


def test_health_check(client):
    """测试健康检查接口"""
    response = client.get('/api/v1/health')
    assert response.status_code == 200
    
    data = response.get_json()
    assert 'status' in data
    assert 'timestamp' in data
    assert 'version' in data


def test_convert_no_file(client):
    """测试转换接口 - 无文件"""
    response = client.post('/api/v1/convert')
    assert response.status_code == 400
    
    data = response.get_json()
    assert 'error' in data
    assert data['error'] == 'No file provided'


def test_convert_empty_file(client):
    """测试转换接口 - 空文件名"""
    response = client.post('/api/v1/convert', data={
        'file': (tempfile.NamedTemporaryFile(), '')
    })
    assert response.status_code == 400


def test_convert_invalid_format(client):
    """测试转换接口 - 无效格式"""
    with tempfile.NamedTemporaryFile(suffix='.txt') as tmp:
        response = client.post('/api/v1/convert', data={
            'file': (tmp, 'test.txt'),
            'format': 'invalid'
        })
        assert response.status_code == 400


def test_status_not_found(client):
    """测试状态查询 - 任务不存在"""
    response = client.get('/api/v1/status/nonexistent')
    assert response.status_code == 404


def test_download_not_found(client):
    """测试下载 - 任务不存在"""
    response = client.get('/api/v1/download/nonexistent')
    assert response.status_code == 404


def test_list_tasks(client):
    """测试任务列表"""
    response = client.get('/api/v1/list')
    assert response.status_code == 200
    
    data = response.get_json()
    assert 'tasks' in data
    assert 'total' in data


def test_cleanup(client):
    """测试手动清理"""
    response = client.post('/api/v1/cleanup')
    assert response.status_code == 200
    
    data = response.get_json()
    assert 'message' in data