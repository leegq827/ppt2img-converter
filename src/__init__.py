"""
PPT转图片服务 - 核心包
"""

__version__ = '1.0.0'
__author__ = 'PPT Converter Team'

from .core.converter import ServerPPTConverter
from .api.server import app

__all__ = ['ServerPPTConverter', 'app']