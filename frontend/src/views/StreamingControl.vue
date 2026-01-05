<template>
  <div class="space-y-6">
    <!-- 页面标题 -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-3xl font-bold text-foreground">推流控制</h1>
        <p class="text-foreground-secondary mt-1">实时监控和控制直播推流状态</p>
      </div>
      <div class="flex items-center space-x-4">
        <div class="flex items-center space-x-2">
          <div class="w-3 h-3 rounded-full" :class="getStatusColor(streamStatus)"></div>
          <span class="text-sm font-medium">{{ getStatusText(streamStatus) }}</span>
        </div>
        <button 
          @click="refreshStatus"
          class="btn btn-outline gap-2"
          :disabled="isLoading"
        >
          <i class="fas fa-sync-alt" :class="{ 'animate-spin': isLoading }"></i>
          刷新
        </button>
      </div>
    </div>

    <!-- 推流状态卡片 -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
      <div class="card bg-gradient-to-br from-green-500/10 to-green-500/5 border-green-500/20">
        <div class="card-body">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-foreground-secondary">推流状态</p>
              <p class="text-2xl font-bold text-green-500">{{ getStatusText(streamStatus) }}</p>
            </div>
            <div class="w-12 h-12 bg-green-500/20 rounded-lg flex items-center justify-center">
              <i class="fas fa-broadcast-tower text-green-500 text-xl"></i>
            </div>
          </div>
        </div>
      </div>

      <div class="card bg-gradient-to-br from-blue-500/10 to-blue-500/5 border-blue-500/20">
        <div class="card-body">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-foreground-secondary">当前观众</p>
              <p class="text-2xl font-bold text-blue-500">{{ currentViewers }}</p>
            </div>
            <div class="w-12 h-12 bg-blue-500/20 rounded-lg flex items-center justify-center">
              <i class="fas fa-users text-blue-500 text-xl"></i>
            </div>
          </div>
        </div>
      </div>

      <div class="card bg-gradient-to-br from-purple-500/10 to-purple-500/5 border-purple-500/20">
        <div class="card-body">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-foreground-secondary">推流时长</p>
              <p class="text-2xl font-bold text-purple-500">{{ streamingDuration }}</p>
            </div>
            <div class="w-12 h-12 bg-purple-500/20 rounded-lg flex items-center justify-center">
              <i class="fas fa-clock text-purple-500 text-xl"></i>
            </div>
          </div>
        </div>
      </div>

      <div class="card bg-gradient-to-br from-orange-500/10 to-orange-500/5 border-orange-500/20">
        <div class="card-body">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-foreground-secondary">码率</p>
              <p class="text-2xl font-bold text-orange-500">{{ bitrate }}</p>
            </div>
            <div class="w-12 h-12 bg-orange-500/20 rounded-lg flex items-center justify-center">
              <i class="fas fa-tachometer-alt text-orange-500 text-xl"></i>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 推流控制面板 -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- 推流设置 -->
      <div class="card">
        <div class="card-body">
          <h2 class="text-xl font-semibold mb-6 flex items-center">
            <i class="fas fa-cog mr-2 text-primary"></i>
            推流设置
          </h2>

          <div class="space-y-4">
            <div class="form-control">
              <label class="label">
                <span class="label-text">推流码</span>
              </label>
              <div class="flex gap-2">
                <input 
                  v-model="streamKey"
                  type="text" 
                  placeholder="输入或获取推流码"
                  class="input input-bordered flex-1"
                >
                <button 
                  @click="getStreamKey"
                  class="btn btn-info gap-2"
                  :disabled="!selectedAccount"
                >
                  <i class="fas fa-key"></i>
                  获取
                </button>
              </div>
            </div>

            <div class="form-control">
              <label class="label">
                <span class="label-text">选择账号</span>
              </label>
              <select v-model="selectedAccount" class="select select-bordered w-full">
                <option value="">选择TikTok账号</option>
                <option 
                  v-for="account in availableAccounts" 
                  :key="account.id"
                  :value="account.id"
                >
                  {{ account.username }} ({{ account.nickname }})
                </option>
              </select>
            </div>

            <div class="form-control">
              <label class="label">
                <span class="label-text">选择媒体文件</span>
              </label>
              <select v-model="selectedMediaFile" class="select select-bordered w-full">
                <option value="">选择要推流的文件</option>
                <optgroup label="视频文件">
                  <option 
                    v-for="file in videoFiles" 
                    :key="file.id"
                    :value="file.id"
                  >
                    {{ file.name }} ({{ formatFileSize(file.size) }})
                  </option>
                </optgroup>
                <optgroup label="音频文件">
                  <option 
                    v-for="file in audioFiles" 
                    :key="file.id"
                    :value="file.id"
                  >
                    {{ file.name }} ({{ formatFileSize(file.size) }})
                  </option>
                </optgroup>
              </select>
            </div>

            <div class="grid grid-cols-2 gap-4">
              <div class="form-control">
                <label class="label">
                  <span class="label-text">视频质量</span>
                </label>
                <select v-model="videoQuality" class="select select-bordered">
                  <option value="720p">720p</option>
                  <option value="1080p">1080p</option>
                  <option value="1440p">1440p</option>
                  <option value="4k">4K</option>
                </select>
              </div>

              <div class="form-control">
                <label class="label">
                  <span class="label-text">帧率</span>
                </label>
                <select v-model="frameRate" class="select select-bordered">
                  <option value="30">30 FPS</option>
                  <option value="60">60 FPS</option>
                </select>
              </div>
            </div>

            <div class="form-control">
              <label class="label">
                <span class="label-text">码率设置</span>
              </label>
              <input 
                v-model.number="customBitrate"
                type="number" 
                placeholder="输入码率 (kbps)"
                class="input input-bordered"
                min="100"
                max="10000"
              >
            </div>

            <div class="flex gap-3 pt-4">
              <button 
                @click="startStreaming"
                class="btn btn-success gap-2 flex-1"
                :disabled="!canStartStreaming"
              >
                <i class="fas fa-play"></i>
                开始推流
              </button>
              <button 
                @click="stopStreaming"
                class="btn btn-error gap-2 flex-1"
                :disabled="!canStopStreaming"
              >
                <i class="fas fa-stop"></i>
                停止推流
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- 推流监控 -->
      <div class="card">
        <div class="card-body">
          <div class="flex items-center justify-between mb-6">
            <h2 class="text-xl font-semibold flex items-center">
              <i class="fas fa-chart-line mr-2 text-success"></i>
              推流监控
            </h2>
            <div class="flex items-center space-x-2">
              <button 
                @click="toggleAutoRefresh"
                class="btn btn-sm"
                :class="autoRefresh ? 'btn-success' : 'btn-outline'"
              >
                <i class="fas fa-sync-alt" :class="{ 'animate-spin': autoRefresh }"></i>
                自动刷新
              </button>
              <button 
                @click="clearStats"
                class="btn btn-sm btn-outline gap-2"
              >
                <i class="fas fa-trash"></i>
                清空
              </button>
            </div>
          </div>

          <!-- 实时图表 -->
          <div class="mb-6">
            <div class="flex items-center justify-between mb-3">
              <h3 class="text-sm font-medium">码率趋势</h3>
              <span class="text-sm text-foreground-secondary">最近5分钟</span>
            </div>
            <div class="h-32 bg-background-hover rounded-lg p-4 relative overflow-hidden">
              <canvas ref="bitrateChart" class="w-full h-full"></canvas>
              <div v-if="!isStreaming" class="absolute inset-0 flex items-center justify-center bg-background/80">
                <p class="text-foreground-secondary">暂无推流数据</p>
              </div>
            </div>
          </div>

          <!-- 推流统计 -->
          <div class="space-y-4">
            <div class="flex justify-between items-center p-3 bg-background-hover rounded-lg">
              <span class="text-sm text-foreground-secondary">开始时间</span>
              <span class="font-mono text-sm">{{ streamStartTime || '-' }}</span>
            </div>

            <div class="flex justify-between items-center p-3 bg-background-hover rounded-lg">
              <span class="text-sm text-foreground-secondary">已推流时长</span>
              <span class="font-mono text-sm">{{ streamingDuration }}</span>
            </div>

            <div class="flex justify-between items-center p-3 bg-background-hover rounded-lg">
              <span class="text-sm text-foreground-secondary">当前码率</span>
              <span class="font-mono text-sm">{{ currentBitrate }}</span>
            </div>

            <div class="flex justify-between items-center p-3 bg-background-hover rounded-lg">
              <span class="text-sm text-foreground-secondary">帧率</span>
              <span class="font-mono text-sm">{{ currentFrameRate }} FPS</span>
            </div>

            <div class="flex justify-between items-center p-3 bg-background-hover rounded-lg">
              <span class="text-sm text-foreground-secondary">分辨率</span>
              <span class="font-mono text-sm">{{ currentResolution }}</span>
            </div>

            <div class="flex justify-between items-center p-3 bg-background-hover rounded-lg">
              <span class="text-sm text-foreground-secondary">丢包率</span>
              <span class="font-mono text-sm" :class="getPacketLossColor()">{{ packetLossRate }}%</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 推流日志 -->
    <div class="card">
      <div class="card-body">
        <div class="flex items-center justify-between mb-6">
          <h2 class="text-xl font-semibold flex items-center">
            <i class="fas fa-terminal mr-2 text-gray-600"></i>
            推流日志
          </h2>
          <div class="flex items-center space-x-2">
            <select v-model="logLevel" class="select select-bordered select-sm">
              <option value="all">全部日志</option>
              <option value="info">信息</option>
              <option value="warning">警告</option>
              <option value="error">错误</option>
            </select>
            <button 
              @click="clearLogs"
              class="btn btn-sm btn-outline gap-2"
            >
              <i class="fas fa-trash"></i>
              清空
            </button>
          </div>
        </div>

        <div class="h-64 overflow-y-auto font-mono text-sm bg-background-hover rounded-lg p-4">
          <div 
            v-for="(log, index) in filteredLogs" 
            :key="index"
            class="mb-2"
            :class="getLogColor(log.level)"
          >
            <span class="text-foreground-secondary">[{{ formatLogTime(log.timestamp) }}]</span>
            <span class="ml-2">{{ log.message }}</span>
          </div>
          
          <div v-if="filteredLogs.length === 0" class="text-center text-foreground-secondary">
            <i class="fas fa-info-circle mr-2"></i>
            暂无推流日志
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useStreamingStore, useAccountStore, useFileStore } from '../stores'

const streamingStore = useStreamingStore()
const accountStore = useAccountStore()
const fileStore = useFileStore()

// 响应式数据
const streamKey = ref('')
const selectedAccount = ref('')
const selectedMediaFile = ref('')
const videoQuality = ref('1080p')
const frameRate = ref('30')
const customBitrate = ref(3000)
const autoRefresh = ref(false)
const logLevel = ref('all')
const isLoading = ref(false)

// 图表相关
const bitrateChart = ref(null)
let chartContext = null
let chartAnimation = null

// 计算属性
const streamStatus = computed(() => streamingStore.status)
const currentViewers = computed(() => streamingStore.currentViewers)
const streamingDuration = computed(() => streamingStore.duration)
const bitrate = computed(() => streamingStore.bitrate)
const currentBitrate = computed(() => streamingStore.currentBitrate)
const currentFrameRate = computed(() => streamingStore.currentFrameRate)
const currentResolution = computed(() => streamingStore.currentResolution)
const packetLossRate = computed(() => streamingStore.packetLossRate)
const streamStartTime = computed(() => streamingStore.startTime)
const streamLogs = computed(() => streamingStore.logs)

const availableAccounts = computed(() => 
  accountStore.accounts.filter(account => account.is_logged_in)
)

const videoFiles = computed(() => fileStore.videoFiles)
const audioFiles = computed(() => fileStore.audioFiles)

const canStartStreaming = computed(() => 
  streamKey.value && 
  selectedAccount.value && 
  selectedMediaFile.value && 
  streamStatus.value !== 'streaming'
)

const canStopStreaming = computed(() => 
  streamStatus.value === 'streaming'
)

const filteredLogs = computed(() => {
  if (logLevel.value === 'all') {
    return streamLogs.value
  }
  return streamLogs.value.filter(log => log.level === logLevel.value)
})

// 生命周期
onMounted(async () => {
  await loadInitialData()
  initChart()
  startAutoRefresh()
})

onUnmounted(() => {
  stopAutoRefresh()
  if (chartAnimation) {
    cancelAnimationFrame(chartAnimation)
  }
})

// 监听
watch(streamStatus, (newStatus) => {
  if (newStatus === 'streaming') {
    startChartAnimation()
  } else {
    stopChartAnimation()
  }
})

// 方法
const loadInitialData = async () => {
  try {
    isLoading.value = true
    await Promise.all([
      accountStore.fetchAccounts(),
      fileStore.fetchFiles()
    ])
    
    // 加载推流状态
    await streamingStore.fetchStatus()
  } catch (error) {
    console.error('加载初始数据失败:', error)
    ElMessage.error('加载数据失败')
  } finally {
    isLoading.value = false
  }
}

const refreshStatus = async () => {
  try {
    isLoading.value = true
    await streamingStore.fetchStatus()
  } catch (error) {
    console.error('刷新状态失败:', error)
    ElMessage.error('刷新状态失败')
  } finally {
    isLoading.value = false
  }
}

const getStreamKey = async () => {
  if (!selectedAccount.value) {
    ElMessage.warning('请先选择TikTok账号')
    return
  }

  try {
    const result = await streamingStore.getStreamKey(selectedAccount.value)
    if (result.success && result.data?.stream_key) {
      streamKey.value = result.data.stream_key
      ElMessage.success('推流码获取成功')
    } else {
      ElMessage.error(result.message || '获取推流码失败')
    }
  } catch (error) {
    console.error('获取推流码失败:', error)
    ElMessage.error('获取推流码失败')
  }
}

const startStreaming = async () => {
  if (!canStartStreaming.value) {
    ElMessage.warning('请填写完整的推流信息')
    return
  }

  try {
    const streamingConfig = {
      stream_key: streamKey.value,
      account_id: selectedAccount.value,
      media_file_id: selectedMediaFile.value,
      video_quality: videoQuality.value,
      frame_rate: parseInt(frameRate.value),
      bitrate: customBitrate.value
    }

    const result = await streamingStore.startStreaming(streamingConfig)
    if (result.success) {
      ElMessage.success('推流开始成功')
      startAutoRefresh()
    } else {
      ElMessage.error(result.message || '推流开始失败')
    }
  } catch (error) {
    console.error('开始推流失败:', error)
    ElMessage.error('开始推流失败')
  }
}

const stopStreaming = async () => {
  try {
    const result = await streamingStore.stopStreaming()
    if (result.success) {
      ElMessage.success('推流停止成功')
      stopAutoRefresh()
    } else {
      ElMessage.error(result.message || '推流停止失败')
    }
  } catch (error) {
    console.error('停止推流失败:', error)
    ElMessage.error('停止推流失败')
  }
}

const toggleAutoRefresh = () => {
  autoRefresh.value = !autoRefresh.value
  if (autoRefresh.value) {
    startAutoRefresh()
  } else {
    stopAutoRefresh()
  }
}

const clearStats = () => {
  streamingStore.clearStats()
  ElMessage.success('统计数据已清空')
}

const clearLogs = () => {
  streamingStore.clearLogs()
  ElMessage.success('日志已清空')
}

// 图表相关方法
const initChart = () => {
  nextTick(() => {
    if (bitrateChart.value) {
      chartContext = bitrateChart.value.getContext('2d')
      drawChart()
    }
  })
}

const drawChart = () => {
  if (!chartContext) return
  
  const canvas = bitrateChart.value
  const width = canvas.width = canvas.offsetWidth
  const height = canvas.height = canvas.offsetHeight
  
  chartContext.clearRect(0, 0, width, height)
  
  // 绘制网格
  chartContext.strokeStyle = 'hsl(var(--foreground-secondary) / 0.2)'
  chartContext.lineWidth = 1
  
  // 垂直网格线
  for (let i = 0; i <= 10; i++) {
    const x = (width / 10) * i
    chartContext.beginPath()
    chartContext.moveTo(x, 0)
    chartContext.lineTo(x, height)
    chartContext.stroke()
  }
  
  // 水平网格线
  for (let i = 0; i <= 5; i++) {
    const y = (height / 5) * i
    chartContext.beginPath()
    chartContext.moveTo(0, y)
    chartContext.lineTo(width, y)
    chartContext.stroke()
  }
  
  // 绘制码率曲线
  const bitrateData = streamingStore.bitrateHistory
  if (bitrateData.length > 1) {
    const maxBitrate = Math.max(...bitrateData, 5000)
    const scale = height / maxBitrate
    
    chartContext.strokeStyle = 'hsl(var(--success))'
    chartContext.lineWidth = 2
    chartContext.beginPath()
    
    bitrateData.forEach((bitrate, index) => {
      const x = (width / (bitrateData.length - 1)) * index
      const y = height - (bitrate * scale)
      
      if (index === 0) {
        chartContext.moveTo(x, y)
      } else {
        chartContext.lineTo(x, y)
      }
    })
    
    chartContext.stroke()
  }
}

const startChartAnimation = () => {
  const animate = () => {
    drawChart()
    chartAnimation = requestAnimationFrame(animate)
  }
  animate()
}

const stopChartAnimation = () => {
  if (chartAnimation) {
    cancelAnimationFrame(chartAnimation)
    chartAnimation = null
  }
}

const startAutoRefresh = () => {
  if (autoRefresh.value && streamStatus.value === 'streaming') {
    streamingStore.startAutoRefresh()
  }
}

const stopAutoRefresh = () => {
  streamingStore.stopAutoRefresh()
}

// 工具函数
const getStatusColor = (status) => {
  switch (status) {
    case 'streaming': return 'bg-success'
    case 'connecting': return 'bg-warning'
    case 'error': return 'bg-error'
    default: return 'bg-gray-500'
  }
}

const getStatusText = (status) => {
  switch (status) {
    case 'streaming': return '推流中'
    case 'connecting': return '连接中'
    case 'error': return '错误'
    default: return '离线'
  }
}

const getPacketLossColor = () => {
  const rate = packetLossRate.value
  if (rate < 1) return 'text-success'
  if (rate < 5) return 'text-warning'
  return 'text-error'
}

const getLogColor = (level) => {
  switch (level) {
    case 'error': return 'text-error'
    case 'warning': return 'text-warning'
    case 'info': return 'text-info'
    default: return 'text-foreground'
  }
}

const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

const formatLogTime = (timestamp) => {
  return new Date(timestamp).toLocaleTimeString('zh-CN')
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

.select {
  @apply w-full px-3 py-2 border border-border rounded-lg bg-background text-foreground focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-all duration-200;
}

/* 按钮样式 */
.btn {
  @apply inline-flex items-center justify-center px-4 py-2 rounded-lg font-medium transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed;
}

.btn-sm {
  @apply px-3 py-1.5 text-sm;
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

.btn-outline {
  @apply border border-border text-foreground hover:bg-background-hover focus:ring-primary;
}

.btn-warning {
  @apply bg-warning text-white hover:bg-yellow-600 focus:ring-yellow-500;
}

/* 渐变背景 */
.bg-gradient-to-br {
  background-image: linear-gradient(to bottom right, var(--tw-gradient-stops));
}

.from-green-500\\/10 {
  --tw-gradient-from: hsl(142 71% 45% / 0.1);
  --tw-gradient-to: hsl(142 71% 45% / 0);
  --tw-gradient-stops: var(--tw-gradient-from), var(--tw-gradient-to);
}

.to-green-500\\/5 {
  --tw-gradient-to: hsl(142 71% 45% / 0.05);
}

.border-green-500\\/20 {
  border-color: hsl(142 71% 45% / 0.2);
}

/* 日志样式 */
.font-mono {
  font-family: 'JetBrains Mono', 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
}
</style>