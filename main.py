#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PPT转图片服务 - 主入口文件
支持多种运行模式：API服务器、命令行工具、测试模式
"""

import os
import sys
import argparse
from pathlib import Path

# 添加src目录到Python路径
PROJECT_ROOT = Path(__file__).parent
SRC_PATH = PROJECT_ROOT / 'src'
sys.path.insert(0, str(SRC_PATH))

def run_api_server():
    """启动API服务器"""
    from api.server import main as api_main
    api_main()

def run_converter():
    """命令行转换工具"""
    from core.converter import main as converter_main
    converter_main()

def run_tests():
    """运行测试"""
    import subprocess
    test_dir = PROJECT_ROOT / 'tests'
    subprocess.run([sys.executable, '-m', 'pytest', str(test_dir)], cwd=PROJECT_ROOT)

def main():
    parser = argparse.ArgumentParser(description='PPT转图片服务')
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # API服务器
    api_parser = subparsers.add_parser('server', help='启动API服务器')
    api_parser.add_argument('--host', default='0.0.0.0', help='监听地址')
    api_parser.add_argument('--port', type=int, default=5000, help='监听端口')
    api_parser.add_argument('--debug', action='store_true', help='调试模式')
    
    # 命令行转换
    convert_parser = subparsers.add_parser('convert', help='命令行转换工具')
    convert_parser.add_argument('input_file', help='输入PPT文件')
    convert_parser.add_argument('-o', '--output', help='输出目录')
    convert_parser.add_argument('-f', '--format', default='png', choices=['png', 'jpg'], help='输出格式')
    
    # 测试
    test_parser = subparsers.add_parser('test', help='运行测试')
    
    # 如果没有参数，显示帮助
    if len(sys.argv) == 1:
        parser.print_help()
        return
    
    args = parser.parse_args()
    
    if args.command == 'server':
        # 设置环境变量
        os.environ['HOST'] = args.host
        os.environ['PORT'] = str(args.port)
        os.environ['DEBUG'] = str(args.debug)
        run_api_server()
    elif args.command == 'convert':
        # 设置转换参数
        sys.argv = ['converter.py', args.input_file]
        if args.output:
            sys.argv.extend(['-o', args.output])
        if args.format:
            sys.argv.extend(['-f', args.format])
        run_converter()
    elif args.command == 'test':
        run_tests()

if __name__ == '__main__':
    main()