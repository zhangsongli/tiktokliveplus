#!/bin/bash

# TikTok无人直播系统 - 一键启动脚本
# 启动后端和前端服务

echo "🚀 正在启动 TikTok 无人直播系统..."

# 检查端口是否被占用
check_port() {
    if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null ; then
        echo "❌ 端口 $1 已被占用"
        return 1
    else
        return 0
    fi
}

# 启动后端服务
echo "📡 启动后端服务..."
cd backend

if check_port 5000; then
    echo "✅ 后端端口 5000 可用"
    nohup python start.py --port 5000 > backend.log 2>&1 &
    BACKEND_PID=$!
    echo "📝 后端服务已启动 (PID: $BACKEND_PID)"
    sleep 3
else
    echo "⚠️  后端端口 5000 被占用，尝试端口 5001"
    if check_port 5001; then
        nohup python start.py --port 5001 > backend.log 2>&1 &
        BACKEND_PID=$!
        echo "📝 后端服务已启动在端口 5001 (PID: $BACKEND_PID)"
        sleep 3
    else
        echo "❌ 端口 5001 也被占用，请手动检查端口使用情况"
        exit 1
    fi
fi

cd ..

# 启动前端服务
echo "🎨 启动前端服务..."
cd frontend

if check_port 3000; then
    echo "✅ 前端端口 3000 可用"
    nohup npm run dev -- --port 3000 > frontend.log 2>&1 &
    FRONTEND_PID=$!
    echo "📝 前端服务已启动 (PID: $FRONTEND_PID)"
else
    echo "⚠️  前端端口 3000 被占用，尝试端口 3001"
    if check_port 3001; then
        nohup npm run dev -- --port 3001 > frontend.log 2>&1 &
        FRONTEND_PID=$!
        echo "📝 前端服务已启动在端口 3001 (PID: $FRONTEND_PID)"
    else
        echo "❌ 端口 3001 也被占用，请手动检查端口使用情况"
        exit 1
    fi
fi

cd ..

# 保存PID到文件
echo $BACKEND_PID > backend.pid
echo $FRONTEND_PID > frontend.pid

echo ""
echo "🎉 TikTok 无人直播系统启动成功！"
echo "=================================="
echo "📡 后端服务: http://localhost:5000"
echo "🎨 前端服务: http://localhost:3000"
echo "📊 系统状态: 运行中"
echo ""
echo "🔧 管理命令:"
echo "  查看日志: tail -f backend.log 或 tail -f frontend.log"
echo "  停止服务: ./stop.sh"
echo "  重启服务: ./restart.sh"
echo ""
echo "🚀 系统已就绪，开始您的无人直播之旅！"