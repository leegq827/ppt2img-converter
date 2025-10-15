# PPT转图片工具使用说明

## 项目简介

本项目提供了两个PPT转图片的Python脚本，可以将PowerPoint演示文稿（.pptx、.ppt）转换为图片格式（PNG、JPEG）。

## 文件说明

- `ppt_to_image.py`: 完整版转换工具，支持多种转换方法
- `simple_ppt_converter.py`: 简化版转换工具，专为macOS优化
- `requirements.txt`: Python依赖包列表
- `README.md`: 本说明文件

## 安装依赖

### 1. 安装Python依赖
```bash
pip install -r requirements.txt
```

### 2. 安装LibreOffice（推荐方法）

#### macOS系统:
```bash
# 使用Homebrew安装 (推荐)
brew install --cask libreoffice

# 或者从官网下载安装
# 访问 https://www.libreoffice.org/download/
```

#### Linux系统:
```bash
# Ubuntu/Debian
sudo apt-get install libreoffice

# CentOS/RHEL
sudo yum install libreoffice

# 或使用包管理器
sudo dnf install libreoffice
```

#### Windows系统:
- 从官网下载安装: https://www.libreoffice.org/download/
- 或者使用chocolatey: `choco install libreoffice`

## 使用方法

### 方法1: 使用简化版工具（推荐）

```bash
# 基本使用
python simple_ppt_converter.py presentation.pptx

# 指定输出目录和格式
python simple_ppt_converter.py presentation.pptx -o ./images -f png

# 转换为JPEG格式
python simple_ppt_converter.py presentation.pptx -o ./output -f jpg
```

### 方法2: 使用完整版工具

```bash
# 自动选择最佳转换方法
python ppt_to_image.py presentation.pptx

# 指定转换方法
python ppt_to_image.py presentation.pptx -m libreoffice

# 完整参数示例
python ppt_to_image.py presentation.pptx -o ./output -f PNG -m libreoffice
```

## 转换方法说明

### 1. LibreOffice方法（推荐）
- **优点**: 跨平台支持，转换质量高，支持多种格式
- **缺点**: 需要安装LibreOffice
- **适用**: 所有操作系统

### 2. COM接口方法（仅Windows）
- **优点**: 转换质量最高，完全兼容PowerPoint
- **缺点**: 仅支持Windows，需要安装Microsoft PowerPoint
- **适用**: Windows系统

### 3. python-pptx方法
- **优点**: 纯Python实现，无需额外软件
- **缺点**: 功能有限，无法完整渲染幻灯片
- **适用**: 简单的PPT内容提取

## 参数说明

### 简化版工具参数:
- `input_file`: 输入的PPT文件路径（必需）
- `-o, --output`: 输出目录（默认: ./output）
- `-f, --format`: 图片格式，支持png、jpg（默认: png）

### 完整版工具参数:
- `input_file`: 输入的PPT文件路径（必需）
- `-o, --output`: 输出目录（默认: ./output）
- `-f, --format`: 图片格式，支持PNG、JPEG（默认: PNG）
- `-m, --method`: 转换方法，支持auto、com、libreoffice、python-pptx（默认: auto）

## 使用示例

### 1. 转换单个PPT文件
```bash
# 使用默认设置
python simple_ppt_converter.py my_presentation.pptx

# 输出结果:
# ./output/my_presentation-01.png
# ./output/my_presentation-02.png
# ...
```

### 2. 批量转换多个文件
```bash
# 创建批量转换脚本
for file in *.pptx; do
    python simple_ppt_converter.py "$file" -o "./images/$(basename "$file" .pptx)"
done
```

### 3. 转换为不同格式
```bash
# 转换为PNG（默认）
python simple_ppt_converter.py presentation.pptx -f png

# 转换为JPEG
python simple_ppt_converter.py presentation.pptx -f jpg
```

## 故障排除

### 1. LibreOffice未找到
```
错误: LibreOffice未安装，请选择以下方式之一进行安装
```
**解决方案**: 安装LibreOffice（参见上面的安装说明）

### 2. 转换超时
```
错误: 转换超时，请检查PPT文件大小和复杂度
```
**解决方案**: 
- 减小PPT文件大小
- 简化幻灯片内容
- 分批转换大型文件

### 3. 权限错误
```
错误: Permission denied
```
**解决方案**: 
- 检查文件和目录权限
- 使用sudo运行（Linux/macOS）
- 以管理员身份运行（Windows）

### 4. 图片质量问题
- 使用PNG格式获得更好质量
- 检查原始PPT文件的分辨率
- 尝试不同的转换方法

## 技术细节

### 转换流程（LibreOffice方法）:
1. PPT → PDF（使用LibreOffice）
2. PDF → 图片（使用LibreOffice）

### 支持的文件格式:
- **输入**: .pptx, .ppt, .odp
- **输出**: PNG, JPEG/JPG

### 输出文件命名规则:
- 简化版: `原文件名-01.png`, `原文件名-02.png`...
- 完整版: `slide_001.png`, `slide_002.png`...

## 性能优化建议

1. **文件大小**: 尽量使用较小的PPT文件
2. **图片格式**: PNG质量更高但文件更大，JPEG文件更小但可能有损
3. **并发处理**: 可以同时处理多个小文件，但避免同时处理大文件
4. **磁盘空间**: 确保有足够的磁盘空间存储输出文件

## 常见问题

**Q: 为什么某些幻灯片转换后显示不完整？**
A: 这可能是由于字体缺失或特殊效果不支持。建议在转换前检查PPT在LibreOffice中的显示效果。

**Q: 可以转换有密码保护的PPT吗？**
A: 目前不支持加密的PPT文件，请先解除密码保护。

**Q: 转换速度很慢怎么办？**
A: 大型或复杂的PPT文件转换需要时间，可以尝试简化内容或分批处理。

**Q: macOS上无法找到LibreOffice？**
A: 确保使用正确的安装命令，如果通过App Store安装，路径可能不同。

## 更新日志

- v1.0: 初始版本，支持基本的PPT转图片功能
- 支持macOS、Linux、Windows系统
- 提供简化版和完整版两个工具

## 贡献

欢迎提交问题报告和功能请求！