#!/bin/bash
# TikTok无人直播系统 - 打包脚本
# 创建可执行安装包

set -e

echo "🚀 开始打包TikTok无人直播系统..."

# 项目信息
PROJECT_NAME="TikTok无人直播系统"
PROJECT_VERSION="1.0.0"
BUILD_DIR="build"
DIST_DIR="dist"

# 清理旧的构建文件
echo "🧹 清理旧的构建文件..."
rm -rf $BUILD_DIR $DIST_DIR

# 创建构建目录
mkdir -p $BUILD_DIR/{backend,frontend,data/{uploads,logs,temp,database}}
mkdir -p $DIST_DIR

# 复制后端文件
echo "📦 打包后端文件..."
cp -r backend/*.py $BUILD_DIR/backend/
cp -r backend/requirements.txt $BUILD_DIR/backend/
cp -r backend/{models,routes,services,utils} $BUILD_DIR/backend/
cp backend/Dockerfile $BUILD_DIR/backend/

# 复制前端文件
echo "📦 打包前端文件..."
cp -r frontend/* $BUILD_DIR/frontend/

# 复制配置文件
echo "📦 复制配置文件..."
cp docker-compose.yml $BUILD_DIR/
cp nginx.conf $BUILD_DIR/
cp .gitignore $BUILD_DIR/
cp TODO.md $BUILD_DIR/

# 创建启动脚本
echo "📝 创建启动脚本..."
cat > $BUILD_DIR/start.sh << 'EOF'
#!/bin/bash
# TikTok无人直播系统 - 启动脚本

set -e

echo "🚀 启动TikTok无人直播系统..."

# 检查Docker是否安装
if ! command -v docker &> /dev/null; then
    echo "❌ Docker未安装，请先安装Docker"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose未安装，请先安装Docker Compose"
    exit 1
fi

# 创建数据目录
mkdir -p data/{uploads,logs,temp,database}

# 设置权限
chmod 755 data/
chmod 777 data/uploads data/logs data/temp data/database

# 启动服务
echo "🐳 启动Docker容器..."
docker-compose up -d

echo "✅ 系统启动成功！"
echo "📱 前端地址: http://localhost"
echo "🔧 后端API: http://localhost:5000/api"
echo "📊 健康检查: http://localhost:5000/api/health"
echo ""
echo "📋 常用命令:"
echo "  查看日志: docker-compose logs -f"
echo "  停止服务: docker-compose down"
echo "  重启服务: docker-compose restart"
EOF

chmod +x $BUILD_DIR/start.sh

# 创建停止脚本
echo "📝 创建停止脚本..."
cat > $BUILD_DIR/stop.sh << 'EOF'
#!/bin/bash
# TikTok无人直播系统 - 停止脚本

echo "🛑 停止TikTok无人直播系统..."
docker-compose down
echo "✅ 系统已停止"
EOF

chmod +x $BUILD_DIR/stop.sh

# 创建安装脚本
echo "📝 创建安装脚本..."
cat > $BUILD_DIR/install.sh << 'EOF'
#!/bin/bash
# TikTok无人直播系统 - 安装脚本

set -e

echo "🔧 安装TikTok无人直播系统..."

# 检查权限
if [[ $EUID -ne 0 ]]; then
    echo "⚠️  建议使用root权限运行安装脚本"
fi

# 安装Docker（如果未安装）
if ! command -v docker &> /dev/null; then
    echo "📦 安装Docker..."
    curl -fsSL https://get.docker.com | sh
    systemctl enable docker
    systemctl start docker
fi

# 安装Docker Compose（如果未安装）
if ! command -v docker-compose &> /dev/null; then
    echo "📦 安装Docker Compose..."
    curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose
fi

# 创建系统服务
echo "🔧 创建系统服务..."
cat > /etc/systemd/system/tiktok-live.service << 'EOF'
[Unit]
Description=TikTok无人直播系统
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/opt/tiktok-live
ExecStart=/opt/tiktok-live/start.sh
ExecStop=/opt/tiktok-live/stop.sh
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
EOF

# 复制文件到系统目录
echo "📦 复制文件到系统目录..."
mkdir -p /opt/tiktok-live
cp -r ./* /opt/tiktok-live/
cd /opt/tiktok-live

# 设置权限
chmod +x start.sh stop.sh

# 启用服务
systemctl daemon-reload
systemctl enable tiktok-live.service

echo "✅ 安装完成！"
echo "🚀 启动服务: systemctl start tiktok-live"
echo "🛑 停止服务: systemctl stop tiktok-live"
echo "📊 查看状态: systemctl status tiktok-live"
EOF

chmod +x $BUILD_DIR/install.sh

# 创建README文件
echo "📝 创建README文件..."
cat > $BUILD_DIR/README.md << 'EOF'
# TikTok无人直播系统 v1.0.0

## 系统介绍
TikTok无人直播系统是一套专业的自动化直播解决方案，支持多用户、多系统部署，具备完整的商业化能力。

## 功能特性
- ✅ TikTok账号管理
- ✅ 自动推流控制
- ✅ 媒体文件管理
- ✅ 商品绑定功能
- ✅ 弹幕监听与智能切换
- ✅ 多用户权限管理
- ✅ 系统监控与日志
- ✅ Docker容器化部署

## 快速开始

### 方法一：Docker Compose（推荐）
```bash
# 启动系统
./start.sh

# 停止系统
./stop.sh
```

### 方法二：系统服务安装
```bash
# 安装为系统服务
sudo ./install.sh

# 启动服务
sudo systemctl start tiktok-live

# 查看状态
sudo systemctl status tiktok-live
```

## 访问地址
- 前端界面: http://localhost
- 后端API: http://localhost:5000/api
- 健康检查: http://localhost:5000/api/health

## 系统要求
- Docker 20.10+
- Docker Compose 1.29+
- 内存: 2GB+
- 存储: 10GB+

## 技术支持
如有问题，请查看日志文件或联系技术支持。

## 版权信息
© 2024 TikTok无人直播系统 - 保留所有权利
EOF

# 创建压缩包
echo "📦 创建安装包..."
cd $BUILD_DIR
tar -czf ../$DIST_DIR/tiktok-live-system-v${PROJECT_VERSION}.tar.gz .
cd ..

# 创建ZIP包
cd $BUILD_DIR
zip -r ../$DIST_DIR/tiktok-live-system-v${PROJECT_VERSION}.zip .
cd ..

echo "✅ 打包完成！"
echo "📦 安装包已创建:"
echo "  - $DIST_DIR/tiktok-live-system-v${PROJECT_VERSION}.tar.gz"
echo "  - $DIST_DIR/tiktok-live-system-v${PROJECT_VERSION}.zip"
echo ""
echo "🚀 使用方法:"
echo "  1. 解压安装包"
echo "  2. 运行 ./start.sh 启动系统"
echo "  3. 访问 http://localhost 使用系统"