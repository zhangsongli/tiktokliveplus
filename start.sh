#!/bin/bash
# TikTok无人直播系统 - 启动脚本

set -e

echo "🚀 启动TikTok无人直播系统..."

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3未安装，请先安装Python3"
    exit 1
fi

# 检查端口是否被占用
if lsof -Pi :5001 -sTCP:LISTEN -t >/dev/null ; then
    echo "❌ 端口5001已被占用，请检查其他服务"
    exit 1
fi

# 进入后端目录
cd backend

# 安装依赖
echo "📦 安装Python依赖..."
pip3 install -r requirements.txt

# 创建上传目录
mkdir -p uploads

# 启动后端服务
echo "🚀 启动后端API服务..."
nohup python3 start.py --host 0.0.0.0 --port 5001 > ../logs/backend.log 2>&1 &

BACKEND_PID=$!
echo $BACKEND_PID > ../logs/backend.pid

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 5

# 检查服务是否启动成功
if curl -f http://localhost:5001/api/health >/dev/null 2>&1; then
    echo "✅ 后端API服务启动成功"
else
    echo "❌ 后端API服务启动失败"
    exit 1
fi

# 启动前端服务（可选）
if command -v python3 &> /dev/null; then
    echo "🚀 启动前端服务..."
    cd ..
    nohup python3 -m http.server 8080 > logs/frontend.log 2>&1 &
    FRONTEND_PID=$!
    echo $FRONTEND_PID > logs/frontend.pid
    echo "✅ 前端服务启动成功，访问 http://localhost:8080"
fi

echo ""
echo "🎉 TikTok无人直播系统启动完成！"
echo "📊 后端API: http://localhost:5001"
echo "🌐 前端界面: http://localhost:8080"
echo ""
echo "📋 查看日志:"
echo "  后端日志: tail -f logs/backend.log"
echo "  前端日志: tail -f logs/frontend.log"
echo ""
echo "🛑 停止服务: ./stop.sh"