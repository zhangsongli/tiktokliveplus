/**
 * TikTok无人直播系统 - 赛博朋克风格主控程序
 * Cyber Streaming System - Main Controller
 * 功能：全息登录管理、推流控制、文件管理、弹幕监听、队列系统
 */

class TikTokLiveSystem {
    constructor() {
        // 系统状态 - 赛博朋克风格
        this.isLoggedIn = false;
        this.isStreaming = false;
        this.isDanmuListening = false;
        this.currentStreamKey = '';
        this.tiktokCookie = '';
        
        // 文件管理
        this.videoFiles = [];
        this.audioFiles = [];
        this.productBindings = new Map(); // 商品绑定关系
        
        // 队列系统
        this.autoQueue = []; // 自动推送队列
        this.userQueue = []; // 用户点播队列
        this.currentPlaying = null;
        this.isPlayingUserRequest = false;
        
        // 弹幕监听
        this.danmuMessages = [];
        this.productKeywords = new Map(); // 商品关键词映射
        
        // 初始化
        this.init();
    }

    /**
     * 系统初始化 - 全息启动序列
     */
    init() {
        this.log('CYBER STREAMING SYSTEM INITIALIZATION...', 'info');
        this.log('ESTABLISHING SECURE NEURAL LINK...', 'info');
        this.bindEvents();
        this.loadConfig();
        this.updateUI();
        this.log('HOLOGRAPHIC INTERFACE ONLINE', 'success');
        this.log('SYSTEM READY FOR OPERATION', 'success');
    }

    /**
     * 事件绑定 - 赛博朋克交互
     */
    bindEvents() {
        // 登录相关
        document.getElementById('loginBtn').addEventListener('click', () => this.showLoginModal());
        
        // 推流码获取
        document.getElementById('getStreamKeyBtn').addEventListener('click', () => this.getStreamKey());
        
        // 文件目录选择
        document.getElementById('selectVideoDirBtn').addEventListener('click', () => this.selectDirectory('video'));
        document.getElementById('selectAudioDirBtn').addEventListener('click', () => this.selectDirectory('audio'));
        
        // 商品管理
        document.getElementById('manageProductsBtn').addEventListener('click', () => this.showProductModal());
        document.getElementById('addProductBtn').addEventListener('click', () => this.addProduct());
        
        // 推流控制
        document.getElementById('startStreamBtn').addEventListener('click', () => this.startStreaming());
        document.getElementById('stopStreamBtn').addEventListener('click', () => this.stopStreaming());
        
        // 弹幕监听
        document.getElementById('toggleDanmuBtn').addEventListener('click', () => this.toggleDanmuListening());
        
        // 日志管理
        document.getElementById('clearLogBtn').addEventListener('click', () => this.clearLogs());
        document.getElementById('exportLogBtn').addEventListener('click', () => this.exportLogs());
        
        // 快捷操作按钮 - 赛博朋克风格
        document.querySelectorAll('.btn').forEach(btn => {
            if (btn.textContent.includes('LOGIN')) {
                btn.addEventListener('click', () => this.showLoginModal());
            } else if (btn.textContent.includes('GET KEY')) {
                btn.addEventListener('click', () => this.getStreamKey());
            } else if (btn.textContent.includes('START STREAM')) {
                btn.addEventListener('click', () => this.startStreaming());
            } else if (btn.textContent.includes('STOP STREAM')) {
                btn.addEventListener('click', () => this.stopStreaming());
            } else if (btn.textContent.includes('CHAT')) {
                btn.addEventListener('click', () => this.toggleDanmuListening());
            } else if (btn.textContent.includes('FILES')) {
                btn.addEventListener('click', () => this.showProductModal());
            }
        });
    }

    /**
     * 显示登录模态框 - 全息登录界面
     */
    showLoginModal() {
        const modal = document.getElementById('loginModal');
        modal.showModal();
        this.generateQRCode();
        this.log('HOLOGRAPHIC LOGIN INTERFACE ACTIVATED', 'info');
    }

    /**
     * 生成登录二维码 - 量子加密
     */
    generateQRCode() {
        const qrContainer = document.getElementById('qrCode');
        // 模拟量子加密二维码生成
        qrContainer.innerHTML = `
            <div class="w-48 h-48 bg-gradient-to-br from-cyan-900 to-purple-900 border-2 border-cyan-400 rounded-lg flex items-center justify-center neon-border">
                <div class="text-center">
                    <i class="fas fa-qrcode text-6xl text-cyan-400 mb-2 hologram-text"></i>
                    <p class="text-cyan-300 text-sm font-mono">QUANTUM ENCRYPTED</p>
                </div>
            </div>
        `;
        this.log('QUANTUM QR CODE GENERATED', 'success');
    }

    /**
     * 获取推流码 - 加密传输
     */
    async getStreamKey() {
        const deviceId = document.getElementById('deviceId').value.trim();
        
        if (!deviceId) {
            this.log('DEVICE ID REQUIRED FOR STREAM KEY GENERATION', 'error');
            return;
        }

        this.log('GENERATING ENCRYPTED STREAM KEY...', 'info');
        
        try {
            // 模拟API调用
            await this.simulateAPICall();
            
            // 生成模拟推流码
            const streamKey = `live_${deviceId}_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
            this.currentStreamKey = streamKey;
            
            document.getElementById('streamKey').value = streamKey;
            this.log('STREAM KEY GENERATED SUCCESSFULLY', 'success');
            this.log('ENCRYPTION: AES-256-GCM', 'info');
            
        } catch (error) {
            this.log('STREAM KEY GENERATION FAILED', 'error');
            this.log(`ERROR: ${error.message}`, 'error');
        }
    }

    /**
     * 选择目录 - 全息文件浏览器
     */
    async selectDirectory(type) {
        this.log(`INITIALIZING ${type.toUpperCase()} DIRECTORY SCANNER...`, 'info');
        
        try {
            // 模拟目录选择
            const mockDirectory = `/cyber/media/${type}s/`;
            
            if (type === 'video') {
                document.getElementById('videoDir').value = mockDirectory;
                this.videoFiles = this.scanMediaFiles(mockDirectory, 'video');
                this.log(`VIDEO DIRECTORY MAPPED: ${this.videoFiles.length} FILES DETECTED`, 'success');
            } else if (type === 'audio') {
                document.getElementById('audioDir').value = mockDirectory;
                this.audioFiles = this.scanMediaFiles(mockDirectory, 'audio');
                this.log(`AUDIO DIRECTORY MAPPED: ${this.audioFiles.length} FILES DETECTED`, 'success');
            }
            
        } catch (error) {
            this.log(`DIRECTORY SCAN FAILED: ${error.message}`, 'error');
        }
    }

    /**
     * 扫描媒体文件 - 全息扫描
     */
    scanMediaFiles(directory, type) {
        // 模拟文件扫描
        const extensions = type === 'video' ? ['.mp4', '.avi', '.mov'] : ['.mp3', '.wav', '.aac'];
        const mockFiles = [];
        
        for (let i = 1; i <= 5; i++) {
            mockFiles.push({
                name: `${type}_file_${i}${extensions[i % extensions.length]}`,
                path: `${directory}${type}_file_${i}${extensions[i % extensions.length]}`,
                size: Math.floor(Math.random() * 100000000),
                duration: Math.floor(Math.random() * 300) + 60
            });
        }
        
        return mockFiles;
    }

    /**
     * 显示商品管理模态框
     */
    showProductModal() {
        const modal = document.getElementById('productModal');
        modal.showModal();
        this.renderProductTable();
        this.log('PRODUCT MANAGEMENT INTERFACE ACTIVATED', 'info');
    }

    /**
     * 渲染商品表格 - 全息数据表
     */
    renderProductTable() {
        const tbody = document.getElementById('productTableBody');
        
        if (this.productBindings.size === 0) {
            tbody.innerHTML = '<tr><td colspan="5" class="text-center text-cyan-300">NO PRODUCT DATA AVAILABLE</td></tr>';
            return;
        }

        let html = '';
        this.productBindings.forEach((binding, productId) => {
            html += `
                <tr class="hover:bg-cyan-900/30">
                    <td class="font-mono text-cyan-300">${productId}</td>
                    <td class="text-cyan-200">${binding.name}</td>
                    <td class="text-green-300">${binding.video || 'NONE'}</td>
                    <td class="text-purple-300">${binding.audio || 'NONE'}</td>
                    <td>
                        <button class="btn btn-sm btn-error gap-1" onclick="tiktokSystem.removeProduct('${productId}')">
                            <i class="fas fa-trash"></i>
                            DELETE
                        </button>
                    </td>
                </tr>
            `;
        });
        
        tbody.innerHTML = html;
    }

    /**
     * 添加商品 - 全息商品绑定
     */
    addProduct() {
        const productId = `PROD_${Date.now()}`;
        const productName = prompt('ENTER PRODUCT NAME:');
        
        if (!productName) return;
        
        this.productBindings.set(productId, {
            name: productName,
            video: null,
            audio: null,
            keywords: []
        });
        
        this.updateProductCount();
        this.renderProductTable();
        this.log(`PRODUCT ADDED: ${productName}`, 'success');
    }

    /**
     * 删除商品
     */
    removeProduct(productId) {
        if (confirm('DELETE THIS PRODUCT BINDING?')) {
            this.productBindings.delete(productId);
            this.updateProductCount();
            this.renderProductTable();
            this.log(`PRODUCT DELETED: ${productId}`, 'warning');
        }
    }

    /**
     * 开始推流 - 全息推流启动
     */
    async startStreaming() {
        if (!this.isLoggedIn) {
            this.log('LOGIN REQUIRED BEFORE STREAMING', 'error');
            return;
        }
        
        if (!this.currentStreamKey) {
            this.log('STREAM KEY REQUIRED', 'error');
            return;
        }

        if (this.videoFiles.length === 0) {
            this.log('NO VIDEO FILES AVAILABLE FOR STREAMING', 'error');
            return;
        }

        this.log('INITIALIZING STREAMING PROTOCOL...', 'info');
        this.log('CONNECTING TO TIKTOK LIVE SERVERS...', 'info');
        
        try {
            // 模拟推流启动
            await this.simulateAPICall(2000);
            
            this.isStreaming = true;
            this.updateStreamingUI();
            
            // 开始播放队列
            this.startQueuePlayback();
            
            this.log('STREAMING CONNECTION ESTABLISHED', 'success');
            this.log('HOLOGRAPHIC BROADCAST ACTIVE', 'success');
            
        } catch (error) {
            this.log('STREAMING INITIALIZATION FAILED', 'error');
            this.log(`ERROR: ${error.message}`, 'error');
        }
    }

    /**
     * 停止推流 - 安全断开
     */
    async stopStreaming() {
        this.log('TERMINATING STREAMING CONNECTION...', 'warning');
        
        try {
            // 模拟推流停止
            await this.simulateAPICall(1000);
            
            this.isStreaming = false;
            this.updateStreamingUI();
            
            // 停止播放
            this.stopCurrentPlayback();
            
            this.log('STREAMING CONNECTION TERMINATED', 'warning');
            this.log('BROADCAST OFFLINE', 'info');
            
        } catch (error) {
            this.log('STREAMING TERMINATION FAILED', 'error');
        }
    }

    /**
     * 切换弹幕监听 - 神经网络激活
     */
    toggleDanmuListening() {
        const btn = document.getElementById('toggleDanmuBtn');
        
        if (!this.isStreaming) {
            this.log('STREAMING REQUIRED FOR CHAT MONITORING', 'error');
            return;
        }
        
        this.isDanmuListening = !this.isDanmuListening;
        
        if (this.isDanmuListening) {
            btn.innerHTML = '<i class="fas fa-ear-deaf"></i> STOP MONITOR';
            btn.classList.remove('btn-outline');
            btn.classList.add('btn-success');
            this.startDanmuListening();
            this.log('NEURAL CHAT MONITORING ACTIVATED', 'success');
        } else {
            btn.innerHTML = '<i class="fas fa-ear-listen"></i> START MONITOR';
            btn.classList.remove('btn-success');
            btn.classList.add('btn-outline');
            this.stopDanmuListening();
            this.log('CHAT MONITORING DEACTIVATED', 'warning');
        }
    }

    /**
     * 开始弹幕监听 - 实时数据流
     */
    startDanmuListening() {
        const container = document.getElementById('danmuContainer');
        container.innerHTML = '<p class="text-cyan-300 text-center mt-24 opacity-60">MONITORING CHAT FOR KEYWORDS...</p>';
        
        // 模拟弹幕接收
        this.danmuInterval = setInterval(() => {
            this.simulateDanmuMessage();
        }, 3000);
    }

    /**
     * 停止弹幕监听
     */
    stopDanmuListening() {
        if (this.danmuInterval) {
            clearInterval(this.danmuInterval);
            this.danmuInterval = null;
        }
    }

    /**
     * 模拟弹幕消息 - 全息聊天
     */
    simulateDanmuMessage() {
        const users = ['CyberUser', 'NeonFan', 'HoloViewer', 'StreamStar', 'TechGuru'];
        const messages = [
            'COOL STREAM!', 'NICE PRODUCT!', 'HOW MUCH?', 'WHERE TO BUY?', 'RECOMMEND THIS!',
            'GREAT QUALITY!', 'FAST SHIPPING?', 'ANY DISCOUNT?', 'LOVE THIS!', 'NEED ONE!'
        ];
        
        const user = users[Math.floor(Math.random() * users.length)];
        const message = messages[Math.floor(Math.random() * messages.length)];
        const timestamp = new Date().toLocaleTimeString();
        
        this.addDanmuMessage(user, message, timestamp);
        
        // 检查关键词触发
        this.checkKeywords(message);
    }

    /**
     * 添加弹幕消息 - 全息聊天显示
     */
    addDanmuMessage(user, content, time) {
        const container = document.getElementById('danmuContainer');
        
        // 移除初始提示
        if (container.querySelector('.opacity-60')) {
            container.innerHTML = '';
        }
        
        const messageHtml = `
            <div class="danmu-item">
                <span class="danmu-user">${user}</span>
                <span class="danmu-content">${content}</span>
                <span class="danmu-time">${time}</span>
            </div>
        `;
        
        container.insertAdjacentHTML('beforeend', messageHtml);
        container.scrollTop = container.scrollHeight;
        
        this.danmuMessages.push({ user, content, time });
    }

    /**
     * 检查关键词 - 智能响应
     */
    checkKeywords(message) {
        const lowerMessage = message.toLowerCase();
        
        this.productBindings.forEach((binding, productId) => {
            if (binding.keywords && binding.keywords.length > 0) {
                binding.keywords.forEach(keyword => {
                    if (lowerMessage.includes(keyword.toLowerCase())) {
                        this.triggerProductResponse(productId, keyword);
                    }
                });
            }
        });
    }

    /**
     * 触发商品响应 - 自动推送
     */
    triggerProductResponse(productId, keyword) {
        const binding = this.productBindings.get(productId);
        if (!binding) return;
        
        this.log(`KEYWORD TRIGGERED: ${keyword} -> PRODUCT: ${binding.name}`, 'info');
        
        // 添加到自动队列
        if (binding.video) {
            this.autoQueue.push({
                type: 'product',
                productId: productId,
                name: binding.name,
                file: binding.video,
                triggeredBy: keyword
            });
            
            this.updateQueueDisplay();
            this.log(`AUTO QUEUE: ${binding.name} ADDED`, 'success');
        }
    }

    /**
     * 开始队列播放 - 智能调度
     */
    startQueuePlayback() {
        if (this.playbackInterval) return;
        
        this.playbackInterval = setInterval(() => {
            this.processNextInQueue();
        }, 5000); // 每5秒检查一次队列
    }

    /**
     * 处理队列中的下一个项目
     */
    processNextInQueue() {
        // 优先处理用户点播
        if (this.userQueue.length > 0 && !this.isPlayingUserRequest) {
            const nextUserItem = this.userQueue.shift();
            this.playItem(nextUserItem, true);
            return;
        }
        
        // 然后处理自动推送
        if (this.autoQueue.length > 0) {
            const nextAutoItem = this.autoQueue.shift();
            this.playItem(nextAutoItem, false);
        }
    }

    /**
     * 播放项目 - 全息播放
     */
    playItem(item, isUserRequest) {
        this.currentPlaying = item;
        this.isPlayingUserRequest = isUserRequest;
        
        const status = isUserRequest ? 'USER REQUEST' : 'AUTO PUSH';
        this.log(`PLAYING: ${item.name} [${status}]`, 'info');
        
        // 更新UI
        document.getElementById('currentFile').textContent = item.name;
        
        // 模拟播放完成
        setTimeout(() => {
            this.currentPlaying = null;
            this.isPlayingUserRequest = false;
            document.getElementById('currentFile').textContent = 'NONE';
            this.log(`PLAYBACK COMPLETED: ${item.name}`, 'success');
        }, item.duration * 1000 || 30000);
        
        this.updateQueueDisplay();
    }

    /**
     * 停止当前播放
     */
    stopCurrentPlayback() {
        if (this.playbackInterval) {
            clearInterval(this.playbackInterval);
            this.playbackInterval = null;
        }
        
        this.currentPlaying = null;
        this.isPlayingUserRequest = false;
        document.getElementById('currentFile').textContent = 'NONE';
        
        this.log('PLAYBACK TERMINATED', 'warning');
    }

    /**
     * 更新队列显示 - 全息队列
     */
    updateQueueDisplay() {
        // 更新自动队列
        const autoQueueEl = document.getElementById('autoQueue');
        const autoCountEl = document.getElementById('autoQueueCount');
        
        if (this.autoQueue.length === 0) {
            autoQueueEl.innerHTML = '<div class="opacity-60">NO AUTO CONTENT</div>';
            autoCountEl.textContent = '0';
        } else {
            autoQueueEl.innerHTML = this.autoQueue.map(item => 
                `<div class="queue-item-name">${item.name}</div>`
            ).join('');
            autoCountEl.textContent = this.autoQueue.length.toString();
        }
        
        // 更新用户队列
        const userQueueEl = document.getElementById('userQueue');
        const userCountEl = document.getElementById('userQueueCount');
        
        if (this.userQueue.length === 0) {
            userQueueEl.innerHTML = '<div class="opacity-60">NO USER REQUESTS</div>';
            userCountEl.textContent = '0';
        } else {
            userQueueEl.innerHTML = this.userQueue.map(item => 
                `<div class="queue-item-name">${item.name}</div>`
            ).join('');
            userCountEl.textContent = this.userQueue.length.toString();
        }
    }

    /**
     * 更新商品计数 - 全息数据
     */
    updateProductCount() {
        const count = this.productBindings.size;
        document.getElementById('productCount').textContent = count;
        
        // 添加全息动画效果
        const countEl = document.getElementById('productCount');
        countEl.style.transform = 'scale(1.2)';
        countEl.style.color = 'var(--neon-cyan)';
        setTimeout(() => {
            countEl.style.transform = 'scale(1)';
            countEl.style.color = '';
        }, 300);
    }

    /**
     * 更新UI状态 - 全息界面更新
     */
    updateUI() {
        // 更新登录状态
        const loginStatus = document.getElementById('loginStatus');
        const loginBtn = document.getElementById('loginBtn');
        
        if (this.isLoggedIn) {
            loginStatus.textContent = 'ONLINE';
            loginStatus.className = 'text-sm font-bold text-green-400 tracking-wider';
            loginBtn.innerHTML = '<i class="fas fa-check"></i> LOGGED IN';
            loginBtn.classList.remove('btn-info');
            loginBtn.classList.add('btn-success');
        } else {
            loginStatus.textContent = 'OFFLINE';
            loginStatus.className = 'text-sm font-bold text-red-400 tracking-wider';
            loginBtn.innerHTML = '<i class="fas fa-qrcode"></i> SCAN QR';
            loginBtn.classList.remove('btn-success');
            loginBtn.classList.add('btn-info');
        }
        
        // 更新系统状态
        this.updateSystemStatus();
        
        // 更新推流状态
        this.updateStreamingUI();
        
        // 更新商品计数
        this.updateProductCount();
        
        // 更新队列显示
        this.updateQueueDisplay();
    }

    /**
     * 更新系统状态 - 全息状态指示器
     */
    updateSystemStatus() {
        const statusText = document.getElementById('statusText');
        const statusIndicator = document.getElementById('statusIndicator');
        
        if (this.isStreaming) {
            statusText.textContent = 'STREAMING';
            statusText.className = 'text-lg font-bold text-green-400 tracking-wider';
            statusIndicator.className = 'w-4 h-4 bg-green-500 rounded-full status-indicator neon-border';
        } else if (this.isLoggedIn) {
            statusText.textContent = 'ONLINE';
            statusText.className = 'text-lg font-bold text-cyan-400 tracking-wider';
            statusIndicator.className = 'w-4 h-4 bg-cyan-500 rounded-full status-indicator neon-border';
        } else {
            statusText.textContent = 'OFFLINE';
            statusText.className = 'text-lg font-bold text-red-400 tracking-wider';
            statusIndicator.className = 'w-4 h-4 bg-red-500 rounded-full status-indicator neon-border';
        }
    }

    /**
     * 更新推流UI - 全息推流控制
     */
    updateStreamingUI() {
        const startBtn = document.getElementById('startStreamBtn');
        const stopBtn = document.getElementById('stopStreamBtn');
        const streamStatus = document.getElementById('streamStatus');
        
        if (this.isStreaming) {
            startBtn.disabled = true;
            stopBtn.disabled = false;
            streamStatus.textContent = 'LIVE';
            streamStatus.className = 'text-sm font-bold text-green-400 tracking-wider';
            
            // 添加全息动画
            startBtn.classList.add('opacity-50');
            stopBtn.classList.remove('opacity-50');
        } else {
            startBtn.disabled = false;
            stopBtn.disabled = true;
            streamStatus.textContent = 'OFFLINE';
            streamStatus.className = 'text-sm font-bold text-red-400 tracking-wider';
            
            startBtn.classList.remove('opacity-50');
            stopBtn.classList.add('opacity-50');
        }
    }

    /**
     * 加载配置 - 全息配置加载
     */
    loadConfig() {
        try {
            const savedConfig = localStorage.getItem('tiktokCyberConfig');
            if (savedConfig) {
                const config = JSON.parse(savedConfig);
                // 恢复配置逻辑
                this.log('CYBER CONFIGURATION LOADED', 'success');
            }
        } catch (error) {
            this.log('CONFIGURATION LOAD FAILED', 'error');
        }
    }

    /**
     * 保存配置 - 全息配置存储
     */
    saveConfig() {
        try {
            const config = {
                // 配置数据
            };
            localStorage.setItem('tiktokCyberConfig', JSON.stringify(config));
            this.log('CONFIGURATION SAVED', 'success');
        } catch (error) {
            this.log('CONFIGURATION SAVE FAILED', 'error');
        }
    }

    /**
     * 清空日志 - 全息日志清除
     */
    clearLogs() {
        const container = document.getElementById('logContainer');
        container.innerHTML = '<div class="text-green-400">[SYSTEM] TERMINAL CLEARED</div>';
        this.log('TERMINAL CLEARED', 'warning');
    }

    /**
     * 导出日志 - 全息数据导出
     */
    exportLogs() {
        const logs = Array.from(document.querySelectorAll('#logContainer > div'))
            .map(div => div.textContent)
            .join('\n');
        
        const blob = new Blob([logs], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `cyber-streaming-logs-${new Date().toISOString().slice(0, 19).replace(/:/g, '-')}.txt`;
        a.click();
        URL.revokeObjectURL(url);
        
        this.log('LOGS EXPORTED TO CYBER_FILE', 'success');
    }

    /**
     * 模拟API调用 - 量子通信模拟
     */
    simulateAPICall(delay = 1000) {
        return new Promise((resolve, reject) => {
            setTimeout(() => {
                if (Math.random() > 0.1) { // 90% 成功率
                    resolve({ success: true });
                } else {
                    reject(new Error('QUANTUM COMMUNICATION FAILURE'));
                }
            }, delay);
        });
    }

    /**
     * 日志记录 - 全息日志系统
     */
    log(message, type = 'info') {
        const container = document.getElementById('logContainer');
        const timestamp = new Date().toLocaleTimeString();
        
        const colors = {
            info: 'text-cyan-400',
            success: 'text-green-400',
            warning: 'text-yellow-400',
            error: 'text-red-400'
        };
        
        const prefixes = {
            info: '[INFO]',
            success: '[SUCCESS]',
            warning: '[WARNING]',
            error: '[ERROR]'
        };
        
        const logEntry = document.createElement('div');
        logEntry.className = `${colors[type]} font-mono`;
        logEntry.innerHTML = `${prefixes[type]} ${message}`;
        
        container.appendChild(logEntry);
        container.scrollTop = container.scrollHeight;
        
        // 限制日志数量
        if (container.children.length > 1000) {
            container.removeChild(container.firstChild);
        }
    }
}

// 初始化系统
const tiktokSystem = new TikTokLiveSystem();

// 全局函数供HTML调用
window.tiktokSystem = tiktokSystem;