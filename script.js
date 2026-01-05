/**
 * TikTok无人直播系统 - 主JavaScript文件
 * 功能：登录管理、推流控制、文件管理、弹幕监听、队列系统
 */

class TikTokLiveSystem {
    constructor() {
        // 系统状态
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
     * 系统初始化
     */
    init() {
        this.log('系统初始化开始...', 'info');
        this.bindEvents();
        this.loadConfig();
        this.updateUI();
        this.log('系统初始化完成', 'success');
    }

    /**
     * 事件绑定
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
        
        // 快捷操作按钮
        document.querySelectorAll('.btn').forEach(btn => {
            if (btn.textContent.includes('账号登录')) {
                btn.addEventListener('click', () => this.showLoginModal());
            } else if (btn.textContent.includes('获取推流码')) {
                btn.addEventListener('click', () => this.getStreamKey());
            } else if (btn.textContent.includes('开始推流')) {
                btn.addEventListener('click', () => this.startStreaming());
            } else if (btn.textContent.includes('停止推流')) {
                btn.addEventListener('click', () => this.stopStreaming());
            } else if (btn.textContent.includes('弹幕监听')) {
                btn.addEventListener('click', () => this.toggleDanmuListening());
            } else if (btn.textContent.includes('文件管理')) {
                btn.addEventListener('click', () => this.showProductModal());
            }
        });
    }

    /**
     * 显示登录模态框
     */
    showLoginModal() {
        const modal = document.getElementById('loginModal');
        modal.showModal();
        this.generateQRCode();
        this.log('显示登录二维码', 'info');
    }

    /**
     * 生成登录二维码
     */
    generateQRCode() {
        const qrContainer = document.getElementById('qrCode');
        // 模拟二维码生成
        qrContainer.innerHTML = `
            <div class="w-48 h-48 bg-white border-2 border-gray-300 rounded-lg flex items-center justify-center">
                <div class="text-center">
                    <i class="fas fa-qrcode text-6xl text-gray-400 mb-2"></i>
                    <p class="text-