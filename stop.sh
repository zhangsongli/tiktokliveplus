#!/bin/bash

# TikTok无人直播系统 - 停止脚本
# 停止所有相关服务

echo "🛑 正在停止 TikTok 无人直播系统..."

# 停止后端服务
if [ -f "backend.pid" ]; then
    BACKEND_PID=$(cat backend.pid)
    if kill -0 $BACKEND_PID 2>/dev/null; then
        echo "📡 停止后端服务 (PID: $BACKEND_PID)"
        kill $BACKEND_PID
        sleep 2
        # 强制终止如果还在运行
        if kill -0 $BACKEND_PID 2>/dev/null; then
            kill -9 $BACKEND_PID
        fi
    fi
    rm -f backend.pid
fi

# 停止前端服务
if [ -f "frontend.pid" ]; then
    FRONTEND_PID=$(cat frontend.pid)
    if kill -0 $FRONTEND_PID 2>/dev/null; then
        echo "🎨 停止前端服务 (PID: $FRONTEND_PID)"
        kill $FRONTEND_PID
        sleep 2
        # 强制终止如果还在运行
        if kill -0 $FRONTEND_PID 2>/dev/null; then
            kill -9 $FRONTEND_PID
        fi
    fi
    rm -f frontend.pid
fi

# 清理日志文件
echo "🧹 清理日志文件..."
rm -f backend.log frontend.log

echo "✅ TikTok 无人直播系统已停止"