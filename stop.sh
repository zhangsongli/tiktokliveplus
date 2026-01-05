#!/bin/bash
# TikTok无人直播系统 - 停止脚本

echo "🛑 停止TikTok无人直播系统..."

# 停止后端服务
if [ -f logs/backend.pid ]; then
    BACKEND_PID=$(cat logs/backend.pid)
    if kill -0 $BACKEND_PID 2>/dev/null; then
        echo "🛑 停止后端API服务 (PID: $BACKEND_PID)..."
        kill $BACKEND_PID
        rm -f logs/backend.pid
        echo "✅ 后端API服务已停止"
    else
        echo "⚠️  后端服务未运行"
        rm -f logs/backend.pid
    fi
else
    echo "⚠️  后端服务PID文件不存在"
fi

# 停止前端服务
if [ -f logs/frontend.pid ]; then
    FRONTEND_PID=$(cat logs/frontend.pid)
    if kill -0 $FRONTEND_PID 2>/dev/null; then
        echo "🛑 停止前端服务 (PID: $FRONTEND_PID)..."
        kill $FRONTEND_PID
        rm -f logs/frontend.pid
        echo "✅ 前端服务已停止"
    else
        echo "⚠️  前端服务未运行"
        rm -f logs/frontend.pid
    fi
else
    echo "⚠️  前端服务PID文件不存在"
fi

# 清理临时文件
echo "🧹 清理临时文件..."
rm -f logs/*.pid

echo ""
echo "✅ TikTok无人直播系统已完全停止"