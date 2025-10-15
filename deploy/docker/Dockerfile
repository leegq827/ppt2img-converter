# PPT转图片服务 - Docker镜像
FROM ubuntu:22.04

# 设置环境变量
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV DISPLAY=:99
ENV PYTHONPATH=/app/src

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    libreoffice \
    imagemagick \
    xvfb \
    fonts-liberation \
    fonts-dejavu \
    fonts-noto-cjk \
    wget \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 配置ImageMagick策略
RUN sed -i 's/<policy domain="coder" rights="none" pattern="PDF" \/>/<policy domain="coder" rights="read|write" pattern="PDF" \/>/g' /etc/ImageMagick-6/policy.xml

# 创建应用用户
RUN useradd -m -u 1000 pptuser

# 创建应用目录
WORKDIR /app

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip3 install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY src/ ./src/
COPY main.py ./
COPY config/ ./config/

# 创建必要目录
RUN mkdir -p /tmp/ppt_converter /tmp/ppt_uploads /tmp/ppt_outputs /var/log/ppt-converter

# 设置权限
RUN chown -R pptuser:pptuser /app /tmp/ppt_converter /tmp/ppt_uploads /tmp/ppt_outputs /var/log/ppt-converter

# 切换到应用用户
USER pptuser

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/api/v1/health || exit 1

# 暴露端口
EXPOSE 5000

# 复制启动脚本
COPY deploy/docker/docker-entrypoint.sh /app/
USER root
RUN chmod +x /app/docker-entrypoint.sh
USER pptuser

# 启动命令
ENTRYPOINT ["/app/docker-entrypoint.sh"]