#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PPT转图片工具 - 演示版本
不需要LibreOffice，展示基本功能和结构
"""

import os
import sys
import logging
from pathlib import Path

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def create_sample_ppt():
    """创建一个示例PPT文件用于演示"""
    try:
        from pptx import Presentation
        from pptx.util import Inches
        from pptx.dml.color import RGBColor
    except ImportError:
        logger.error("需要安装python-pptx: pip install python-pptx")
        return None
    
    # 创建演示文稿
    prs = Presentation()
    
    # 幻灯片1 - 标题页
    title_slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(title_slide_layout)
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    
    title.text = "PPT转图片功能演示"
    subtitle.text = "Python自动化工具展示"
    
    # 幻灯片2 - 功能特点
    bullet_slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(bullet_slide_layout)
    shapes = slide.shapes
    
    title_shape = shapes.title
    body_shape = shapes.placeholders[1]
    
    title_shape.text = '主要功能'
    tf = body_shape.text_frame
    tf.text = '支持多种PPT格式 (.pptx, .ppt)'
    
    p = tf.add_paragraph()
    p.text = '输出高质量图片 (PNG, JPEG)'
    p.level = 0
    
    p = tf.add_paragraph()
    p.text = '跨平台兼容 (Windows, macOS, Linux)'
    p.level = 0
    
    p = tf.add_paragraph()
    p.text = '命令行界面，便于自动化'
    p.level = 0
    
    # 幻灯片3 - 技术架构
    slide = prs.slides.add_slide(bullet_slide_layout)
    shapes = slide.shapes
    
    title_shape = shapes.title
    body_shape = shapes.placeholders[1]
    
    title_shape.text = '技术实现'
    tf = body_shape.text_frame
    tf.text = 'LibreOffice 转换引擎'
    
    p = tf.add_paragraph()
    p.text = 'python-pptx 文档处理'
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = 'Pillow 图像处理'
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = 'COM接口 (Windows专用)'
    p.level = 0
    
    # 幻灯片4 - 使用示例
    slide = prs.slides.add_slide(bullet_slide_layout)
    shapes = slide.shapes
    
    title_shape = shapes.title
    body_shape = shapes.placeholders[1]
    
    title_shape.text = '使用方法'
    tf = body_shape.text_frame
    tf.text = '基本转换:'
    
    p = tf.add_paragraph()
    p.text = 'python simple_ppt_converter.py demo.pptx'
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = '指定输出目录:'
    p.level = 0
    
    p = tf.add_paragraph()
    p.text = 'python simple_ppt_converter.py demo.pptx -o ./images'
    p.level = 1
    
    # 保存文件
    demo_file = './demo_presentation.pptx'
    prs.save(demo_file)
    logger.info(f"✓ 演示PPT文件已创建: {demo_file}")
    return demo_file


def simulate_conversion(ppt_file, output_dir="./output", max_workers: int = 4):
    """模拟转换过程（演示版，支持每页并发生成）"""
    try:
        from pptx import Presentation
        from PIL import Image, ImageDraw, ImageFont
        import concurrent.futures
        from pathlib import Path
    except ImportError:
        logger.error("需要安装依赖: pip install python-pptx Pillow")
        return False
    
    if not os.path.exists(ppt_file):
        logger.error(f"PPT文件不存在: {ppt_file}")
        return False
    
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    # 读取PPT文件
    try:
        prs = Presentation(ppt_file)
        logger.info(f"成功读取PPT文件，共 {len(prs.slides)} 张幻灯片")
    except Exception as e:
        logger.error(f"读取PPT文件失败: {e}")
        return False
    
    # 预提取标题以避免多线程访问pptx对象
    titles = []
    for i, slide in enumerate(prs.slides, 1):
        title_text = f"幻灯片 {i}"
        try:
            for shape in slide.shapes:
                if hasattr(shape, 'text') and shape.text.strip():
                    if len(shape.text.strip()) < 50:
                        title_text = shape.text.strip()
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

        # 标题
        draw.rectangle([(50, 50), (1870, 150)], fill='lightblue', outline='blue')
        draw.text((100, 80), title_text, fill='black', font=font_title)
        # 内容
        draw.rectangle([(50, 200), (1870, 950)], outline='gray')
        draw.text((100, 250), f"这是第{i}张幻灯片的模拟内容", fill='black', font=font_body)
        draw.text((100, 300), "实际转换需要LibreOffice支持", fill='gray', font=font_body)
        draw.text((100, 350), "当前为演示模式", fill='red', font=font_body)

        # 装饰元素
        for j in range(5):
            y = 400 + j * 50
            draw.ellipse([(80, y), (100, y + 20)], fill='lightgreen', outline='green')
            draw.text((120, y + 2), f"要点 {j + 1}", fill='black', font=font_body)

        out_path = os.path.join(output_dir, f"slide_{i:03d}.png")
        img.save(out_path, 'PNG')
        logger.info(f"生成模拟图片: {out_path}")
        return out_path

    futures = {}
    results = []
    workers = max(2, min(8, int(max_workers)))
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
        for idx, title in enumerate(titles, 1):
            futures[executor.submit(_render_one, idx, title)] = idx
        for future in concurrent.futures.as_completed(futures):
            try:
                results.append(future.result())
            except Exception as e:
                i = futures[future]
                logger.warning(f"第{i}页模拟生成失败: {e}")

    # 保持原始顺序
    results_sorted = sorted(results, key=lambda p: int(Path(p).stem.split('_')[-1]))
    return results_sorted


def main():
    """主函数"""
    import argparse
    
    print("=" * 60)
    print("PPT转图片工具 - 演示版")
    print("=" * 60)
    print("注意: 这是演示版本，生成的是模拟图片")
    print("完整功能需要安装LibreOffice")
    print("安装命令: brew install --cask libreoffice")
    print("=" * 60)
    
    parser = argparse.ArgumentParser(description='PPT转图片工具 - 演示版')
    parser.add_argument('input_file', nargs='?', help='输入的PPT文件路径')
    parser.add_argument('-o', '--output', default='./demo_output', 
                       help='输出目录 (默认: ./demo_output)')
    parser.add_argument('--create-demo', action='store_true',
                       help='创建演示PPT文件')
    parser.add_argument('--workers', type=int, default=4,
                       help='并发线程数（每页并发生成），默认4')
    
    args = parser.parse_args()
    
    # 如果没有输入文件，提供选项
    if not args.input_file and not args.create_demo:
        print("\n请选择操作:")
        print("1. 创建演示PPT并转换")
        print("2. 转换现有PPT文件")
        print("3. 退出")
        
        choice = input("请输入选择 (1-3): ").strip()
        
        if choice == '1':
            args.create_demo = True
        elif choice == '2':
            ppt_file = input("请输入PPT文件路径: ").strip()
            if ppt_file:
                args.input_file = ppt_file
            else:
                print("未输入文件路径，退出")
                return
        else:
            print("退出")
            return
    
    # 创建演示PPT
    if args.create_demo or not args.input_file:
        demo_file = create_sample_ppt()
        if demo_file:
            args.input_file = demo_file
        else:
            print("创建演示PPT失败，请安装python-pptx")
            return
    
    # 执行转换
    if args.input_file:
        logger.info(f"开始模拟转换: {args.input_file}")
        result = simulate_conversion(args.input_file, args.output, max_workers=args.workers)
        
        if result:
            print(f"\n✓ 演示转换完成!")
            print(f"  输入文件: {args.input_file}")
            print(f"  输出目录: {args.output}")
            print(f"  生成文件: {len(result)} 个")
            print(f"  并发线程数: {args.workers}")
            
            print("\n生成的文件:")
            for file_path in result:
                print(f"  {file_path}")
            
            print(f"\n💡 提示:")
            print(f"  - 当前为演示模式，生成的是模拟图片")
            print(f"  - 要获得真实的PPT转换，请安装LibreOffice")
            print(f"  - 安装命令: brew install --cask libreoffice")
            
        else:
            logger.error("演示转换失败")
            sys.exit(1)


if __name__ == '__main__':
    main()