#!/bin/bash
# Docker容器启动脚本

set -e

echo "正在启动PPT转图片服务..."

# 启动虚拟显示器
echo "启动Xvfb虚拟显示器..."
Xvfb :99 -screen 0 1024x768x24 -ac +extension GLX &
XVFB_PID=$!

# 等待Xvfb启动
sleep 2

# 设置显示器环境变量
export DISPLAY=:99

# 测试LibreOffice
echo "测试LibreOffice..."
libreoffice --version

# 启动API服务器
echo "启动API服务器..."
if [ "$1" = "gunicorn" ]; then
    # 使用Gunicorn启动（生产环境）
    exec gunicorn --bind 0.0.0.0:5000 --workers 2 --timeout 300 --max-requests 1000 --preload "src.api.server:app"
else
    # 使用Flask开发服务器（开发环境）
    exec python3 main.py server
fi

# 清理函数
cleanup() {
    echo "清理进程..."
    kill $XVFB_PID 2>/dev/null || true
    exit 0
}

# 注册清理函数
trap cleanup SIGTERM SIGINT

# 等待
wait