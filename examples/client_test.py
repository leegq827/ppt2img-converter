#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PPT转图片API客户端测试脚本
"""

import os
import sys
import time
import requests
import argparse
from pathlib import Path


class PPTConverterClient:
    """API客户端"""
    
    def __init__(self, base_url: str = "http://localhost:5000"):
        self.base_url = base_url.rstrip('/')
        self.api_base = f"{self.base_url}/api/v1"
    
    def health_check(self) -> bool:
        """健康检查"""
        try:
            response = requests.get(f"{self.api_base}/health", timeout=10)
            if response.status_code == 200:
                data = response.json()
                print(f"✓ 服务正常运行")
                print(f"  状态: {data['status']}")
                print(f"  版本: {data['version']}")
                print(f"  LibreOffice: {data.get('libreoffice', 'N/A')}")
                return True
            else:
                print(f"✗ 服务异常: {response.status_code}")
                return False
        except requests.RequestException as e:
            print(f"✗ 连接失败: {e}")
            return False
    
    def convert_file(self, file_path: str, format: str = 'png') -> dict:
        """转换文件"""
        if not os.path.exists(file_path):
            return {'success': False, 'error': 'File not found'}
        
        try:
            with open(file_path, 'rb') as f:
                files = {'file': f}
                data = {'format': format}
                
                print(f"正在上传文件: {file_path}")
                response = requests.post(
                    f"{self.api_base}/convert",
                    files=files,
                    data=data,
                    timeout=300  # 5分钟超时
                )
            
            if response.status_code == 200:
                return response.json()
            else:
                error_data = response.json() if response.headers.get('content-type') == 'application/json' else {'error': 'Unknown error'}
                return {'success': False, 'error': error_data.get('error', 'Unknown error')}
                
        except requests.RequestException as e:
            return {'success': False, 'error': str(e)}
    
    def get_task_status(self, task_id: str) -> dict:
        """获取任务状态"""
        try:
            response = requests.get(f"{self.api_base}/status/{task_id}", timeout=10)
            if response.status_code == 200:
                return response.json()
            else:
                return {'success': False, 'error': 'Task not found'}
        except requests.RequestException as e:
            return {'success': False, 'error': str(e)}
    
    def download_result(self, task_id: str, output_path: str = None) -> bool:
        """下载转换结果"""
        try:
            response = requests.get(f"{self.api_base}/download/{task_id}", timeout=60)
            if response.status_code == 200:
                if not output_path:
                    output_path = f"result_{task_id[:8]}.zip"
                
                with open(output_path, 'wb') as f:
                    f.write(response.content)
                
                print(f"✓ 下载完成: {output_path}")
                return True
            else:
                print(f"✗ 下载失败: {response.status_code}")
                return False
        except requests.RequestException as e:
            print(f"✗ 下载错误: {e}")
            return False
    
    def list_tasks(self) -> dict:
        """列出任务"""
        try:
            response = requests.get(f"{self.api_base}/list", timeout=10)
            if response.status_code == 200:
                return response.json()
            else:
                return {'success': False, 'error': 'Failed to list tasks'}
        except requests.RequestException as e:
            return {'success': False, 'error': str(e)}


def create_test_ppt():
    """创建测试PPT文件"""
    try:
        from pptx import Presentation
    except ImportError:
        print("需要安装python-pptx: pip install python-pptx")
        return None
    
    # 创建演示文稿
    prs = Presentation()
    
    # 添加标题幻灯片
    title_slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(title_slide_layout)
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    
    title.text = "API测试演示文稿"
    subtitle.text = "服务端PPT转图片功能测试"
    
    # 添加内容幻灯片
    bullet_slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(bullet_slide_layout)
    shapes = slide.shapes
    
    title_shape = shapes.title
    body_shape = shapes.placeholders[1]
    
    title_shape.text = '测试内容'
    tf = body_shape.text_frame
    tf.text = 'Linux服务器端转换'
    
    p = tf.add_paragraph()
    p.text = 'RESTful API接口'
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = 'Docker容器化部署'
    p.level = 1
    
    # 保存文件
    test_file = './api_test_presentation.pptx'
    prs.save(test_file)
    print(f"✓ 测试PPT文件已创建: {test_file}")
    return test_file


def main():
    parser = argparse.ArgumentParser(description='PPT转图片API客户端测试')
    parser.add_argument('--url', default='http://localhost:5000', 
                       help='API服务器地址 (默认: http://localhost:5000)')
    parser.add_argument('--file', help='要转换的PPT文件路径')
    parser.add_argument('--format', default='png', choices=['png', 'jpg'],
                       help='输出格式 (默认: png)')
    parser.add_argument('--create-test', action='store_true',
                       help='创建测试PPT文件')
    parser.add_argument('--health', action='store_true',
                       help='只进行健康检查')
    parser.add_argument('--list', action='store_true',
                       help='列出所有任务')
    
    args = parser.parse_args()
    
    # 创建客户端
    client = PPTConverterClient(args.url)
    
    print("=" * 60)
    print("PPT转图片API客户端测试")
    print("=" * 60)
    
    # 健康检查
    if not client.health_check():
        print("服务器不可用，请检查服务是否启动")
        sys.exit(1)
    
    if args.health:
        return
    
    if args.list:
        print("\n任务列表:")
        result = client.list_tasks()
        if 'tasks' in result:
            for task in result['tasks'][:10]:  # 只显示最近10个
                print(f"  {task['task_id'][:8]} - {task['status']} - {task['filename']}")
        return
    
    # 创建测试文件
    if args.create_test or not args.file:
        test_file = create_test_ppt()
        if test_file:
            args.file = test_file
        else:
            print("无法创建测试文件")
            return
    
    if not args.file:
        print("请指定PPT文件路径")
        return
    
    if not os.path.exists(args.file):
        print(f"文件不存在: {args.file}")
        return
    
    print(f"\n开始转换测试:")
    print(f"  文件: {args.file}")
    print(f"  格式: {args.format}")
    
    # 执行转换
    start_time = time.time()
    result = client.convert_file(args.file, args.format)
    
    if 'task_id' in result:
        task_id = result['task_id']
        print(f"✓ 转换任务已提交: {task_id}")
        
        if result['status'] == 'completed':
            print(f"✓ 转换完成!")
            print(f"  文件数量: {result['count']}")
            print(f"  转换时间: {result['duration']:.2f}秒")
            
            # 下载结果
            output_file = f"result_{task_id[:8]}.zip"
            if client.download_result(task_id, output_file):
                print(f"✓ 结果已下载到: {output_file}")
        elif result['status'] == 'failed':
            print(f"✗ 转换失败: {result['error']}")
        else:
            print(f"任务状态: {result['status']}")
    else:
        print(f"✗ 转换失败: {result.get('error', 'Unknown error')}")
    
    total_time = time.time() - start_time
    print(f"\n总耗时: {total_time:.2f}秒")


if __name__ == '__main__':
    main()