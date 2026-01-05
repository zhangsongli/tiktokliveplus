<template>
  <div class="space-y-6">
    <!-- 页面标题 -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-3xl font-bold text-foreground">控制台</h1>
        <p class="text-foreground-secondary mt-1">实时监控和管理你的TikTok直播</p>
      </div>
      <div class="flex items-center space-x-4">
        <!-- 快速操作按钮 -->
        <button 
          @click="handleQuickStart"
          class="btn btn-success gap-2"
          :disabled="!canStartStream"
        >
          <i class="fas fa-play"></i>
          快速开始推流
        </button>
        <button 
          @click="refreshData"
          class="btn btn-outline gap-2"
          :disabled="isLoading"
        >
          <i class="fas fa-sync-alt" :class="{ 'animate-spin': isLoading }"></i>
          刷新数据
        </button>
      </div>
    </div>

    <!-- 状态卡片 -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      <!-- 系统状态 -->
      <div class="card bg-gradient-to-br from-primary/10 to-primary/5 border-primary/20">
        <div class="card-body">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-foreground-secondary">系统状态</p>
              <p class="text-2xl font-bold text-primary">{{ systemStatusText }}</p>
            </div>
            <div class="w-12 h-12 bg-primary/20 rounded-lg flex items-center justify-center">
              <i class="fas fa-server text-primary text-xl"></i>
            </div>
          </div>
          <div class="mt-4 flex items-center text-sm">
            <div class="w-2 h-2 rounded-full mr-2" :class="statusColor"></div>
            <span>{{ statusDetail }}</span>
          </div>
        </div>
      </div>

      <!-- 推流状态 -->
      <div class="card bg-gradient-to-br from-success/10 to-success/5 border-success/20">
        <div class="card-body">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-foreground-secondary">推流状态</p>
              <p class="text-2xl font-bold text-success">{{ streamStatusText }}</p>
            </div>
            <div class="w-12 h-12 bg-success/20 rounded-lg flex items-center justify-center">
              <i class="fas fa-broadcast-tower text-success text-xl"></i>
            </div>
          </div>
          <div class="mt-4 text-sm text-foreground-secondary">
            当前文件: {{ currentFile || '无' }}
          </div>
        </div>
      </div>

      <!-- 账号数量 -->
      <div class="card bg-gradient-to-br from-warning/10 to-warning/5 border-warning/20">
        <div class="card-body">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-foreground-secondary">绑定账号</p>
              <p class="text-2xl font-bold text-warning">{{ accountCount }}</p>
            </div>
            <div class="w-12 h-12 bg-warning/20 rounded-lg flex items-center justify-center">
              <i class="fab fa-tiktok text-warning text-xl"></i>
            </div>
          </div>
          <div class="mt-4 text-sm text-foreground-secondary">
            活跃账号: {{ activeAccounts }}
          </div>
        </div>
      </div>

      <!-- 媒体文件 -->
      <div class="card bg-gradient-to-br from-purple-500/10 to-purple-500/5 border-purple-500/20">
        <div class="card-body">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-foreground-secondary">媒体文件</p>
              <p class="text-2xl font-bold text-purple-500">{{ mediaFileCount }}</p>
            </div>
            <div class="w-12 h-12 bg-purple-500/20 rounded-lg flex items-center justify-center">
              <i class="fas fa-folder-open text-purple-500 text-xl"></i>
            </div>
          </div>
          <div class="mt-4 text-sm text-foreground-secondary">
            视频: {{ videoCount }} | 音频: {{ audioCount }}
          </div>
        </div>
      </div>
    </div>

    <!-- 主要内容区域 -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <!-- TikTok登录区域 -->
      <section class="lg:col-span-2 card">
        <div class="card-body">
          <div class="flex items-center justify-between mb-6">
            <h2 class="text-xl font-semibold flex items-center">
              <i class="fab fa-tiktok mr-2 text-primary"></i>
              TikTok账号登录
            </h2>
            <div class="flex gap-2">
              <button 
                @click="handleTikTokLogin"
                class="btn btn-primary gap-2"
                :disabled="isLoggingIn"
              >
                <i class="fas fa-external-link-alt"></i>
                跳转到TikTok登录
              </button>
              <button 
                @click="refreshAccountStatus"
                class="btn btn-outline gap-2"
                :disabled="isLoading"
              >
                <i class="fas fa-sync-alt" :class="{ 'animate-spin': isLoading }"></i>
                刷新状态
              </button>
            </div>
          </div>

          <!-- 登录状态 -->
          <div class="space-y-4">
            <div class="flex items-center justify-between p-4 bg-background-hover rounded-lg">
              <div>
                <p class="font-medium">登录状态</p>
                <p class="text-sm text-foreground-secondary">{{ loginStatusText }}</p>
              </div>
              <div class="flex items-center space-x-2">
                <div class="w-3 h-3 rounded-full" :class="loginStatusColor"></div>
                <span class="text-sm">{{ loginStatusDetail }}</span>
              </div>
            </div>

            <!-- 账号信息输入 -->
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div class="form-control">
                <label class="label">
                  <span class="label-text">TikTok用户名</span>
                </label>
                <input 
                  v-model="tiktokUsername"
                  type="text" 
                  placeholder="输入你的TikTok用户名"
                  class="input input-bordered w-full"
                  :disabled="isLoggedIn"
                >
              </div>
              <div class="form-control">
                <label class="label">
                  <span class="label-text">设备ID (DID)</span>
                </label>
                <input 
                  v-model="deviceId"
                  type="text" 
                  placeholder="从手机TikTok获取DID"
                  class="input input-bordered w-full"
                  :disabled="isLoggedIn"
                >
              </div>
            </div>

            <!-- 操作按钮 -->
            <div class="flex gap-3">
              <button 
                @click="handleGetStreamKey"
                class="btn btn-success gap-2"
                :disabled="!canGetStreamKey || isGettingStreamKey"
              >
                <i class="fas fa-key"></i>
                获取推流码
              </button>
              <button 
                @click="handleOpenLivePage"
                class="btn btn-info gap-2"
                :disabled="!isLoggedIn"
              >
                <i class="fas fa-external-link-alt"></i>
                打开直播页面
              </button>
            </div>
          </div>
        </div>
      </section>

      <!-- 推流控制区域 -->
      <section class="card">
        <div class="card-body">
          <h2 class="text-xl font-semibold mb-6 flex items-center">
            <i class="fas fa-broadcast-tower mr-2 text-success"></i>
            推流控制
          </h2>

          <div class="space-y-4">
            <!-- 推流码显示 -->
            <div class="form-control">
              <label class="label">
                <span class="label-text">推流码</span>
              </label>
              <textarea 
                v-model="streamKey"
                class="textarea textarea-bordered w-full h-24" 
                placeholder="推流码将显示在这里"
                readonly
              ></textarea>
            </div>

            <!-- 推流控制按钮 -->
            <div class="grid grid-cols-2 gap-3">
              <button 
                @click="handleStartStream"
                class="btn btn-success gap-2"
                :disabled="!canStartStream || isStreaming"
              >
                <i class="fas fa-play"></i>
                开始推流
              </button>
              <button 
                @click="handleStopStream"
                class="btn btn-error gap-2"
                :disabled="!isStreaming"
              >
                <i class="fas fa-stop"></i>
                停止推流
              </button>
            </div>

            <!-- 推流状态信息 -->
            <div class="p-4 bg-background-hover rounded-lg">
              <div class="flex justify-between text-sm mb-2">
                <span>推流状态:</span>
                <span class="font-semibold" :class="streamStatusClass">{{ streamStatusText }}</span>
              </div>
              <div class="flex justify-between text-sm">
                <span>当前文件:</span>
                <span class="text-foreground-secondary truncate">{{ currentFile || '无' }}</span>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>

    <!-- 快速操作面板 -->
    <section class="card">
      <div class="card-body">
        <h2 class="text-xl font-semibold mb-6 flex items-center">
          <i class="fas fa-bolt mr-2 text-warning"></i>
          快速操作
        </h2>

        <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
          <button 
            @click="$router.push('/accounts')"
            class="btn btn-outline gap-2"
          >
            <i class="fab fa-tiktok"></i>
            账号管理
          </button>
          <button 
            @click="$router.push('/files')"
            class="btn btn-outline gap-2"
          >
            <i class="fas fa-folder-open"></i>
            文件管理
          </button>
          <button 
            @click="$router.push('/streaming')"
            class="btn btn-outline gap-2"
          >
            <i class="fas fa-broadcast-tower"></i>
            推流控制
          </button>
          <button 
            @click="$router.push('/logs')"
            class="btn btn-outline gap-2"
          >
            <i class="fas fa-terminal"></i>
            系统日志
          </button>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore, useSystemStore, useStreamingStore, useAccountStore, useFileStore } from '../stores'

const router = useRouter()
const userStore = useUserStore()
const systemStore = useSystemStore()
const streamingStore = useStreamingStore()
const accountStore = useAccountStore()
const fileStore = useFileStore()

// 响应式数据
const tiktokUsername = ref('')
const deviceId = ref('')
const streamKey = ref('')
const isLoggingIn = ref(false)
const isGettingStreamKey = ref(false)
const isLoading = ref(false)

// 计算属性
const systemStatusText = computed(() => {
  const status = systemStore.systemStatus
  const statusMap = {
    'online': '在线',
    'offline': '离线',
    'streaming': '推流中',
    'error': '错误'
  }
  return statusMap[status] || '未知'
})

const statusColor = computed(() => {
  const status = systemStore.systemStatus
  const colorMap = {
    'online': 'bg-success',
    'offline': 'bg-error',
    'streaming': 'bg-warning',
    'error': 'bg-error'
  }
  return colorMap[status] || 'bg-gray-500'
})

const statusDetail = computed(() => {
  const status = systemStore.systemStatus
  const detailMap = {
    'online': '系统运行正常',
    'offline': '系统已离线',
    'streaming': '正在推流直播',
    'error': '系统出现错误'
  }
  return detailMap[status] || '状态未知'
})

const streamStatusText = computed(() => {
  const status = streamingStore.streamStatus
  const statusMap = {
    'offline': '离线',
    'connecting': '连接中',
    'streaming': '推流中',
    'error': '错误'
  }
  return statusMap[status] || '未知'
})

const streamStatusClass = computed(() => {
  const status = streamingStore.streamStatus
  const classMap = {
    'offline': 'text-error',
    'connecting': 'text-warning',
    'streaming': 'text-success',
    'error': 'text-error'
  }
  return classMap[status] || 'text-gray-500'
})

const currentFile = computed(() => streamingStore.currentFile)
const isStreaming = computed(() => streamingStore.streamStatus === 'streaming')
const accountCount = computed(() => accountStore.accounts.length)
const activeAccounts = computed(() => accountStore.accounts.filter(acc => acc.is_active).length)
const mediaFileCount = computed(() => fileStore.videoFiles.length + fileStore.audioFiles.length)
const videoCount = computed(() => fileStore.videoFiles.length)
const audioCount = computed(() => fileStore.audioFiles.length)

const loginStatusText = computed(() => {
  const isLoggedIn = accountStore.isLoggedIn
  return isLoggedIn ? '已登录' : '未登录'
})

const loginStatusColor = computed(() => {
  const isLoggedIn = accountStore.isLoggedIn
  return isLoggedIn ? 'bg-success' : 'bg-error'
})

const loginStatusDetail = computed(() => {
  const isLoggedIn = accountStore.isLoggedIn
  return isLoggedIn ? '账号已绑定' : '请先登录TikTok'
})

const isLoggedIn = computed(() => accountStore.isLoggedIn)
const canGetStreamKey = computed(() => tiktokUsername.value && deviceId.value && !isLoggedIn.value)
const canStartStream = computed(() => streamKey.value && !isStreaming.value)

// 生命周期
onMounted(async () => {
  await loadInitialData()
  // 设置定时器定期刷新数据
  const interval = setInterval(refreshData, 30000)
  
  // 清理函数
  onUnmounted(() => {
    clearInterval(interval)
  })
})

// 方法
const loadInitialData = async () => {
  try {
    isLoading.value = true
    await Promise.all([
      systemStore.fetchSystemStatus(),
      accountStore.fetchAccounts(),
      fileStore.fetchFiles(),
      streamingStore.fetchStreamStatus()
    ])
  } catch (error) {
    console.error('加载初始数据失败:', error)
    ElMessage.error('加载数据失败')
  } finally {
    isLoading.value = false
  }
}

const refreshData = async () => {
  try {
    await loadInitialData()
  } catch (error) {
    console.error('刷新数据失败:', error)
  }
}

const handleTikTokLogin = async () => {
  try {
    isLoggingIn.value = true
    // 调用TikTok登录API
    const result = await accountStore.tiktokLogin()
    if (result.success) {
      ElMessage.success('TikTok登录成功')
      await refreshAccountStatus()
    } else {
      ElMessage.error(result.message || 'TikTok登录失败')
    }
  } catch (error) {
    console.error('TikTok登录失败:', error)
    ElMessage.error('TikTok登录失败')
  } finally {
    isLoggingIn.value = false
  }
}

const refreshAccountStatus = async () => {
  try {
    await accountStore.fetchAccounts()
  } catch (error) {
    console.error('刷新账号状态失败:', error)
  }
}

const handleGetStreamKey = async () => {
  if (!tiktokUsername.value || !deviceId.value) {
    ElMessage.warning('请填写TikTok用户名和设备ID')
    return
  }

  try {
    isGettingStreamKey.value = true
    const result = await streamingStore.getStreamKey({
      username: tiktokUsername.value,
      device_id: deviceId.value
    })
    
    if (result.success && result.data?.stream_key) {
      streamKey.value = result.data.stream_key
      ElMessage.success('推流码获取成功')
    } else {
      ElMessage.error(result.message || '获取推流码失败')
    }
  } catch (error) {
    console.error('获取推流码失败:', error)
    ElMessage.error('获取推流码失败')
  } finally {
    isGettingStreamKey.value = false
  }
}

const handleOpenLivePage = () => {
  window.open('https://www.tiktok.com/live', '_blank')
}

const handleStartStream = async () => {
  if (!streamKey.value) {
    ElMessage.warning('请先获取推流码')
    return
  }

  try {
    const result = await streamingStore.startStream(streamKey.value)
    if (result.success) {
      ElMessage.success('推流开始成功')
    } else {
      ElMessage.error(result.message || '推流开始失败')
    }
  } catch (error) {
    console.error('开始推流失败:', error)
    ElMessage.error('开始推流失败')
  }
}

const handleStopStream = async () => {
  try {
    const result = await streamingStore.stopStream()
    if (result.success) {
      ElMessage.success('推流停止成功')
    } else {
      ElMessage.error(result.message || '推流停止失败')
    }
  } catch (error) {
    console.error('停止推流失败:', error)
    ElMessage.error('停止推流失败')
  }
}

const handleQuickStart = () => {
  if (!isLoggedIn.value) {
    ElMessage.warning('请先登录TikTok账号')
    return
  }
  
  if (!streamKey.value) {
    ElMessage.warning('请先获取推流码')
    return
  }
  
  handleStartStream()
}
</script>

<style scoped>
/* 卡片样式增强 */
.card {
  @apply bg-surface border border-border rounded-xl shadow-sm hover:shadow-md transition-shadow duration-200;
}

.card-body {
  @apply p-6;
}

/* 表单控件样式 */
.form-control {
  @apply w-full;
}

.label {
  @apply flex items-center justify-between mb-2;
}

.label-text {
  @apply text-sm font-medium text-foreground;
}

.input {
  @apply w-full px-3 py-2 border border-border rounded-lg bg-background text-foreground placeholder-foreground-secondary focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-all duration-200;
}

.textarea {
  @apply w-full px-3 py-2 border border-border rounded-lg bg-background text-foreground placeholder-foreground-secondary focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-all duration-200 resize-none;
}

/* 按钮样式 */
.btn {
  @apply inline-flex items-center justify-center px-4 py-2 rounded-lg font-medium transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed;
}

.btn-primary {
  @apply bg-primary text-primary-foreground hover:bg-primary-hover focus:ring-primary;
}

.btn-success {
  @apply bg-success text-white hover:bg-green-600 focus:ring-green-500;
}

.btn-error {
  @apply bg-error text-white hover:bg-red-600 focus:ring-red-500;
}

.btn-info {
  @apply bg-info text-white hover:bg-blue-600 focus:ring-blue-500;
}

.btn-warning {
  @apply bg-warning text-white hover:bg-yellow-600 focus:ring-yellow-500;
}

.btn-outline {
  @apply border border-border text-foreground hover:bg-background-hover focus:ring-primary;
}

/* 渐变背景 */
.bg-gradient-to-br {
  background-image: linear-gradient(to bottom right, var(--tw-gradient-stops));
}

.from-primary\\/10 {
  --tw-gradient-from: hsl(var(--primary) / 0.1);
  --tw-gradient-to: hsl(var(--primary) / 0);
  --tw-gradient-stops: var(--tw-gradient-from), var(--tw-gradient-to);
}

.to-primary\\/5 {
  --tw-gradient-to: hsl(var(--primary) / 0.05);
}

.border-primary\\/20 {
  border-color: hsl(var(--primary) / 0.2);
}
</style>