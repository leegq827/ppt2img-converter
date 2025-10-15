# 配置说明

PPT转图片服务使用YAML格式的配置文件，支持多层级配置和环境变量覆盖。

## 配置文件优先级

配置文件按以下优先级加载（后加载的覆盖先加载的）：

1. `config/default.yml` - 默认配置
2. `config/production.yml` - 生产环境配置
3. `~/.ppt-converter/config.yml` - 用户配置
4. `/etc/ppt-converter/config.yml` - 系统配置
5. 环境变量 - 最高优先级

## 配置项说明

### API配置 (`api`)

```yaml
api:
  version: "v1"  # API版本
```

### Flask配置 (`flask`)

```yaml
flask:
  MAX_CONTENT_LENGTH: 104857600  # 最大请求体大小（字节）
  port: 5000                     # 监听端口
  host: "0.0.0.0"               # 监听地址
  debug: false                   # 调试模式
```

### 转换器配置 (`converter`)

```yaml
converter:
  temp_dir: "/tmp/ppt_converter"     # 临时工作目录
  max_file_size: 104857600           # 最大文件大小（字节）
  timeout: 300                       # 转换超时时间（秒）
  cleanup_after: 3600               # 文件清理间隔（秒）
  cleanup_interval: 3600            # 自动清理检查间隔（秒）
  file_retention: 86400             # 文件保留时间（秒）
  allowed_extensions:               # 允许的文件扩展名
    - "ppt"
    - "pptx"
    - "odp"
```

### 路径配置 (`paths`)

```yaml
paths:
  upload_dir: "/tmp/ppt_uploads"      # 上传文件目录
  output_dir: "/tmp/ppt_outputs"      # 输出文件目录
  log_dir: "/var/log/ppt-converter"   # 日志目录
```

### 日志配置 (`logging`)

```yaml
logging:
  level: "INFO"                                               # 日志级别
  format: "%(asctime)s [%(levelname)s] %(name)s: %(message)s" # 日志格式
  file_max_bytes: 10485760                                   # 日志文件最大大小
  file_backup_count: 5                                       # 日志文件备份数量
```

## 环境变量覆盖

支持以下环境变量覆盖配置：

### 服务器配置
- `HOST` - 监听地址
- `PORT` - 监听端口
- `DEBUG` - 调试模式 (true/false)

### 转换器配置
- `TEMP_DIR` - 临时目录
- `TIMEOUT` - 转换超时时间

### 路径配置
- `UPLOAD_DIR` - 上传目录
- `OUTPUT_DIR` - 输出目录
- `LOG_DIR` - 日志目录

### 使用示例

```bash
# 设置环境变量
export PORT=8080
export HOST=127.0.0.1
export TEMP_DIR=/data/ppt_temp
export LOG_DIR=/data/logs

# 启动服务
python main.py server
```

## 配置示例

### 开发环境配置

```yaml
# config/development.yml
flask:
  debug: true
  port: 5000

converter:
  temp_dir: "./temp"
  timeout: 600  # 开发环境允许更长时间

logging:
  level: "DEBUG"
  
paths:
  log_dir: "./logs"
```

### 生产环境配置

```yaml
# config/production.yml
flask:
  debug: false
  port: 5000

converter:
  max_file_size: 52428800  # 50MB限制
  timeout: 180             # 3分钟超时
  file_retention: 43200    # 12小时保留

logging:
  level: "WARNING"         # 减少日志输出
```

### Docker环境配置

```yaml
# config/docker.yml
converter:
  temp_dir: "/tmp/ppt_converter"
  
paths:
  upload_dir: "/data/uploads"
  output_dir: "/data/outputs"
  log_dir: "/var/log/ppt-converter"
```

## 配置验证

服务启动时会自动验证配置：

1. **目录检查**: 检查配置的目录是否存在或可创建
2. **权限检查**: 检查目录读写权限
3. **数值验证**: 验证数值配置的合理性
4. **依赖检查**: 检查LibreOffice等依赖是否可用

### 常见配置错误

| 错误 | 原因 | 解决方案 |
|------|------|----------|
| Permission denied | 目录权限不足 | 修改目录权限或更改配置路径 |
| Invalid timeout | 超时时间设置不合理 | 设置合理的超时时间（30-600秒） |
| Directory not found | 配置的目录不存在 | 创建目录或修改配置 |
| Config file not found | 配置文件不存在 | 使用默认配置或创建配置文件 |

## 最佳实践

### 1. 生产环境建议

```yaml
# 生产环境配置建议
converter:
  max_file_size: 52428800    # 限制文件大小防止滥用
  timeout: 180               # 较短超时时间
  cleanup_after: 1800        # 频繁清理临时文件
  file_retention: 43200      # 较短保留时间

logging:
  level: "WARNING"           # 减少日志输出
  file_backup_count: 10      # 保留更多日志备份
```

### 2. 安全配置

```yaml
# 安全相关配置
flask:
  MAX_CONTENT_LENGTH: 52428800  # 限制上传大小

converter:
  allowed_extensions:           # 严格限制文件类型
    - "pptx"                    # 只允许新格式
  
paths:
  # 使用专用目录，避免系统目录
  upload_dir: "/var/lib/ppt-converter/uploads"
  output_dir: "/var/lib/ppt-converter/outputs"
  temp_dir: "/var/lib/ppt-converter/temp"
```

### 3. 性能调优

```yaml
# 性能优化配置
converter:
  cleanup_interval: 900      # 更频繁的清理
  file_retention: 1800       # 更短的保留时间
  timeout: 120               # 更短的超时时间

logging:
  level: "ERROR"             # 最少日志输出
  file_max_bytes: 104857600  # 更大的日志文件
```

## 配置工具

### 配置验证工具

```bash
# 验证配置文件
python -c "from src.utils.config import get_config; print('配置加载成功')"
```

### 配置查看工具

```bash
# 查看当前配置
python src/utils/config.py
```

### 配置生成工具

可以创建简单的配置生成脚本：

```python
#!/usr/bin/env python3
import yaml

def generate_config():
    config = {
        'flask': {'port': 5000, 'host': '0.0.0.0'},
        'converter': {'temp_dir': '/tmp/ppt_converter'},
        'paths': {
            'upload_dir': '/tmp/ppt_uploads',
            'output_dir': '/tmp/ppt_outputs'
        }
    }
    
    with open('config/custom.yml', 'w') as f:
        yaml.dump(config, f, default_flow_style=False)

if __name__ == '__main__':
    generate_config()
```