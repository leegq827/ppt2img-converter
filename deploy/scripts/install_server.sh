#!/bin/bash
# Linux服务器PPT转图片服务安装脚本

set -e

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查是否为root用户
check_root() {
    if [ "$EUID" -ne 0 ]; then
        log_error "请使用root权限运行此脚本"
        log_info "使用方法: sudo $0"
        exit 1
    fi
}

# 检测Linux发行版
detect_os() {
    if [ -f /etc/os-release ]; then
        . /etc/os-release
        OS=$NAME
        VER=$VERSION_ID
        log_info "检测到操作系统: $OS $VER"
    else
        log_error "无法检测操作系统版本"
        exit 1
    fi
}

# 更新系统包
update_system() {
    log_info "更新系统包..."
    
    if [[ $OS == *"Ubuntu"* ]] || [[ $OS == *"Debian"* ]]; then
        apt-get update
        apt-get upgrade -y
    elif [[ $OS == *"CentOS"* ]] || [[ $OS == *"Red Hat"* ]] || [[ $OS == *"Rocky"* ]]; then
        yum update -y
    elif [[ $OS == *"Fedora"* ]]; then
        dnf update -y
    else
        log_warn "未知的Linux发行版，跳过系统更新"
    fi
}

# 安装基础依赖
install_basic_deps() {
    log_info "安装基础依赖..."
    
    if [[ $OS == *"Ubuntu"* ]] || [[ $OS == *"Debian"* ]]; then
        apt-get install -y \
            python3 \
            python3-pip \
            python3-venv \
            python3-dev \
            wget \
            curl \
            unzip \
            git
    elif [[ $OS == *"CentOS"* ]] || [[ $OS == *"Red Hat"* ]] || [[ $OS == *"Rocky"* ]]; then
        yum install -y \
            python3 \
            python3-pip \
            python3-devel \
            wget \
            curl \
            unzip \
            git
    elif [[ $OS == *"Fedora"* ]]; then
        dnf install -y \
            python3 \
            python3-pip \
            python3-devel \
            wget \
            curl \
            unzip \
            git
    fi
}

# 安装LibreOffice
install_libreoffice() {
    log_info "安装LibreOffice..."
    
    if [[ $OS == *"Ubuntu"* ]] || [[ $OS == *"Debian"* ]]; then
        apt-get install -y libreoffice
    elif [[ $OS == *"CentOS"* ]] || [[ $OS == *"Red Hat"* ]] || [[ $OS == *"Rocky"* ]]; then
        yum install -y libreoffice
    elif [[ $OS == *"Fedora"* ]]; then
        dnf install -y libreoffice
    else
        log_warn "尝试从官网下载LibreOffice..."
        
        # 下载并安装LibreOffice
        cd /tmp
        if [ "$(uname -m)" = "x86_64" ]; then
            wget -O libreoffice.tar.gz "https://download.libreoffice.org/libreoffice/old/7.6.7/deb/x86_64/LibreOffice_7.6.7_Linux_x86-64_deb.tar.gz"
        else
            log_error "不支持的架构: $(uname -m)"
            exit 1
        fi
        
        tar -xzf libreoffice.tar.gz
        cd LibreOffice_*_Linux_x86-64_deb/DEBS/
        dpkg -i *.deb || apt-get install -f -y
        cd /
        rm -rf /tmp/LibreOffice_* /tmp/libreoffice.tar.gz
    fi
    
    # 验证安装
    if command -v libreoffice >/dev/null 2>&1; then
        log_info "LibreOffice安装成功: $(libreoffice --version)"
    else
        log_error "LibreOffice安装失败"
        exit 1
    fi
}

# 安装ImageMagick（可选）
install_imagemagick() {
    log_info "安装ImageMagick..."
    
    if [[ $OS == *"Ubuntu"* ]] || [[ $OS == *"Debian"* ]]; then
        apt-get install -y imagemagick
        # 配置ImageMagick策略
        sed -i 's/<policy domain="coder" rights="none" pattern="PDF" \/>/<policy domain="coder" rights="read|write" pattern="PDF" \/>/g' /etc/ImageMagick-6/policy.xml 2>/dev/null || true
    elif [[ $OS == *"CentOS"* ]] || [[ $OS == *"Red Hat"* ]] || [[ $OS == *"Rocky"* ]]; then
        yum install -y ImageMagick
    elif [[ $OS == *"Fedora"* ]]; then
        dnf install -y ImageMagick
    fi
}

# 安装虚拟显示器
install_xvfb() {
    log_info "安装虚拟显示器..."
    
    if [[ $OS == *"Ubuntu"* ]] || [[ $OS == *"Debian"* ]]; then
        apt-get install -y xvfb
    elif [[ $OS == *"CentOS"* ]] || [[ $OS == *"Red Hat"* ]] || [[ $OS == *"Rocky"* ]]; then
        yum install -y xorg-x11-server-Xvfb
    elif [[ $OS == *"Fedora"* ]]; then
        dnf install -y xorg-x11-server-Xvfb
    fi
}

# 安装字体
install_fonts() {
    log_info "安装字体..."
    
    if [[ $OS == *"Ubuntu"* ]] || [[ $OS == *"Debian"* ]]; then
        apt-get install -y \
            fonts-liberation \
            fonts-dejavu \
            fonts-noto-cjk \
            ttf-wqy-microhei \
            ttf-wqy-zenhei
    elif [[ $OS == *"CentOS"* ]] || [[ $OS == *"Red Hat"* ]] || [[ $OS == *"Rocky"* ]]; then
        yum install -y \
            liberation-fonts \
            dejavu-fonts \
            google-noto-cjk-fonts
    elif [[ $OS == *"Fedora"* ]]; then
        dnf install -y \
            liberation-fonts \
            dejavu-fonts \
            google-noto-cjk-fonts
    fi
}

# 创建应用用户
create_app_user() {
    log_info "创建应用用户..."
    
    if id "pptuser" &>/dev/null; then
        log_warn "用户pptuser已存在"
    else
        useradd -m -s /bin/bash pptuser
        log_info "用户pptuser创建成功"
    fi
}

# 创建应用目录
create_app_dirs() {
    log_info "创建应用目录..."
    
    APP_DIR="/opt/ppt-converter"
    DATA_DIR="/var/lib/ppt-converter"
    LOG_DIR="/var/log/ppt-converter"
    
    mkdir -p $APP_DIR $DATA_DIR $LOG_DIR
    mkdir -p $DATA_DIR/{uploads,outputs,temp}
    
    chown -R pptuser:pptuser $APP_DIR $DATA_DIR $LOG_DIR
    
    log_info "应用目录创建完成: $APP_DIR"
}

# 安装Python依赖
install_python_deps() {
    log_info "安装Python依赖..."
    
    # 升级pip
    python3 -m pip install --upgrade pip
    
    # 安装依赖
    if [ -f "requirements_server.txt" ]; then
        pip3 install -r requirements_server.txt
    else
        log_warn "requirements_server.txt不存在，手动安装依赖"
        pip3 install flask flask-cors gunicorn python-pptx Pillow
    fi
}

# 复制应用文件
copy_app_files() {
    log_info "复制应用文件..."
    
    APP_DIR="/opt/ppt-converter"
    
    # 复制核心文件
    cp -r src/ $APP_DIR/ 2>/dev/null || log_warn "src目录不存在"
    cp main.py $APP_DIR/ 2>/dev/null || log_warn "main.py不存在"
    cp requirements.txt $APP_DIR/ 2>/dev/null || true
    cp -r config/ $APP_DIR/ 2>/dev/null || log_warn "config目录不存在"
    
    # 设置权限
    chown -R pptuser:pptuser $APP_DIR
}

# 创建systemd服务
create_systemd_service() {
    log_info "创建systemd服务..."
    
    # 复制服务文件
    if [ -f "deploy/systemd/ppt-converter.service" ]; then
        cp deploy/systemd/ppt-converter.service /etc/systemd/system/
    else
        # 创建默认服务文件
        cat > /etc/systemd/system/ppt-converter.service << 'EOF'
[Unit]
Description=PPT to Image Converter API Service
After=network.target

[Service]
Type=simple
User=pptuser
Group=pptuser
WorkingDirectory=/opt/ppt-converter
Environment=DISPLAY=:99
Environment=PYTHONPATH=/opt/ppt-converter/src
ExecStartPre=/bin/bash -c 'Xvfb :99 -screen 0 1024x768x24 -ac +extension GLX & echo $! > /var/run/ppt-converter-xvfb.pid'
ExecStart=/usr/local/bin/gunicorn --bind 0.0.0.0:5000 --workers 2 --timeout 300 --chdir /opt/ppt-converter src.api.server:app
ExecStop=/bin/kill -s QUIT $MAINPID
ExecStopPost=/bin/bash -c 'kill $(cat /var/run/ppt-converter-xvfb.pid 2>/dev/null) 2>/dev/null || true'
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF
    fi

    systemctl daemon-reload
    systemctl enable ppt-converter
    
    log_info "systemd服务创建完成"
}

# 配置防火墙
configure_firewall() {
    log_info "配置防火墙..."
    
    # Ubuntu/Debian - ufw
    if command -v ufw >/dev/null 2>&1; then
        ufw allow 5000/tcp
        log_info "ufw防火墙规则已添加"
    fi
    
    # CentOS/RHEL - firewalld
    if command -v firewall-cmd >/dev/null 2>&1; then
        firewall-cmd --permanent --add-port=5000/tcp
        firewall-cmd --reload
        log_info "firewalld防火墙规则已添加"
    fi
    
    # iptables备用方案
    if command -v iptables >/dev/null 2>&1; then
        iptables -I INPUT -p tcp --dport 5000 -j ACCEPT
        log_info "iptables防火墙规则已添加"
    fi
}

# 测试安装
test_installation() {
    log_info "测试安装..."
    
    # 测试LibreOffice
    if command -v libreoffice >/dev/null 2>&1; then
        log_info "✓ LibreOffice测试通过"
    else
        log_error "✗ LibreOffice测试失败"
        return 1
    fi
    
    # 测试Python依赖
    python3 -c "import flask, pptx, PIL" 2>/dev/null && log_info "✓ Python依赖测试通过" || log_error "✗ Python依赖测试失败"
    
    # 测试Xvfb
    if command -v Xvfb >/dev/null 2>&1; then
        log_info "✓ Xvfb测试通过"
    else
        log_warn "Xvfb未安装，某些功能可能受限"
    fi
}

# 显示安装结果
show_result() {
    log_info "安装完成!"
    echo
    echo "================================"
    echo "PPT转图片服务安装完成"
    echo "================================"
    echo "应用目录: /opt/ppt-converter"
    echo "数据目录: /var/lib/ppt-converter"
    echo "日志目录: /var/log/ppt-converter"
    echo
    echo "启动服务:"
    echo "  systemctl start ppt-converter"
    echo
    echo "查看状态:"
    echo "  systemctl status ppt-converter"
    echo
    echo "查看日志:"
    echo "  journalctl -u ppt-converter -f"
    echo
    echo "API端点:"
    echo "  http://localhost:5000/api/v1/health"
    echo "  http://localhost:5000/api/v1/convert"
    echo
    echo "================================"
}

# 主函数
main() {
    log_info "开始安装PPT转图片服务..."
    
    check_root
    detect_os
    update_system
    install_basic_deps
    install_libreoffice
    install_imagemagick
    install_xvfb
    install_fonts
    create_app_user
    create_app_dirs
    install_python_deps
    copy_app_files
    create_systemd_service
    configure_firewall
    test_installation
    show_result
    
    log_info "安装脚本执行完成"
}

# 运行主函数
main "$@"