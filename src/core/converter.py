#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PPT转换器核心模块
专为Linux服务器环境设计的PPT到图片转换引擎
"""

import os
import sys
import subprocess
import tempfile
import shutil
import logging
import time
import uuid
from pathlib import Path
from typing import List, Optional, Dict, Any
import concurrent.futures
import signal

import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root / 'src'))

from utils.config import get_config
from utils.logger import setup_logger

# 获取配置和日志
config = get_config()
logger = setup_logger(__name__)


class ServerPPTConverter:
    """Linux服务器端PPT转换器"""
    
    def __init__(self, 
                 temp_dir: Optional[str] = None,
                 max_file_size: Optional[int] = None,
                 timeout: Optional[int] = None,
                 cleanup_after: Optional[int] = None,
                 demo_mode: bool = False,
                 max_workers: Optional[int] = None):
        
        # 从配置文件读取默认值
        self.temp_dir = Path(temp_dir or config['converter']['temp_dir'])
        self.max_file_size = max_file_size or config['converter']['max_file_size']
        self.timeout = timeout or config['converter']['timeout']
        self.cleanup_after = cleanup_after or config['converter']['cleanup_after']
        self.demo_mode = demo_mode
        # 并发线程数（用于每页并发转换/保存）
        try:
            cfg_workers = None
            if isinstance(config.get('converter'), dict):
                cfg_workers = config['converter'].get('max_workers')
            cpu_count = os.cpu_count() or 2
            self.max_workers = max_workers or cfg_workers or max(2, min(8, cpu_count))
        except Exception:
            self.max_workers = max_workers or 4
        
        # 创建临时目录
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
        # 检查LibreOffice
        self.libreoffice_cmd = self._find_libreoffice()
        if not self.libreoffice_cmd and not demo_mode:
            logger.error("LibreOffice未找到，请安装LibreOffice")
            raise RuntimeError("LibreOffice未安装")
        elif not self.libreoffice_cmd:
            logger.warning("LibreOffice未找到，运行在演示模式")
            self.libreoffice_cmd = "demo"
        
        logger.info(f"初始化PPT转换器: {self.libreoffice_cmd}")
        logger.info(f"临时目录: {self.temp_dir}")
        logger.info(f"最大文件大小: {self.max_file_size / 1024 / 1024:.1f}MB")
    
    def _find_libreoffice(self) -> Optional[str]:
        """查找LibreOffice可执行文件"""
        # 优先使用环境变量指定路径
        env_path = os.environ.get('LIBREOFFICE_PATH')
        possible_paths = []
        if env_path:
            possible_paths.append(env_path)
        # 常见路径（含macOS应用目录）
        possible_paths.extend([
            'libreoffice',
            '/usr/bin/libreoffice', 
            '/usr/local/bin/libreoffice',
            '/opt/libreoffice/program/soffice',
            'soffice',
            '/Applications/LibreOffice.app/Contents/MacOS/soffice',
        ])
        
        for cmd in possible_paths:
            try:
                result = subprocess.run([cmd, '--version'], 
                                      capture_output=True, 
                                      text=True, 
                                      timeout=10)
                if result.returncode == 0:
                    logger.info(f"找到LibreOffice: {cmd}")
                    return cmd
            except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
                continue
        
        return None
    
    def _validate_file(self, file_path: str) -> bool:
        """验证文件"""
        if not os.path.exists(file_path):
            logger.error(f"文件不存在: {file_path}")
            return False
        
        file_size = os.path.getsize(file_path)
        if file_size > self.max_file_size:
            logger.error(f"文件过大: {file_size} bytes, 最大限制: {self.max_file_size} bytes")
            return False
        
        # 检查文件扩展名
        allowed_extensions = ['.ppt', '.pptx', '.odp']
        if not any(file_path.lower().endswith(ext) for ext in allowed_extensions):
            logger.error(f"不支持的文件格式: {file_path}")
            return False
        
        return True
    
    def _create_work_dir(self) -> str:
        """创建工作目录"""
        work_id = str(uuid.uuid4())
        work_dir = (self.temp_dir / work_id).resolve()
        work_dir.mkdir(parents=True, exist_ok=True)
        return str(work_dir)
    
    def _cleanup_old_files(self):
        """清理旧的临时文件"""
        try:
            current_time = time.time()
            for item in self.temp_dir.iterdir():
                if item.is_dir():
                    dir_time = os.path.getctime(item)
                    if current_time - dir_time > self.cleanup_after:
                        shutil.rmtree(item, ignore_errors=True)
                        logger.info(f"清理旧目录: {item}")
        except Exception as e:
            logger.warning(f"清理临时文件时出错: {e}")
    
    def _convert_to_pdf(self, ppt_file: str, work_dir: str) -> Optional[str]:
        """第一步: 将PPT转换为PDF"""
        try:
            cmd = [
                self.libreoffice_cmd,
                '--headless',
                '--invisible', 
                '--nodefault',
                '--nolockcheck',
                '--nologo',
                '--norestore',
                '--convert-to', 'pdf',
                '--outdir', work_dir,
                ppt_file
            ]
            
            logger.info(f"执行PDF转换: {' '.join(cmd)}")
            
            # 设置环境变量
            env = os.environ.copy()
            env['HOME'] = work_dir
            # 仅在非macOS平台设置DISPLAY（macOS不需要Xvfb）
            if sys.platform != 'darwin':
                env['DISPLAY'] = os.environ.get('DISPLAY', ':99')
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                env=env,
                cwd=work_dir
            )
            
            if result.returncode != 0:
                logger.error(f"PDF转换失败: {result.stderr}")
                return None
            
            # 查找生成的PDF文件
            pdf_files = list(Path(work_dir).glob('*.pdf'))
            if pdf_files:
                pdf_file = str(pdf_files[0])
                logger.info(f"PDF转换成功: {pdf_file}")
                return pdf_file
            else:
                logger.error("未找到生成的PDF文件")
                return None
                
        except subprocess.TimeoutExpired:
            logger.error(f"PDF转换超时: {self.timeout}秒")
            return None
        except Exception as e:
            logger.error(f"PDF转换异常: {e}")
            return None
    
    def _convert_pdf_to_images_libreoffice(self, pdf_file: str, work_dir: str, 
                                           image_format: str = 'png') -> List[str]:
        """使用LibreOffice将PDF转换为图片（整文件转换）"""
        try:
            cmd = [
                self.libreoffice_cmd,
                '--headless',
                '--invisible',
                '--nodefault', 
                '--nolockcheck',
                '--nologo',
                '--norestore',
                '--convert-to', image_format,
                '--outdir', work_dir,
                pdf_file
            ]
            
            logger.info(f"执行图片转换(LibreOffice): {' '.join(cmd)}")
            
            env = os.environ.copy()
            env['HOME'] = work_dir
            if sys.platform != 'darwin':
                env['DISPLAY'] = os.environ.get('DISPLAY', ':99')
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                env=env,
                cwd=work_dir
            )
            
            if result.returncode != 0:
                logger.warning(f"图片转换警告: {result.stderr}")
            
            # 查找生成的图片文件
            image_files = []
            for ext in [image_format, image_format.upper()]:
                image_files.extend(list(Path(work_dir).glob(f'*.{ext}')))
            
            # 按页码排序（尝试从文件名中提取数字）
            def _sort_key(p: Path):
                name = p.stem
                digits = ''.join([c for c in name if c.isdigit()])
                return int(digits) if digits.isdigit() else name
            
            if image_files:
                result_files = [str(f) for f in sorted(image_files, key=_sort_key)]
                logger.info(f"图片转换成功(LibreOffice)，生成 {len(result_files)} 个文件")
                return result_files
            else:
                logger.warning("未找到生成的图片文件")
                return []
                
        except subprocess.TimeoutExpired:
            logger.error(f"图片转换超时: {self.timeout}秒")
            return []
        except Exception as e:
            logger.error(f"图片转换异常(LibreOffice): {e}")
            return []

    def _convert_pdf_to_images(self, pdf_file: str, work_dir: str, 
                               image_format: str = 'png') -> List[str]:
        """第二步: 将PDF转换为图片，优先使用pdf2image按页并发转换"""
        # 优先尝试 pdf2image（需要系统安装poppler工具链）
        try:
            from pdf2image import convert_from_path, pdfinfo_from_path
        except ImportError:
            logger.info("未检测到 pdf2image，回退到LibreOffice整文件转换")
            return self._convert_pdf_to_images_libreoffice(pdf_file, work_dir, image_format)

        try:
            info = pdfinfo_from_path(pdf_file)
            page_count = int(info.get('Pages', 0))
            if page_count <= 0:
                logger.error("无法获取PDF页数")
                return []

            logger.info(f"pdf2image 并发转换: {page_count} 页, workers={self.max_workers}")

            # 单页转换函数
            def _convert_one(page_index: int) -> str:
                images = convert_from_path(
                    pdf_file,
                    dpi=200,
                    fmt=image_format,
                    first_page=page_index,
                    last_page=page_index
                )
                if not images:
                    raise RuntimeError(f"第{page_index}页转换失败")
                img = images[0]
                out_path = os.path.join(work_dir, f"slide_{page_index:03d}.{image_format}")
                img.save(out_path)
                return out_path

            futures = {}
            result_files: List[str] = []
            with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                for page in range(1, page_count + 1):
                    futures[executor.submit(_convert_one, page)] = page
                for future in concurrent.futures.as_completed(futures):
                    page = futures[future]
                    try:
                        path = future.result()
                        result_files.append(path)
                    except Exception as e:
                        logger.warning(f"第{page}页转换失败: {e}")

            # 按页码排序并返回
            result_files_sorted = sorted(result_files, key=lambda p: int(Path(p).stem.split('_')[-1]))
            logger.info(f"pdf2image 并发转换完成，生成 {len(result_files_sorted)} 个文件")
            return result_files_sorted

        except Exception as e:
            logger.warning(f"pdf2image 转换异常: {e}，回退到LibreOffice整文件转换")
            return self._convert_pdf_to_images_libreoffice(pdf_file, work_dir, image_format)
    
    def _demo_convert(self, ppt_file: str, work_dir: str, image_format: str = 'png') -> List[str]:
        """演示模式转换（并发每页生成模拟图片，保证有序输出）"""
        try:
            from pptx import Presentation
            from PIL import Image, ImageDraw, ImageFont
        except ImportError:
            logger.error("演示模式需要python-pptx和Pillow")
            return []
        
        try:
            prs = Presentation(ppt_file)
            # 预提取标题文本，避免在多线程中访问pptx对象
            titles: List[str] = []
            for i, slide in enumerate(prs.slides, 1):
                title_text = f"幻灯片 {i} (演示模式)"
                try:
                    for shape in slide.shapes:
                        if hasattr(shape, 'text') and shape.text.strip():
                            if len(shape.text.strip()) < 50:
                                title_text = f"{shape.text.strip()} (演示模式)"
                                break
                except Exception:
                    pass
                titles.append(title_text)

            # 单页生成函数
            def _render_one(i: int, title_text: str) -> str:
                img = Image.new('RGB', (1920, 1080), color='white')
                draw = ImageDraw.Draw(img)
                try:
                    font_title = ImageFont.load_default()
                    font_body = ImageFont.load_default()
                except Exception:
                    font_title = None
                    font_body = None

                # 标题区域
                draw.rectangle([(50, 50), (1870, 150)], fill='lightblue', outline='blue')
                draw.text((100, 80), title_text, fill='black', font=font_title)
                # 内容区域
                draw.rectangle([(50, 200), (1870, 950)], outline='gray')
                draw.text((100, 250), f"这是第{i}张幻灯片的模拟内容", fill='black', font=font_body)
                draw.text((100, 300), "实际转换需要LibreOffice支持", fill='gray', font=font_body)
                draw.text((100, 350), "当前为演示模式", fill='red', font=font_body)

                out_path = os.path.join(work_dir, f"slide_{i:03d}.{image_format}")
                img.save(out_path, image_format.upper())
                logger.info(f"生成模拟图片: {out_path}")
                return out_path

            futures = {}
            results: List[str] = []
            with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                for idx, title_text in enumerate(titles, 1):
                    futures[executor.submit(_render_one, idx, title_text)] = idx
                for future in concurrent.futures.as_completed(futures):
                    try:
                        results.append(future.result())
                    except Exception as e:
                        i = futures[future]
                        logger.warning(f"第{i}页模拟生成失败: {e}")

            # 有序输出
            results_sorted = sorted(results, key=lambda p: int(Path(p).stem.split('_')[-1]))
            return results_sorted
            
        except Exception as e:
            logger.error(f"演示模式转换失败: {e}")
            return [] 
    def convert(self, ppt_file: str, 
                output_dir: Optional[str] = None,
                image_format: str = 'png',
                cleanup: bool = True) -> Dict[str, Any]:
        """转换PPT为图片"""
        start_time = time.time()
        
        # 清理旧文件
        self._cleanup_old_files()
        
        # 规范化输入文件为绝对路径，避免子进程cwd影响
        ppt_file = str(Path(ppt_file).resolve())
        # 验证输入文件
        if not self._validate_file(ppt_file):
            return {
                'success': False,
                'error': 'Invalid input file',
                'files': [],
                'duration': time.time() - start_time
            }
        
        # 创建工作目录
        work_dir = self._create_work_dir()
        
        try:
            # 检查是否为演示模式
            if self.demo_mode or self.libreoffice_cmd == "demo":
                logger.info("使用演示模式转换")
                image_files = self._demo_convert(ppt_file, work_dir, image_format)
            else:
                # 第一步: 转换为PDF
                pdf_file = self._convert_to_pdf(ppt_file, work_dir)
                if not pdf_file:
                    return {
                        'success': False,
                        'error': 'Failed to convert to PDF',
                        'files': [],
                        'duration': time.time() - start_time
                    }
                
                # 第二步: 转换为图片（优先pdf2image并发按页转换）
                image_files = self._convert_pdf_to_images(pdf_file, work_dir, image_format)
            
            if not image_files:
                return {
                    'success': False,
                    'error': 'Failed to convert to images', 
                    'files': [],
                    'duration': time.time() - start_time
                }
            
            # 处理输出
            final_files = []
            if output_dir:
                # 复制文件到指定目录
                os.makedirs(output_dir, exist_ok=True)
                for i, img_file in enumerate(image_files, 1):
                    filename = f"slide_{i:03d}.{image_format}"
                    output_file = os.path.join(output_dir, filename)
                    shutil.copy2(img_file, output_file)
                    final_files.append(output_file)
            else:
                # 返回临时文件路径
                final_files = image_files
                cleanup = False
            
            return {
                'success': True,
                'files': final_files,
                'count': len(final_files),
                'format': image_format,
                'duration': time.time() - start_time,
                'work_dir': work_dir if not cleanup else None,
                'demo_mode': self.demo_mode or self.libreoffice_cmd == "demo"
            }
            
        finally:
            # 清理工作目录
            if cleanup and os.path.exists(work_dir):
                try:
                    shutil.rmtree(work_dir)
                except Exception as e:
                    logger.warning(f"清理工作目录失败: {e}")


def main():
    """命令行接口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Linux服务器端PPT转图片工具')
    parser.add_argument('input_file', help='输入的PPT文件路径')
    parser.add_argument('-o', '--output', help='输出目录')
    parser.add_argument('-f', '--format', default='png', 
                       choices=['png', 'jpg'], help='图片格式')
    parser.add_argument('--no-cleanup', action='store_true',
                       help='不清理临时文件')
    
    args = parser.parse_args()
    
    try:
        converter = ServerPPTConverter()
        
        result = converter.convert(
            args.input_file,
            args.output,
            args.format,
            not args.no_cleanup
        )
        
        if result['success']:
            print(f"✓ 转换成功!")
            print(f"  文件数量: {result['count']}")
            print(f"  转换时间: {result['duration']:.2f}秒")
            for file_path in result['files']:
                print(f"  {file_path}")
        else:
            print(f"✗ 转换失败: {result['error']}")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"程序错误: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()