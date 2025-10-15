# 项目结构说明

## 📁 目录结构

```
ppt-converter/
├── README.md                    # 项目主文档
├── main.py                     # 主入口文件
├── requirements.txt            # Python依赖列表
│
├── src/                        # 源代码目录
│   ├── __init__.py            # 包初始化
│   ├── core/                  # 核心模块
│   │   ├── __init__.py
│   │   └── converter.py       # PPT转换核心逻辑
│   ├── api/                   # API服务模块
│   │   ├── __init__.py
│   │   └── server.py          # Flask API服务器
│   └── utils/                 # 工具模块
│       ├── __init__.py
│       ├── config.py          # 配置管理
│       └── logger.py          # 日志管理
│
├── config/                    # 配置文件目录
│   ├── default.yml           # 默认配置
│   └── production.yml        # 生产环境配置
│
├── deploy/                   # 部署相关文件
│   ├── docker/              # Docker部署
│   │   ├── Dockerfile       # Docker镜像定义
│   │   ├── docker-compose.yml # Docker编排
│   │   └── docker-entrypoint.sh # 容器启动脚本
│   ├── systemd/             # systemd服务
│   │   └── ppt-converter.service # 系统服务定义
│   └── scripts/             # 部署脚本
│       └── install_server.sh # 服务器安装脚本
│
├── docs/                    # 项目文档
│   ├── README.md           # 详细说明文档
│   ├── QUICKSTART.md       # 快速开始指南
│   ├── SERVER_DEPLOYMENT.md # 服务器部署指南
│   ├── API.md              # API接口文档
│   └── CONFIGURATION.md    # 配置说明
│
├── tests/                  # 测试文件
│   ├── __init__.py        # 测试包初始化
│   ├── test_api.py        # API测试
│   └── test_config.py     # 配置测试
│
├── examples/              # 示例文件
│   ├── client_test.py    # API客户端示例
│   └── demo_ppt_converter.py # 演示转换器
│
├── data/                  # 数据目录（运行时创建）
│   ├── uploads/          # 上传文件目录
│   ├── outputs/          # 输出文件目录
│   └── temp/             # 临时文件目录
│
└── logs/                  # 日志目录（运行时创建）
```

## 📋 文件说明

### 核心文件

| 文件 | 说明 |
|------|------|
| `main.py` | 主入口文件，支持多种运行模式 |
| `requirements.txt` | Python依赖包列表 |
| `README.md` | 项目主文档和使用说明 |

### 源代码 (`src/`)

#### 核心模块 (`src/core/`)
- `converter.py`: PPT转换核心逻辑
  - `ServerPPTConverter`: 服务器端转换器类
  - 支持LibreOffice转换引擎
  - 文件验证、临时文件管理
  - 转换流程：PPT → PDF → 图片

#### API模块 (`src/api/`)
- `server.py`: Flask API服务器
  - RESTful API接口
  - 文件上传和下载
  - 任务状态管理
  - 自动清理机制

#### 工具模块 (`src/utils/`)
- `config.py`: 配置管理
  - YAML配置文件加载
  - 环境变量覆盖
  - 多层配置合并
- `logger.py`: 日志管理
  - 结构化日志输出
  - 文件轮转日志
  - 多级日志控制

### 配置文件 (`config/`)

| 文件 | 说明 |
|------|------|
| `default.yml` | 默认配置，适用于开发环境 |
| `production.yml` | 生产环境配置，安全和性能优化 |

### 部署文件 (`deploy/`)

#### Docker部署 (`deploy/docker/`)
- `Dockerfile`: 容器镜像定义
- `docker-compose.yml`: 容器编排配置
- `docker-entrypoint.sh`: 容器启动脚本

#### 系统服务 (`deploy/systemd/`)
- `ppt-converter.service`: systemd服务定义

#### 部署脚本 (`deploy/scripts/`)
- `install_server.sh`: 自动安装脚本
  - 系统依赖安装
  - 应用部署
  - 服务配置

### 文档 (`docs/`)

| 文件 | 说明 |
|------|------|
| `README.md` | 详细项目说明 |
| `QUICKSTART.md` | 快速开始指南 |
| `SERVER_DEPLOYMENT.md` | 服务器部署详细指南 |
| `API.md` | API接口完整文档 |
| `CONFIGURATION.md` | 配置选项详细说明 |

### 测试 (`tests/`)

| 文件 | 说明 |
|------|------|
| `test_api.py` | API接口单元测试 |
| `test_config.py` | 配置系统单元测试 |

### 示例 (`examples/`)

| 文件 | 说明 |
|------|------|
| `client_test.py` | API客户端使用示例 |
| `demo_ppt_converter.py` | 演示版转换器 |

## 🚀 运行方式

### 1. 命令行模式
```bash
# 转换单个文件
python main.py convert presentation.pptx -o ./output

# 查看帮助
python main.py convert --help
```

### 2. API服务器模式
```bash
# 启动开发服务器
python main.py server --debug

# 启动生产服务器
python main.py server --port 5000
```

### 3. 测试模式
```bash
# 运行所有测试
python main.py test

# 或直接使用pytest
pytest tests/
```

## 🔧 开发指南

### 添加新功能

1. **核心功能**: 在 `src/core/` 中添加
2. **API接口**: 在 `src/api/server.py` 中添加路由
3. **配置选项**: 在 `config/default.yml` 中添加
4. **工具函数**: 在 `src/utils/` 中添加

### 测试开发

1. 在 `tests/` 目录下添加测试文件
2. 使用 `pytest` 运行测试
3. 确保代码覆盖率

### 文档维护

1. API变更需更新 `docs/API.md`
2. 配置变更需更新 `docs/CONFIGURATION.md`
3. 部署变更需更新 `docs/SERVER_DEPLOYMENT.md`

## 📦 部署方式

### 1. 直接部署
```bash
sudo ./deploy/scripts/install_server.sh
```

### 2. Docker部署
```bash
docker-compose -f deploy/docker/docker-compose.yml up -d
```

### 3. 手动部署
1. 安装系统依赖（LibreOffice等）
2. 安装Python依赖：`pip install -r requirements.txt`
3. 配置systemd服务
4. 启动服务

## 🔒 安全考虑

### 文件权限
- 源代码：只读权限
- 配置文件：受限读写权限
- 数据目录：应用用户读写权限
- 日志目录：应用用户写入权限

### 网络安全
- API服务默认监听所有接口
- 生产环境建议使用反向代理
- 考虑添加认证机制

### 数据安全
- 定期清理临时文件
- 限制上传文件大小
- 验证文件格式和内容

## 📈 扩展性

### 水平扩展
- 多个服务实例
- 负载均衡器
- 共享存储

### 功能扩展
- 支持更多文件格式
- 添加转换选项
- 集成消息队列

### 监控扩展
- 添加指标收集
- 集成APM系统
- 告警机制

这个项目结构遵循了现代Python项目的最佳实践，具有良好的可维护性、可扩展性和可部署性。