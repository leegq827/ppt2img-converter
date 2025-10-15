# PPT转图片工具 - 快速开始指南

## 🚀 立即开始

### 方法1: 演示版本（无需安装LibreOffice）
```bash
# 运行演示版本，体验功能
python demo_ppt_converter.py --create-demo
```

### 方法2: 完整版本（需要LibreOffice）
```bash
# 1. 安装LibreOffice
./install_libreoffice.sh

# 2. 转换PPT文件
python simple_ppt_converter.py your_presentation.pptx
```

## 📁 项目文件说明

### 核心文件
- `simple_ppt_converter.py` - **推荐使用**，简化版转换器
- `ppt_to_image.py` - 完整版转换器，支持多种方法
- `demo_ppt_converter.py` - 演示版本，无需LibreOffice

### 工具文件
- `install_libreoffice.sh` - LibreOffice自动安装脚本
- `test_converter.py` - 功能测试脚本
- `requirements.txt` - Python依赖列表

### 文档文件
- `README.md` - 详细使用说明
- `QUICKSTART.md` - 本快速指南

## 💡 使用示例

### 基本转换
```bash
python simple_ppt_converter.py presentation.pptx
# 输出到 ./output/ 目录
```

### 指定输出目录
```bash
python simple_ppt_converter.py presentation.pptx -o ./my_images
```

### 转换为JPEG格式
```bash
python simple_ppt_converter.py presentation.pptx -f jpg
```

### 批量转换
```bash
# 转换当前目录所有PPTX文件
for file in *.pptx; do
    python simple_ppt_converter.py "$file" -o "./images/$(basename "$file" .pptx)"
done
```

## 🔧 故障排除

### 1. LibreOffice未安装
```
错误: 未找到LibreOffice
解决: ./install_libreoffice.sh
```

### 2. Python依赖缺失
```bash
pip install python-pptx Pillow
```

### 3. 权限问题
```bash
chmod +x install_libreoffice.sh
```

## 📊 功能对比

| 功能 | 演示版 | 简化版 | 完整版 |
|------|--------|--------|--------|
| 无需LibreOffice | ✅ | ❌ | ❌ |
| 真实转换 | ❌ | ✅ | ✅ |
| 跨平台 | ✅ | ✅ | ✅ |
| 多种方法 | ❌ | ❌ | ✅ |
| 推荐使用 | 🔍演示 | ⭐日常 | 🔧高级 |

## 🎯 快速命令

```bash
# 测试环境
python test_converter.py

# 创建演示
python demo_ppt_converter.py --create-demo

# 简单转换
python simple_ppt_converter.py file.pptx

# 查看帮助
python simple_ppt_converter.py --help
```

## 📞 获取帮助

- 查看详细文档：`cat README.md`
- 运行测试：`python test_converter.py`
- 检查环境：`python -c "import pptx, PIL; print('依赖正常')"`

---
**提示**: 建议先运行演示版本体验功能，然后安装LibreOffice使用完整功能。