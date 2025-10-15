#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化的PPT转图片服务测试启动脚本
用于macOS环境快速测试
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / 'src'))

def test_basic_functionality():
    """测试基本功能"""
    print("🧪 测试基本功能...")
    
    try:
        # 测试配置
        from utils.config import get_config
        config = get_config()
        print(f"✓ 配置加载成功，端口: {config['flask']['port']}")
        
        # 测试转换器（演示模式）
        from core.converter import ServerPPTConverter
        converter = ServerPPTConverter(demo_mode=True)
        print("✓ 转换器创建成功（演示模式）")
        
        # 测试Flask应用
        from api.server import app
        print("✓ Flask应用创建成功")
        
        return True
        
    except Exception as e:
        print(f"✗ 基本功能测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_ppt_conversion():
    """测试PPT转换功能"""
    print("\n📄 测试PPT转换功能...")
    
    try:
        # 创建测试PPT
        from pptx import Presentation
        from pptx.util import Inches
        
        # 创建简单的PPT
        prs = Presentation()
        title_slide_layout = prs.slide_layouts[0]
        slide = prs.slides.add_slide(title_slide_layout)
        title = slide.shapes.title
        subtitle = slide.placeholders[1]
        
        title.text = "测试演示文稿"
        subtitle.text = "macOS测试版本"
        
        # 保存测试文件
        test_file = './test_demo.pptx'
        prs.save(test_file)
        print(f"✓ 测试PPT创建成功: {test_file}")
        
        # 测试转换
        from core.converter import ServerPPTConverter
        converter = ServerPPTConverter(demo_mode=True)
        
        result = converter.convert(test_file, './test_output', 'png')
        
        if result['success']:
            print(f"✓ 转换成功! 生成 {result['count']} 个文件")
            print(f"  转换时间: {result['duration']:.2f}秒")
            print(f"  演示模式: {result.get('demo_mode', False)}")
            for file_path in result['files']:
                print(f"  📄 {file_path}")
        else:
            print(f"✗ 转换失败: {result['error']}")
            
        # 清理测试文件
        if os.path.exists(test_file):
            os.remove(test_file)
            
        return result['success']
        
    except Exception as e:
        print(f"✗ PPT转换测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def start_test_server():
    """启动测试服务器"""
    print("\n🌐 启动测试服务器...")
    
    try:
        import sys
        from api.server import app, initialize_app
        
        # 初始化应用
        initialize_app()
        
        print("✓ 服务器初始化成功")
        print("🚀 启动服务器在 http://localhost:5002")
        print("按 Ctrl+C 停止服务器")
        
        # 启动服务器
        app.run(host='127.0.0.1', port=5002, debug=True)
        
    except KeyboardInterrupt:
        print("\n👋 服务器已停止")
    except Exception as e:
        print(f"✗ 服务器启动失败: {e}")
        import traceback
        traceback.print_exc()

def main():
    """主函数"""
    print("=" * 60)
    print("🎯 PPT转图片服务 - macOS测试工具")
    print("=" * 60)
    
    # 基本功能测试
    if not test_basic_functionality():
        print("\n❌ 基本功能测试失败，请检查环境")
        return
    
    # PPT转换测试
    if not test_ppt_conversion():
        print("\n⚠️ PPT转换测试失败，但基本功能正常")
    
    # 询问是否启动服务器
    print("\n" + "=" * 60)
    choice = input("是否启动测试服务器？(y/n): ").strip().lower()
    
    if choice in ['y', 'yes', '是']:
        start_test_server()
    else:
        print("👋 测试完成")

if __name__ == '__main__':
    main()