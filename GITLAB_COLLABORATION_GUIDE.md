# 🚀 TikTok直播录制系统 - GitLab协作指南

## 📋 项目概述
这是一个完整的TikTok直播录制系统，采用前后端分离架构，支持实时流媒体处理、文件管理和用户认证。

## 🏗️ 项目结构
```
tiktok-live-recorder/
├── backend/                    # Flask后端API
│   ├── app.py                 # 主应用文件
│   ├── config.py              # 配置文件
│   ├── requirements.txt       # Python依赖
│   ├── models/                # 数据模型
│   ├── routes/                # API路由
│   ├── services/              # 业务逻辑
│   └── utils/                 # 工具函数
├── frontend/                  # Vue.js前端
│   ├── src/                   # 源代码
│   ├── package.json           # Node.js依赖
│   └── vite.config.js         # 构建配置
├── logs/                      # 日志文件
├── .inscode                   # 运行配置
├── docker-compose.yml         # Docker配置
├── nginx.conf                 # Nginx配置
└── README.md                  # 项目文档
```

## 🔧 GitLab仓库设置

### 1. 在GitLab创建新仓库
1. 登录GitLab账户
2. 点击"New Project"
3. 选择"Create blank project"
4. 填写项目信息：
   - Project name: `tiktok-live-recorder`
   - Project slug: `tiktok-live-recorder`
   - Visibility: Private（建议）
5. 点击"Create project"

### 2. 推送代码到GitLab
```bash
# 运行自动设置脚本
chmod +x gitlab-setup.sh
./gitlab-setup.sh

# 手动设置远程仓库（替换YOUR_USERNAME）
git remote add origin https://gitlab.com/YOUR_USERNAME/tiktok-live-recorder.git
git push -u origin master
```

## 💻 本地下载和运行

### 1. 克隆项目
```bash
# 克隆仓库
git clone https://gitlab.com/YOUR_USERNAME/tiktok-live-recorder.git
cd tiktok-live-recorder
```

### 2. 环境要求
- Python 3.8+
- Node.js 16+
- Docker（可选）
- Git

### 3. 快速启动
```bash
# 方法1：使用一键启动脚本
chmod +x start.sh
./start.sh

# 方法2：手动启动
# 启动后端
cd backend
pip install -r requirements.txt
python app.py &

# 启动前端
cd ../frontend
npm install
npm run dev &
```

### 4. Docker方式（推荐）
```bash
# 使用Docker Compose
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

## 🔍 协同调试指南

### 1. 开发环境配置
```bash
# 安装开发依赖
cd backend
pip install -r requirements.txt

cd ../frontend
npm install
```

### 2. 调试模式启动
```bash
# 后端调试模式
cd backend
python app.py

# 前端开发服务器
cd frontend
npm run dev
```

### 3. 常用调试命令
```bash
# 查看后端日志
tail -f logs/backend.log

# 重启服务
./restart.sh

# 停止服务
./stop.sh
```

### 4. 数据库管理
```bash
# 初始化数据库
cd backend
python init_db.py

# 数据库文件位置
backend/instance/tiktok_live.db
```

## 🔧 配置文件说明

### 后端配置 (`backend/config.py`)
```python
# 主要配置项
SECRET_KEY = 'your-secret-key'  # 修改为你的密钥
DATABASE_URL = 'sqlite:///tiktok_live.db'
UPLOAD_FOLDER = 'uploads'
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB
```

### 前端配置 (`frontend/vite.config.js`)
```javascript
// API基础URL
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:5000',
      changeOrigin: true
    }
  }
}
```

### Docker配置 (`docker-compose.yml`)
```yaml
# 服务端口映射
ports:
  - "80:80"     # Nginx
  - "5000:5000" # Flask后端
  - "5173:5173" # Vue前端
```

## 🐛 常见问题排查

### 1. 端口冲突
```bash
# 检查端口占用
netstat -tulnp | grep :5000
netstat -tulnp | grep :5173

# 杀死占用进程
kill -9 <PID>
```

### 2. 依赖安装失败
```bash
# Python依赖
pip install --upgrade pip
pip install -r requirements.txt --no-cache-dir

# Node.js依赖
npm cache clean --force
npm install --legacy-peer-deps
```

### 3. 权限问题
```bash
# 给脚本添加执行权限
chmod +x *.sh

# 修改文件权限
chmod -R 755 logs/
chmod -R 755 uploads/
```

## 📊 项目状态监控

### 1. 服务状态检查
```bash
# 检查后端服务
curl http://localhost:5000/api/health

# 检查前端服务
curl http://localhost:5173
```

### 2. 日志监控
```bash
# 实时查看日志
tail -f logs/backend.log
tail -f logs/frontend.log

# Docker日志
docker-compose logs -f backend
docker-compose logs -f frontend
```

## 🔄 协同开发流程

### 1. 分支管理
```bash
# 创建功能分支
git checkout -b feature/new-feature

# 提交更改
git add .
git commit -m "Add: 新功能描述"

# 推送到远程
git push origin feature/new-feature
```

### 2. 代码审查
1. 在GitLab创建Merge Request
2. 添加描述和截图
3. 请求代码审查
4. 合并到主分支

### 3. 同步更新
```bash
# 获取最新代码
git pull origin master

# 解决冲突（如果有）
git merge master

# 推送更新
git push origin your-branch
```

## 📞 技术支持

### 联系方式
- GitLab Issues: 在项目中创建Issue
- 邮箱: your.email@example.com
- 微信: your-wechat-id

### 更新日志
查看 `CHANGELOG.md` 了解最新更新和功能改进。

---

## 🎯 下一步计划
1. 完善用户界面
2. 添加更多直播平台支持
3. 优化录制性能
4. 增加云存储集成
5. 实现移动端适配

**Happy Coding! 🎉**