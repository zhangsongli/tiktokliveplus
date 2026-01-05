#!/bin/bash

# TikTok直播录制系统 - 项目打包脚本
# 用于GitLab协作的完整项目打包

echo "📦 TikTok直播录制系统 - 项目打包"
echo "=================================="

# 创建打包目录
PACKAGE_DIR="tiktok-live-recorder-package"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
ARCHIVE_NAME="tiktok-live-recorder_${TIMESTAMP}.tar.gz"

# 清理旧的打包目录
if [ -d "$PACKAGE_DIR" ]; then
    echo "🧹 清理旧的打包目录..."
    rm -rf "$PACKAGE_DIR"
fi

# 创建新打包目录
mkdir -p "$PACKAGE_DIR"

# 复制项目文件
echo "📁 复制项目文件..."
cp -r backend "$PACKAGE_DIR/"
cp -r frontend "$PACKAGE_DIR/"
cp -r logs "$PACKAGE_DIR/"
cp *.html *.css *.js *.sh *.md *.yml *.conf .inscode .gitignore "$PACKAGE_DIR/" 2>/dev/null || true

# 确保脚本有执行权限
chmod +x "$PACKAGE_DIR"/*.sh 2>/dev/null || true

# 创建项目信息文件
cat > "$PACKAGE_DIR/PROJECT_INFO.md" << EOF
# TikTok直播录制系统 - 项目信息

## 打包时间
$(date "+%Y-%m-%d %H:%M:%S")

## 项目版本
v1.0.0

## 包含文件
- 后端API (Flask)
- 前端界面 (Vue.js)
- 配置文件
- 启动脚本
- 文档

## 快速启动
\`\`\`bash
# 解压后进入目录
cd tiktok-live-recorder-package

# 一键启动
./start.sh

# 或者手动启动
./run.sh
\`\`\`

## 访问地址
- 前端界面: http://localhost:5173
- 后端API: http://localhost:5000
- 移动端测试: http://localhost:5173/mobile-test.html

## 技术支持
查看 GITLAB_COLLABORATION_GUIDE.md 获取完整的协作指南。
EOF

# 创建压缩包
echo "📦 创建压缩包..."
tar -czf "$ARCHIVE_NAME" "$PACKAGE_DIR"

# 清理临时目录
rm -rf "$PACKAGE_DIR"

echo ""
echo "✅ 打包完成！"
echo "📁 压缩包: $ARCHIVE_NAME"
echo "📊 大小: $(du -h "$ARCHIVE_NAME" | cut -f1)"
echo ""
echo "🚀 使用方法："
echo "1. 上传到GitLab仓库"
echo "2. 下载到本地"
echo "3. 解压: tar -xzf $ARCHIVE_NAME"
echo "4. 进入目录: cd tiktok-live-recorder-package"
echo "5. 启动: ./start.sh"
echo ""
echo "📖 详细指南请查看 GITLAB_COLLABORATION_GUIDE.md"