/**
 * TikTok无人直播系统 - API客户端
 * 提供与后端API的通信功能
 */
class ApiClient {
    constructor(baseUrl = 'http://localhost:5000/api') {
        this.baseUrl = baseUrl;
        this.token = localStorage.getItem('token');
        this.refreshToken = localStorage.getItem('refresh_token');
    }

    /**
     * 设置认证token
     */
    setToken(token) {
        this.token = token;
        localStorage.setItem('token', token);
    }

    /**
     * 清除认证信息
     */
    clearAuth() {
        this.token = null;
        this.refreshToken = null;
        localStorage.removeItem('token');
        localStorage.removeItem('refresh_token');
        localStorage.removeItem('user');
    }

    /**
     * 通用请求方法
     */
    async request(endpoint, options = {}) {
        const url = `${this.baseUrl}${endpoint}`;
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };

        // 添加认证token
        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }

        try {
            const response = await fetch(url, {
                ...options,
                headers
            });

            // 处理认证过期
            if (response.status === 401) {
                this.clearAuth();
                window.location.href = '/login.html';
                throw new Error('认证已过期，请重新登录');
            }

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || '请求失败');
            }

            return data;
        } catch (error) {
            if (error.name === 'TypeError' && error.message.includes('fetch')) {
                throw new Error('无法连接到服务器，请检查网络连接');
            }
            throw error;
        }
    }

    /**
     * GET请求
     */
    get(endpoint, params = {}) {
        const queryString = new URLSearchParams(params).toString();
        const url = queryString ? `${endpoint}?${queryString}` : endpoint;
        return this.request(url, { method: 'GET' });
    }

    /**
     * POST请求
     */
    post(endpoint, data = {}) {
        return this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }

    /**
     * PUT请求
     */
    put(endpoint, data = {}) {
        return this.request(endpoint, {
            method: 'PUT',
            body: JSON.stringify(data)
        });
    }

    /**
     * DELETE请求
     */
    delete(endpoint) {
        return this.request(endpoint, { method: 'DELETE' });
    }

    /**
     * 文件上传
     */
    async upload(endpoint, file, onProgress = null) {
        const formData = new FormData();
        formData.append('file', file);

        const url = `${this.baseUrl}${endpoint}`;
        const headers = {};

        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }

        return new Promise((resolve, reject) => {
            const xhr = new XMLHttpRequest();

            if (onProgress) {
                xhr.upload.addEventListener('progress', (e) => {
                    if (e.lengthComputable) {
                        const percentComplete = (e.loaded / e.total) * 100;
                        onProgress(percentComplete);
                    }
                });
            }

            xhr.addEventListener('load', () => {
                if (xhr.status === 200 || xhr.status === 201) {
                    try {
                        const response = JSON.parse(xhr.responseText);
                        resolve(response);
                    } catch (error) {
                        reject(new Error('解析响应失败'));
                    }
                } else {
                    try {
                        const errorResponse = JSON.parse(xhr.responseText);
                        reject(new Error(errorResponse.error || '上传失败'));
                    } catch (error) {
                        reject(new Error('上传失败'));
                    }
                }
            });

            xhr.addEventListener('error', () => {
                reject(new Error('上传失败'));
            });

            xhr.open('POST', url);
            Object.keys(headers).forEach(key => {
                xhr.setRequestHeader(key, headers[key]);
            });
            xhr.send(formData);
        });
    }

    // ===== 认证相关API =====

    /**
     * 用户注册
     */
    register(username, email, password) {
        return this.post('/auth/register', { username, email, password });
    }

    /**
     * 用户登录
     */
    login(username, password) {
        return this.post('/auth/login', { username, password });
    }

    /**
     * 获取用户信息
     */
    getUserInfo() {
        return this.get('/auth/me');
    }

    /**
     * 更新用户信息
     */
    updateUserInfo(data) {
        return this.put('/auth/me', data);
    }

    /**
     * 用户登出
     */
    logout() {
        return this.post('/auth/logout').finally(() => {
            this.clearAuth();
        });
    }

    // ===== TikTok相关API =====

    /**
     * 添加TikTok账号
     */
    addTikTokAccount(data) {
        return this.post('/tiktok/accounts', data);
    }

    /**
     * 获取TikTok账号列表
     */
    getTikTokAccounts() {
        return this.get('/tiktok/accounts');
    }

    /**
     * 获取推流码
     */
    getStreamKey(accountId) {
        return this.post(`/tiktok/accounts/${accountId}/stream-key`);
    }

    /**
     * 获取直播间信息
     */
    getLiveRoomInfo(accountId) {
        return this.get(`/tiktok/accounts/${accountId}/live-room`);
    }

    /**
     * 获取直播记录
     */
    getLiveStreams(accountId) {
        return this.get(`/tiktok/accounts/${accountId}/streams`);
    }

    // ===== 推流相关API =====

    /**
     * 开始推流
     */
    startStreaming(data) {
        return this.post('/streaming/start', data);
    }

    /**
     * 停止推流
     */
    stopStreaming() {
        return this.post('/streaming/stop');
    }

    /**
     * 获取推流状态
     */
    getStreamingStatus() {
        return this.get('/streaming/status');
    }

    /**
     * 设置推流队列
     */
    setStreamingQueue(queue) {
        return this.post('/streaming/queue', { queue });
    }

    /**
     * 获取推流队列
     */
    getStreamingQueue() {
        return this.get('/streaming/queue');
    }

    /**
     * 启用智能切换
     */
    enableSmartSwitch(config) {
        return this.post('/streaming/smart-switch', config);
    }

    /**
     * 禁用智能切换
     */
    disableSmartSwitch() {
        return this.delete('/streaming/smart-switch');
    }

    // ===== 文件相关API =====

    /**
     * 上传文件
     */
    uploadFile(file, onProgress = null) {
        return this.upload('/files/upload', file, onProgress);
    }

    /**
     * 获取文件列表
     */
    getFiles(type = null) {
        const params = type ? { type } : {};
        return this.get('/files', params);
    }

    /**
     * 删除文件
     */
    deleteFile(fileId) {
        return this.delete(`/files/${fileId}`);
    }

    /**
     * 下载文件
     */
    downloadFile(fileId) {
        window.open(`${this.baseUrl}/files/${fileId}/download`, '_blank');
    }

    // ===== 媒体相关API =====

    /**
     * 获取媒体文件列表
     */
    getMediaFiles(type = null) {
        const params = type ? { type } : {};
        return this.get('/media', params);
    }

    /**
     * 绑定商品到媒体文件
     */
    bindProductToMedia(mediaId, productId) {
        return this.post(`/media/${mediaId}/bind-product`, { product_id: productId });
    }

    /**
     * 解绑商品
     */
    unbindProductFromMedia(mediaId) {
        return this.delete(`/media/${mediaId}/bind-product`);
    }

    /**
     * 添加商品
     */
    addProduct(productData) {
        return this.post('/media/products', productData);
    }

    /**
     * 获取商品列表
     */
    getProducts() {
        return this.get('/media/products');
    }

    // ===== 系统相关API =====

    /**
     * 获取系统日志
     */
    getSystemLogs(limit = 100, level = null) {
        const params = { limit };
        if (level) params.level = level;
        return this.get('/system/logs', params);
    }

    /**
     * 获取系统状态
     */
    getSystemStatus() {
        return this.get('/system/status');
    }

    /**
     * 获取系统设置
     */
    getSystemSettings() {
        return this.get('/system/settings');
    }

    /**
     * 更新系统设置
     */
    updateSystemSettings(settings) {
        return this.put('/system/settings', settings);
    }

    /**
     * 清理系统日志
     */
    clearSystemLogs() {
        return this.delete('/system/logs');
    }

    /**
     * 系统重启
     */
    restartSystem() {
        return this.post('/system/restart');
    }
}

// 创建全局API客户端实例
const api = new ApiClient();

// 导出API客户端
window.api = api;