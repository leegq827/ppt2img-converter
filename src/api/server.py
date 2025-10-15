#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PPT转图片API服务器
提供RESTful API接口
"""

import os
import sys
import time
import uuid
import shutil
import tempfile
from pathlib import Path
from typing import Dict, Any, Optional

from flask import Flask, request, jsonify, send_file, abort
from flask_cors import CORS
from werkzeug.utils import secure_filename
import threading
import schedule

import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root / 'src'))

from core.converter import ServerPPTConverter
from utils.config import get_config
from utils.logger import setup_logger

# 获取配置和日志
config = get_config()
logger = setup_logger(__name__)

# Flask应用
app = Flask(__name__)
CORS(app)

# 配置
app.config.update(config['flask'])

# 创建目录
os.makedirs(config['paths']['upload_dir'], exist_ok=True)
os.makedirs(config['paths']['output_dir'], exist_ok=True)

# 全局变量
converter = None
task_store = {}


def allowed_file(filename: str) -> bool:
    """检查文件扩展名"""
    allowed_extensions = config['converter']['allowed_extensions']
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions


def cleanup_old_files():
    """清理旧文件"""
    try:
        current_time = time.time()
        file_retention = config['converter']['file_retention']
        
        # 清理上传文件
        for file_path in Path(config['paths']['upload_dir']).glob('*'):
            if current_time - file_path.stat().st_mtime > file_retention:
                if file_path.is_file():
                    file_path.unlink()
                elif file_path.is_dir():
                    shutil.rmtree(file_path)
                logger.info(f"清理旧文件: {file_path}")
        
        # 清理输出文件
        for file_path in Path(config['paths']['output_dir']).glob('*'):
            if current_time - file_path.stat().st_mtime > file_retention:
                if file_path.is_file():
                    file_path.unlink()
                elif file_path.is_dir():
                    shutil.rmtree(file_path)
        
        # 清理任务存储
        expired_tasks = []
        for task_id, task_info in task_store.items():
            if current_time - task_info.get('created_at', 0) > file_retention:
                expired_tasks.append(task_id)
        
        for task_id in expired_tasks:
            del task_store[task_id]
            
    except Exception as e:
        logger.warning(f"清理文件时出错: {e}")


def run_cleanup_scheduler():
    """运行清理调度器"""
    cleanup_interval = config['converter']['cleanup_interval']
    schedule.every(cleanup_interval).seconds.do(cleanup_old_files)
    
    while True:
        schedule.run_pending()
        time.sleep(60)


# API路由
@app.route('/api/v1/health', methods=['GET'])
def health_check():
    """健康检查"""
    try:
        if converter and converter.libreoffice_cmd:
            status = 'healthy'
        else:
            status = 'unhealthy'
            
        return jsonify({
            'status': status,
            'timestamp': time.time(),
            'version': config['api']['version'],
            'libreoffice': converter.libreoffice_cmd if converter else None
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500


@app.route('/api/v1/convert', methods=['POST'])
def convert_ppt():
    """转换PPT为图片"""
    try:
        # 检查文件
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type'}), 400
        
        # 获取参数
        image_format = request.form.get('format', 'png').lower()
        if image_format not in ['png', 'jpg']:
            return jsonify({'error': 'Invalid format'}), 400
        
        # 生成任务ID
        task_id = str(uuid.uuid4())
        
        # 保存上传文件
        filename = secure_filename(file.filename)
        upload_path = os.path.join(config['paths']['upload_dir'], f"{task_id}_{filename}")
        file.save(upload_path)
        
        # 创建输出目录
        output_dir = os.path.join(config['paths']['output_dir'], task_id)
        os.makedirs(output_dir, exist_ok=True)
        
        # 记录任务
        task_store[task_id] = {
            'status': 'processing',
            'created_at': time.time(),
            'filename': filename,
            'format': image_format,
            'upload_path': upload_path,
            'output_dir': output_dir
        }
        
        try:
            # 执行转换
            logger.info(f"开始转换任务: {task_id}")
            result = converter.convert(
                upload_path,
                output_dir,
                image_format,
                cleanup=False
            )
            
            if result['success']:
                task_store[task_id].update({
                    'status': 'completed',
                    'files': result['files'],
                    'count': result['count'],
                    'duration': result['duration'],
                    'completed_at': time.time()
                })
                
                return jsonify({
                    'task_id': task_id,
                    'status': 'completed',
                    'count': result['count'],
                    'duration': result['duration'],
                    'download_url': f'/api/v1/download/{task_id}'
                })
            else:
                task_store[task_id].update({
                    'status': 'failed',
                    'error': result['error'],
                    'failed_at': time.time()
                })
                
                return jsonify({
                    'task_id': task_id,
                    'status': 'failed',
                    'error': result['error']
                }), 500
                
        except Exception as e:
            task_store[task_id].update({
                'status': 'failed',
                'error': str(e),
                'failed_at': time.time()
            })
            
            logger.error(f"转换任务失败: {task_id}, 错误: {e}")
            return jsonify({
                'task_id': task_id,
                'status': 'failed',
                'error': str(e)
            }), 500
            
    except Exception as e:
        logger.error(f"API错误: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/v1/status/<task_id>', methods=['GET'])
def get_task_status(task_id: str):
    """获取任务状态"""
    if task_id not in task_store:
        return jsonify({'error': 'Task not found'}), 404
    
    task_info = task_store[task_id].copy()
    # 移除敏感信息
    task_info.pop('upload_path', None)
    task_info.pop('output_dir', None)
    task_info.pop('files', None)
    
    return jsonify({
        'task_id': task_id,
        **task_info
    })


@app.route('/api/v1/download/<task_id>')
def download_images(task_id: str):
    """下载转换结果"""
    if task_id not in task_store:
        abort(404)
    
    task_info = task_store[task_id]
    if task_info['status'] != 'completed':
        abort(400)
    
    try:
        import zipfile
        
        # 创建ZIP文件
        zip_path = os.path.join(tempfile.gettempdir(), f"{task_id}.zip")
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for i, file_path in enumerate(task_info['files'], 1):
                if os.path.exists(file_path):
                    filename = f"slide_{i:03d}.{task_info['format']}"
                    zipf.write(file_path, filename)
        
        def cleanup_zip():
            """下载完成后清理ZIP文件"""
            time.sleep(10)
            try:
                if os.path.exists(zip_path):
                    os.remove(zip_path)
            except:
                pass
        
        # 启动清理线程
        threading.Thread(target=cleanup_zip, daemon=True).start()
        
        return send_file(
            zip_path,
            as_attachment=True,
            download_name=f"{task_info['filename']}_{task_id[:8]}.zip",
            mimetype='application/zip'
        )
        
    except Exception as e:
        logger.error(f"下载错误: {e}")
        abort(500)


@app.route('/api/v1/list', methods=['GET'])
def list_tasks():
    """列出任务"""
    tasks = []
    for task_id, task_info in task_store.items():
        tasks.append({
            'task_id': task_id,
            'status': task_info['status'],
            'filename': task_info['filename'],
            'created_at': task_info['created_at'],
            'format': task_info['format']
        })
    
    tasks.sort(key=lambda x: x['created_at'], reverse=True)
    
    return jsonify({
        'tasks': tasks,
        'total': len(tasks)
    })


@app.route('/api/v1/cleanup', methods=['POST'])
def manual_cleanup():
    """手动清理"""
    try:
        cleanup_old_files()
        return jsonify({'message': 'Cleanup completed'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# 错误处理
@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'File too large'}), 413

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Internal server error'}), 500


def setup_server_environment():
    """设置服务器环境"""
    try:
        display_num = os.environ.get('DISPLAY', ':99')
        if display_num == ':99':
            try:
                import subprocess
                subprocess.run(['pkill', 'Xvfb'], capture_output=True)
                subprocess.Popen([
                    'Xvfb', ':99', 
                    '-screen', '0', '1024x768x24',
                    '-ac', '+extension', 'GLX'
                ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                time.sleep(2)
                logger.info("虚拟显示器已启动")
            except FileNotFoundError:
                logger.warning("Xvfb未安装，某些功能可能受限")
        
        return True
    except Exception as e:
        logger.warning(f"环境设置警告: {e}")
        return False


def initialize_app():
    """初始化应用"""
    global converter
    
    try:
        # 设置服务器环境
        setup_server_environment()
        
        # 创建转换器（允许演示模式）
        try:
            converter = ServerPPTConverter()
        except RuntimeError as e:
            if "LibreOffice" in str(e):
                logger.warning("使用演示模式启动")
                converter = ServerPPTConverter(demo_mode=True)
            else:
                raise e
        
        # 启动清理调度器
        cleanup_thread = threading.Thread(target=run_cleanup_scheduler, daemon=True)
        cleanup_thread.start()
        
        logger.info("API服务器初始化完成")
        
    except Exception as e:
        logger.error(f"初始化失败: {e}")
        # 不退出，允许演示模式运行


def main():
    """主函数"""
    initialize_app()
    
    # 启动服务器
    port = int(os.environ.get('PORT', config['flask']['port']))
    host = os.environ.get('HOST', config['flask']['host'])
    debug = os.environ.get('DEBUG', 'false').lower() == 'true'
    
    logger.info(f"启动API服务器，地址: {host}:{port}")
    app.run(host=host, port=port, debug=debug)


if __name__ == '__main__':
    main()