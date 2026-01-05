#!/bin/bash

# TikTok无人直播系统 - 重启脚本
# 停止并重新启动所有服务

echo "🔄 正在重启 TikTok 无人直播系统..."

# 停止现有服务
./stop.sh

# 等待服务完全停止
sleep 3

# 启动新服务
./run.sh

echo "✅ TikTok 无人直播系统重启完成"