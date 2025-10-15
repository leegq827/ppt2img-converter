# Linux服务器部署指南

## 🚀 快速部署

### 方法1: 自动安装脚本（推荐）

```bash
# 下载代码到服务器
git clone <repository-url> /opt/ppt-converter-source
cd /opt/ppt-converter-source

# 运行自动安装脚本
sudo ./install_server.sh

# 启动服务
sudo systemctl start ppt-converter
sudo systemctl status ppt-converter
```

### 方法2: Docker部署

```bash
# 构建镜像
docker build -t ppt-converter .

# 运行容器
docker run -d \
  --name ppt-converter \
  -p 5000:5000 \
  --restart unless-stopped \
  ppt-converter

# 或使用docker-compose
docker-compose up -d
```

## 📋 系统要求

### 最低配置
- **CPU**: 2核心
- **内存**: 4GB RAM
- **磁盘**: 10GB可用空间
- **操作系统**: Ubuntu 20.04+, CentOS 7+, Debian 10+

### 推荐配置
- **CPU**: 4核心或更多
- **内存**: 8GB RAM或更多
- **磁盘**: 50GB SSD存储
- **网络**: 100Mbps带宽

## 🔧 手动安装步骤

### 1. 安装系统依赖

#### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install -y \
    python3 python3-pip python3-venv \
    libreoffice imagemagick xvfb \
    fonts-liberation fonts-dejavu fonts-noto-cjk
```

#### CentOS/RHEL
```bash
sudo yum update
sudo yum install -y \
    python3 python3-pip \
    libreoffice ImageMagick xorg-x11-server-Xvfb \
    liberation-fonts dejavu-fonts
```

### 2. 配置ImageMagick
```bash
# 修改ImageMagick策略允许PDF处理
sudo sed -i 's/<policy domain="coder" rights="none" pattern="PDF" \/>/<policy domain="coder" rights="read|write" pattern="PDF" \/>/g' /etc/ImageMagick-6/policy.xml
```

### 3. 创建应用用户和目录
```bash
# 创建用户
sudo useradd -m pptuser

# 创建目录
sudo mkdir -p /opt/ppt-converter /var/lib/ppt-converter /var/log/ppt-converter
sudo chown -R pptuser:pptuser /opt/ppt-converter /var/lib/ppt-converter /var/log/ppt-converter
```

### 4. 安装Python依赖
```bash
sudo pip3 install -r requirements_server.txt
```

### 5. 复制应用文件
```bash
sudo cp server_ppt_converter.py api_server.py /opt/ppt-converter/
sudo chown -R pptuser:pptuser /opt/ppt-converter
```

### 6. 配置systemd服务
```bash
sudo cp ppt-converter.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable ppt-converter
```

## 🔧 配置文件

### systemd服务文件 (`/etc/systemd/system/ppt-converter.service`)
```ini
[Unit]
Description=PPT to Image Converter API Service
After=network.target

[Service]
Type=simple
User=pptuser
Group=pptuser
WorkingDirectory=/opt/ppt-converter
Environment=DISPLAY=:99
ExecStartPre=/bin/bash -c 'Xvfb :99 -screen 0 1024x768x24 -ac +extension GLX & echo $! > /var/run/ppt-converter-xvfb.pid'
ExecStart=/usr/local/bin/gunicorn --bind 0.0.0.0:5000 --workers 2 --timeout 300 api_server:app
ExecStop=/bin/kill -s QUIT $MAINPID
ExecStopPost=/bin/bash -c 'kill $(cat /var/run/ppt-converter-xvfb.pid 2>/dev/null) 2>/dev/null || true'
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### Nginx反向代理配置 (可选)
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # 增加超时时间
        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
        
        # 增加上传文件大小限制
        client_max_body_size 100M;
    }
}
```

## 📡 API接口说明

### 健康检查
```bash
curl http://localhost:5000/api/v1/health
```

### 转换PPT
```bash
curl -X POST \
  http://localhost:5000/api/v1/convert \
  -F "file=@presentation.pptx" \
  -F "format=png"
```

### 查看任务状态
```bash
curl http://localhost:5000/api/v1/status/{task_id}
```

### 下载转换结果
```bash
curl -O http://localhost:5000/api/v1/download/{task_id}
```

### 列出所有任务
```bash
curl http://localhost:5000/api/v1/list
```

## 🧪 测试服务

### 使用测试客户端
```bash
# 健康检查
python3 client_test.py --health

# 创建测试PPT并转换
python3 client_test.py --create-test

# 转换指定文件
python3 client_test.py --file presentation.pptx --format png
```

### 使用curl测试
```bash
# 上传并转换文件
curl -X POST \
  -F "file=@test.pptx" \
  -F "format=png" \
  http://localhost:5000/api/v1/convert
```

## 📊 监控和维护

### 查看服务状态
```bash
# 服务状态
sudo systemctl status ppt-converter

# 实时日志
sudo journalctl -u ppt-converter -f

# 系统资源监控
htop
```

### 性能调优

#### 1. 调整Gunicorn工作进程数
```bash
# 在systemd服务文件中修改
ExecStart=/usr/local/bin/gunicorn --bind 0.0.0.0:5000 --workers 4 --timeout 300 api_server:app
```

#### 2. 配置Redis缓存（可选）
```bash
# 安装Redis
sudo apt-get install redis-server

# 配置应用使用Redis
export REDIS_URL=redis://localhost:6379/0
```

#### 3. 磁盘清理
```bash
# 设置定时清理任务
echo "0 2 * * * find /tmp/ppt_* -type f -mtime +1 -delete" | sudo crontab -
```

### 备份和恢复

#### 备份配置
```bash
#!/bin/bash
# backup.sh
tar -czf ppt-converter-backup-$(date +%Y%m%d).tar.gz \
  /opt/ppt-converter \
  /etc/systemd/system/ppt-converter.service \
  /var/lib/ppt-converter
```

#### 恢复配置
```bash
tar -xzf ppt-converter-backup-*.tar.gz -C /
sudo systemctl daemon-reload
sudo systemctl restart ppt-converter
```

## 🛡️ 安全配置

### 1. 防火墙配置
```bash
# Ubuntu (ufw)
sudo ufw allow 5000/tcp

# CentOS (firewalld)  
sudo firewall-cmd --permanent --add-port=5000/tcp
sudo firewall-cmd --reload
```

### 2. 文件权限
```bash
# 设置适当的文件权限
sudo chmod 644 /opt/ppt-converter/*.py
sudo chmod -R 755 /var/lib/ppt-converter
sudo chmod -R 644 /var/log/ppt-converter
```

### 3. 资源限制
```bash
# 在systemd服务中添加资源限制
[Service]
LimitNOFILE=65536
MemoryMax=2G
CPUQuota=200%
```

## 🚨 故障排除

### 常见问题

#### 1. LibreOffice未找到
```bash
# 检查安装
libreoffice --version

# 重新安装
sudo apt-get install --reinstall libreoffice
```

#### 2. Xvfb启动失败
```bash
# 手动启动测试
Xvfb :99 -screen 0 1024x768x24 &
export DISPLAY=:99
```

#### 3. 权限问题
```bash
# 检查文件权限
ls -la /opt/ppt-converter/
sudo chown -R pptuser:pptuser /opt/ppt-converter/
```

#### 4. 内存不足
```bash
# 监控内存使用
free -h
ps aux | grep ppt-converter

# 增加交换空间
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

### 日志分析
```bash
# 应用日志
sudo journalctl -u ppt-converter --since "1 hour ago"

# 系统日志
sudo tail -f /var/log/syslog | grep ppt

# 错误日志
sudo journalctl -u ppt-converter --priority=err
```

## 📈 扩展部署

### 负载均衡配置
```bash
# 使用Nginx负载均衡多个实例
upstream ppt_converter {
    server 127.0.0.1:5000;
    server 127.0.0.1:5001;
    server 127.0.0.1:5002;
}

server {
    location / {
        proxy_pass http://ppt_converter;
    }
}
```

### Docker Swarm集群
```yaml
version: '3.8'
services:
  ppt-converter:
    image: ppt-converter:latest
    deploy:
      replicas: 3
      resources:
        limits:
          memory: 2G
        reservations:
          memory: 1G
    ports:
      - "5000:5000"
```

## 📞 技术支持

如果遇到问题，请检查：
1. 系统要求是否满足
2. 依赖是否正确安装
3. 服务配置是否正确
4. 日志文件中的错误信息

联系方式：
- 查看应用日志：`sudo journalctl -u ppt-converter -f`
- 检查系统状态：`systemctl status ppt-converter`
- 验证API：`curl http://localhost:5000/api/v1/health`