#!/bin/bash

# GitLab 项目提交脚本
# 用于将当前项目推送到GitLab仓库

echo "🚀 TikTok直播录制系统 - GitLab提交脚本"
echo "=========================================="

# 检查git配置
echo "📋 检查Git配置..."
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# 初始化git仓库（如果还没有）
if [ ! -d ".git" ]; then
    echo "📁 初始化Git仓库..."
    git init
fi

# 添加所有文件
echo "📦 添加所有文件到Git..."
git add .

# 提交更改
echo "💾 提交更改..."
git commit -m "Initial commit: TikTok Live Streaming Recording System

功能特性：
- 完整的TikTok直播录制系统
- 前后端分离架构
- 实时流媒体处理
- 文件管理系统
- 用户认证系统
- 响应式Web界面

技术栈：
- 后端：Python Flask + SQLite
- 前端：Vue.js + Tailwind CSS
- 部署：Docker + Nginx"

# 添加远程仓库（用户需要替换为自己的GitLab仓库地址）
echo "🔗 请设置GitLab远程仓库地址："
echo "git remote add origin https://gitlab.com/YOUR_USERNAME/tiktok-live-recorder.git"
echo ""
echo "然后执行："
echo "git push -u origin master"

echo ""
echo "✅ Git提交准备完成！"
echo "请按照上面的指示设置远程仓库并推送代码。"