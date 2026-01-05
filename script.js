// TikTok直播助手 - API集成版本
class TikTokLiveHelper {
    constructor() {
        this.isLoggedIn = false;
        this.isStreaming = false;
        this.currentStreamKey = '';
        this.logs = [];
        this.currentUser = null;
        this.init();
    }

    async init() {
        this.bindEvents();
        
        // 首先检查用户是否已登录系统
        const isSystemLoggedIn = await this.checkSystemAuth();
        if (!isSystemLoggedIn) {
            // 未登录系统，跳转到登录页面
            window.location.href = 'login.html';
            return;
        }
        
        await this.checkLoginStatus();
        this.addLog('系统', 'TikTok直播助手初始化完成', 'success');
    }

    bindEvents() {
        // TikTok登录相关
        document.getElementById('tiktokLoginBtn').addEventListener('click', () => this.redirectToTikTokLogin());
        document.getElementById('getStreamKeyBtn').addEventListener('click', () => this.getStreamKey());
        document.getElementById('openLivePageBtn').addEventListener('click', () => this.openLivePage());

        // 推流控制
        document.getElementById('startStreamBtn').addEventListener('click', () => this.startStreaming());
        document.getElementById('stopStreamBtn').addEventListener('click', () => this.stopStreaming());

        // 文件管理
        document.getElementById('selectVideoDirBtn').addEventListener('click', () => this.selectDirectory('video'));
        document.getElementById('selectAudioDirBtn').addEventListener('click', () => this.selectDirectory('audio'));

        // 日志管理
        document.getElementById('clearLogBtn').addEventListener('click', () => this.clearLogs());
        document.getElementById('exportLogBtn').addEventListener('click', () => this.exportLogs());
    }

    // 跳转到TikTok登录页面
    redirectToTikTokLogin() {
        this.addLog('登录', '正在跳转到TikTok登录页面...', 'info');
        
        // 在新标签页打开TikTok登录页面
        const loginUrl = 'https://www.tiktok.com/login';
        window.open(loginUrl, '_blank');
        
        this.addLog('登录', '已跳转到TikTok登录页面，请完成登录', 'success');
        this.addLog('登录', '登录完成后，请复制Cookie并粘贴到弹出的输入框中', 'warning');
        
        // 提示用户输入Cookie
        setTimeout(() => {
            const cookieData = prompt('请在TikTok登录完成后，复制浏览器中的Cookie并粘贴到这里：\n\n获取Cookie方法：\n1. 在TikTok页面按F12打开开发者工具\n2. 切换到Application/Storage标签\n3. 找到Cookies部分，复制所有cookie数据\n4. 粘贴到下方输入框中');
            
            if (cookieData && cookieData.trim()) {
                this.handleCookieInput(cookieData.trim());
            } else {
                this.addLog('登录', '用户取消了Cookie输入', 'warning');
            }
        }, 3000);
    }

    // 获取推流码 - 支持后端API获取
    async getStreamKey() {
        const username = document.getElementById('tiktokUsername').value.trim();
        const deviceId = document.getElementById('deviceId').value.trim();
        
        if (!username) {
            this.addLog('推流码', '请先输入TikTok用户名', 'error');
            alert('请先完成TikTok登录或手动输入用户名');
            return;
        }
        
        if (!deviceId) {
            this.addLog('推流码', '请先输入设备ID (DID)', 'error');
            alert('请输入设备ID (DID)');
            return;
        }
        
        // 检查是否已登录
        if (!this.isLoggedIn) {
            this.addLog('推流码', '请先完成TikTok登录', 'error');
            alert('请先完成TikTok登录');
            return;
        }
        
        this.addLog('推流码', `正在获取推流码...`, 'info');
        
        try {
            // 尝试使用后端API获取推流码
            const accountId = localStorage.getItem('tiktok_account_id');
            if (accountId) {
                const response = await api.getStreamKey(accountId);
                
                if (response.stream_key) {
                    this.currentStreamKey = response.stream_key;
                    document.getElementById('streamKey').value = response.stream_key;
                    this.addLog('推流码', '推流码获取成功（后端API）', 'success');
                    this.addLog('推流码', `推流码: ${response.stream_key.substring(0, 20)}...`, 'info');
                    return;
                }
            }
        } catch (apiError) {
            this.addLog('推流码', '后端API获取失败，使用手动模式', 'warning');
        }
        
        // 回退到手动模式
        this.addLog('推流码', `正在跳转到 @${username} 的直播页面...`, 'info');
        
        // 构建直播页面URL - 符合用户要求的格式
        const livePageUrl = `https://www.tiktok.com/@${username}/live`;
        
        // 在新标签页打开直播页面
        window.open(livePageUrl, '_blank');
        
        this.addLog('推流码', `已跳转到直播页面: @${username}/live`, 'success');
        this.addLog('推流码', '请在TikTok页面开启直播，然后复制推流码', 'warning');
        
        // 提示用户输入推流码
        setTimeout(() => {
            const streamKey = prompt('请在TikTok直播页面中找到推流码并粘贴到这里：\n\n获取推流码方法：\n1. 在直播页面中找到"推流设置"或"直播设置"\n2. 复制RTMP推流码\n3. 粘贴到下方输入框中');
            
            if (streamKey && streamKey.trim()) {
                this.currentStreamKey = streamKey.trim();
                document.getElementById('streamKey').value = streamKey.trim();
                this.addLog('推流码', '推流码获取成功', 'success');
                this.addLog('推流码', `推流码: ${streamKey.substring(0, 20)}...`, 'info');
            } else {
                this.addLog('推流码', '用户取消了推流码输入', 'warning');
            }
        }, 5000);
    }

    // 打开直播页面
    openLivePage() {
        const username = document.getElementById('tiktokUsername').value.trim();
        
        if (!username) {
            this.addLog('直播页面', '请先输入TikTok用户名', 'error');
            alert('请输入TikTok用户名');
            return;
        }
        
        const livePageUrl = `https://www.tiktok.com/@${username}/live`;
        window.open(livePageUrl, '_blank');
        
        this.addLog('直播页面', `已打开直播页面: @${username}/live`, 'success');
    }

    // 模拟推流码生成
    simulateStreamKeyGeneration(username, deviceId) {
        // 模拟从TikTok API获取推流码
        const streamKey = `ttlive_${username}_${deviceId}_${Date.now()}`;
        
        this.currentStreamKey = streamKey;
        document.getElementById('streamKey').value = streamKey;
        
        this.addLog('推流码', '推流码获取成功', 'success');
        this.addLog('推流码', `推流码: ${streamKey.substring(0, 20)}...`, 'info');
    }

    // 处理Cookie输入 - 调用后端API进行认证
    async handleCookieInput(cookieData) {
        try {
            // 解析Cookie获取用户名
            let username = '';
            const cookieParts = cookieData.split(';');
            
            for (let part of cookieParts) {
                const [name, value] = part.trim().split('=');
                if (name.includes('username') || name.includes('unique_id') || name.includes('user_id')) {
                    username = decodeURIComponent(value);
                    break;
                }
            }
            
            // 如果没有找到用户名，让用户手动输入
            if (!username) {
                username = prompt('请输入您的TikTok用户名（不包含@符号）：');
                if (!username || !username.trim()) {
                    this.addLog('登录', '用户名不能为空，登录失败', 'error');
                    return;
                }
            }
            
            // 调用后端API进行TikTok认证
            this.addLog('登录', '正在验证TikTok账号...', 'info');
            
            try {
                // 将cookie字符串转换为JSON格式
                let cookieJson = {};
                const cookieParts = cookieData.split(';');
                for (let part of cookieParts) {
                    const trimmedPart = part.trim();
                    if (trimmedPart) {
                        const equalIndex = trimmedPart.indexOf('=');
                        if (equalIndex > 0) {
                            const name = trimmedPart.substring(0, equalIndex).trim();
                            const value = trimmedPart.substring(equalIndex + 1).trim();
                            if (name && value) {
                                cookieJson[name] = value;
                            }
                        }
                    }
                }
                
                // 尝试调用后端TikTok认证API
                const response = await api.addTikTokAccount({
                    username: username.trim(),
                    cookie_data: JSON.stringify(cookieJson),
                    platform: 'tiktok'
                });
                
                // 保存认证信息
                localStorage.setItem('tiktok_username', username.trim());
                localStorage.setItem('tiktok_cookie', cookieData);
                localStorage.setItem('tiktok_account_id', response.account_id);
                
                // 更新UI
                document.getElementById('tiktokUsername').value = username.trim();
                document.getElementById('loginStatus').textContent = '已登录';
                document.getElementById('loginStatus').className = 'text-sm font-medium text-green-600';
                
                this.isLoggedIn = true;
                this.currentUser = { username: username.trim(), accountId: response.account_id };
                this.updateSystemStatus('在线', 'success');
                this.addLog('登录', `TikTok账号 @${username.trim()} 登录成功`, 'success');
                
                this.showNotification('成功', 'TikTok登录成功', 'success');
                
            } catch (apiError) {
                // 如果后端API不可用，回退到本地存储模式
                this.addLog('登录', '后端API不可用，使用本地存储模式', 'warning');
                
                // 保存到本地存储
                localStorage.setItem('tiktok_username', username.trim());
                localStorage.setItem('tiktok_cookie', cookieData);
                
                // 更新UI
                document.getElementById('tiktokUsername').value = username.trim();
                document.getElementById('loginStatus').textContent = '已登录';
                document.getElementById('loginStatus').className = 'text-sm font-medium text-green-600';
                
                this.isLoggedIn = true;
                this.updateSystemStatus('在线', 'success');
                this.addLog('登录', `TikTok账号 @${username.trim()} 登录成功（本地模式）`, 'success');
                
                this.showNotification('成功', 'TikTok登录成功', 'success');
            }
            
        } catch (error) {
            this.addLog('登录', `处理Cookie失败: ${error.message}`, 'error');
            this.showNotification('登录失败', 'Cookie格式错误，请重新获取', 'error');
        }
    }

    // 检查系统认证状态
    async checkSystemAuth() {
        try {
            const response = await api.getUserInfo();
            return response && response.user;
        } catch (error) {
            return false;
        }
    }

    // 检查登录状态 - 支持后端验证
    async checkLoginStatus() {
        try {
            // 首先尝试调用后端API检查认证状态
            const response = await api.getTikTokAccounts();
            
            if (response.accounts && response.accounts.length > 0) {
                // 后端有认证的账号
                const account = response.accounts[0];
                this.isLoggedIn = true;
                this.currentUser = { username: account.username, accountId: account.id };
                
                document.getElementById('tiktokUsername').value = account.username;
                document.getElementById('loginStatus').textContent = '已登录';
                document.getElementById('loginStatus').className = 'text-sm font-medium text-green-600';
                
                this.updateSystemStatus('在线', 'success');
                this.addLog('登录', `TikTok账号 @${account.username} 已登录（后端验证）`, 'success');
                
                // 同步本地存储
                localStorage.setItem('tiktok_username', account.username);
                localStorage.setItem('tiktok_account_id', account.id);
                
                return;
            }
        } catch (apiError) {
            // 后端API不可用，回退到本地存储检查
            this.addLog('登录', '后端API不可用，使用本地存储验证', 'warning');
        }
        
        // 检查本地存储（回退方案）
        const savedUsername = localStorage.getItem('tiktok_username');
        const savedCookie = localStorage.getItem('tiktok_cookie');
        
        if (savedUsername && savedCookie) {
            this.isLoggedIn = true;
            this.currentUser = { username: savedUsername };
            
            document.getElementById('tiktokUsername').value = savedUsername;
            document.getElementById('loginStatus').textContent = '已登录';
            document.getElementById('loginStatus').className = 'text-sm font-medium text-green-600';
            
            this.updateSystemStatus('在线', 'success');
            this.addLog('登录', `TikTok账号 @${savedUsername} 已登录（本地验证）`, 'success');
        } else {
            this.isLoggedIn = false;
            this.currentUser = null;
            
            document.getElementById('loginStatus').textContent = '未登录';
            document.getElementById('loginStatus').className = 'text-sm font-medium text-red-600';
            
            this.updateSystemStatus('离线', 'error');
        }
    }

    // 开始推流
    startStreaming() {
        if (!this.currentStreamKey) {
            this.addLog('推流', '请先获取推流码', 'error');
            alert('请先获取推流码');
            return;
        }
        
        if (this.isStreaming) {
            this.addLog('推流', '推流已在进行中', 'warning');
            return;
        }
        
        this.isStreaming = true;
        document.getElementById('startStreamBtn').disabled = true;
        document.getElementById('stopStreamBtn').disabled = false;
        document.getElementById('streamStatus').textContent = '推流中';
        document.getElementById('streamStatus').className = 'font-semibold text-green-600';
        
        this.addLog('推流', '开始推流...', 'success');
        this.addLog('推流', `使用推流码: ${this.currentStreamKey.substring(0, 20)}...`, 'info');
        
        // 模拟推流过程
        this.simulateStreaming();
    }

    // 停止推流
    stopStreaming() {
        if (!this.isStreaming) {
            this.addLog('推流', '推流已停止', 'warning');
            return;
        }
        
        this.isStreaming = false;
        document.getElementById('startStreamBtn').disabled = false;
        document.getElementById('stopStreamBtn').disabled = true;
        document.getElementById('streamStatus').textContent = '离线';
        document.getElementById('streamStatus').className = 'font-semibold text-red-600';
        document.getElementById('currentFile').textContent = '无';
        
        this.addLog('推流', '推流已停止', 'success');
    }

    // 模拟推流过程
    simulateStreaming() {
        const videoFiles = ['video1.mp4', 'video2.mp4', 'video3.mp4'];
        let currentIndex = 0;
        
        const streamInterval = setInterval(() => {
            if (!this.isStreaming) {
                clearInterval(streamInterval);
                return;
            }
            
            const currentFile = videoFiles[currentIndex % videoFiles.length];
            document.getElementById('currentFile').textContent = currentFile;
            this.addLog('推流', `正在播放: ${currentFile}`, 'info');
            
            currentIndex++;
        }, 10000); // 每10秒切换一个文件
    }

    // 选择目录
    selectDirectory(type) {
        // 模拟目录选择
        const mockDirectory = `/用户/视频/${type === 'video' ? 'TikTok视频' : 'TikTok音频'}`;
        
        if (type === 'video') {
            document.getElementById('videoDir').value = mockDirectory;
        } else {
            document.getElementById('audioDir').value = mockDirectory;
        }
        
        this.addLog('文件', `已选择${type === 'video' ? '视频' : '音频'}目录: ${mockDirectory}`, 'success');
    }

    // 更新系统状态
    updateSystemStatus(status, type) {
        document.getElementById('statusText').textContent = status;
        document.getElementById('statusText').className = `text-lg font-semibold status-${type}`;
        
        const indicator = document.getElementById('statusIndicator');
        if (type === 'success') {
            indicator.className = 'w-3 h-3 bg-green-500 rounded-full';
        } else if (type === 'error') {
            indicator.className = 'w-3 h-3 bg-red-500 rounded-full';
        } else {
            indicator.className = 'w-3 h-3 bg-yellow-500 rounded-full';
        }
    }

    // 添加日志
    addLog(source, message, type = 'info') {
        const timestamp = new Date().toLocaleTimeString();
        const logEntry = `[${timestamp}] [${source}] ${message}`;
        
        this.logs.push({ timestamp, source, message, type });
        
        const logContainer = document.getElementById('logContainer');
        const logDiv = document.createElement('div');
        
        let colorClass = 'text-gray-600';
        if (type === 'success') colorClass = 'text-green-600';
        else if (type === 'error') colorClass = 'text-red-600';
        else if (type === 'warning') colorClass = 'text-yellow-600';
        else if (type === 'info') colorClass = 'text-blue-600';
        
        logDiv.className = `${colorClass} mb-1`;
        logDiv.textContent = logEntry;
        
        logContainer.appendChild(logDiv);
        logContainer.scrollTop = logContainer.scrollHeight;
        
        // 限制日志数量
        if (logContainer.children.length > 100) {
            logContainer.removeChild(logContainer.firstChild);
        }
    }

    // 清空日志
    clearLogs() {
        document.getElementById('logContainer').innerHTML = '';
        this.logs = [];
        this.addLog('系统', '日志已清空', 'info');
    }

    // 导出日志
    exportLogs() {
        const logContent = this.logs.map(log => 
            `[${log.timestamp}] [${log.source}] ${log.message}`
        ).join('\n');
        
        const blob = new Blob([logContent], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `tiktok_live_logs_${new Date().toISOString().slice(0, 10)}.txt`;
        a.click();
        URL.revokeObjectURL(url);
        
        this.addLog('系统', '日志已导出', 'success');
    }

    // 显示通知
    showNotification(title, message, type = 'info') {
        // 创建通知元素
        const notification = document.createElement('div');
        notification.className = `fixed top-4 right-4 z-50 p-4 rounded-lg shadow-lg max-w-sm transform transition-all duration-300 translate-x-full`;
        
        let bgColor = 'bg-blue-500';
        let icon = 'fa-info-circle';
        
        switch (type) {
            case 'success':
                bgColor = 'bg-green-500';
                icon = 'fa-check-circle';
                break;
            case 'error':
                bgColor = 'bg-red-500';
                icon = 'fa-exclamation-circle';
                break;
            case 'warning':
                bgColor = 'bg-yellow-500';
                icon = 'fa-exclamation-triangle';
                break;
        }
        
        notification.className += ` ${bgColor} text-white`;
        notification.innerHTML = `
            <div class="flex items-center">
                <i class="fas ${icon} mr-2"></i>
                <div>
                    <div class="font-semibold">${title}</div>
                    <div class="text-sm opacity-90">${message}</div>
                </div>
                <button class="ml-4 text-white hover:text-gray-200" onclick="this.parentElement.parentElement.remove()">
                    <i class="fas fa-times"></i>
                </button>
            </div>
        `;
        
        document.body.appendChild(notification);
        
        // 显示动画
        setTimeout(() => {
            notification.classList.remove('translate-x-full');
        }, 100);
        
        // 自动隐藏
        setTimeout(() => {
            notification.classList.add('translate-x-full');
            setTimeout(() => {
                if (notification.parentElement) {
                    notification.remove();
                }
            }, 300);
        }, 5000);
    }
}

// 初始化应用
document.addEventListener('DOMContentLoaded', () => {
    new TikTokLiveHelper();
});