<template>
  <div class="space-y-6">
    <!-- 页面标题 -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-3xl font-bold text-foreground">系统日志</h1>
        <p class="text-foreground-secondary mt-1">查看系统运行日志和错误信息</p>
      </div>
      <div class="flex items-center space-x-4">
        <button 
          @click="refreshLogs"
          class="btn btn-outline gap-2"
          :disabled="isLoading"
        >
          <i class="fas fa-sync-alt" :class="{ 'animate-spin': isLoading }"></i>
          刷新
        </button>
        <button 
          @click="exportLogs"
          class="btn btn-info gap-2"
        >
          <i class="fas fa-download"></i>
          导出
        </button>
      </div>
    </div>

    <!-- 日志统计卡片 -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
      <div class="card bg-gradient-to-br from-blue-500/10 to-blue-500/5 border-blue-500/20">
        <div class="card-body">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-foreground-secondary">总日志数</p>
              <p class="text-2xl font-bold text-blue-500">{{ totalLogs }}</p>
            </div>
            <div class="w-12 h-12 bg-blue-500/20 rounded-lg flex items-center justify-center">
              <i class="fas fa-file-alt text-blue-500 text-xl"></i>
            </div>
          </div>
        </div>
      </div>

      <div class="card bg-gradient-to-br from-green-500/10 to-green-500/5 border-green-500/20">
        <div class="card-body">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-foreground-secondary">信息日志</p>
              <p class="text-2xl font-bold text-green-500">{{ infoLogs }}</p>
            </div>
            <div class="w-12 h-12 bg-green-500/20 rounded-lg flex items-center justify-center">
              <i class="fas fa-info-circle text-green-500 text-xl"></i>
            </div>
          </div>
        </div>
      </div>

      <div class="card bg-gradient-to-br from-yellow-500/10 to-yellow-500/5 border-yellow-500/20">
        <div class="card-body">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-foreground-secondary">警告日志</p>
              <p class="text-2xl font-bold text-yellow-500">{{ warningLogs }}</p>
            </div>
            <div class="w-12 h-12 bg-yellow-500/20 rounded-lg flex items-center justify-center">
              <i class="fas fa-exclamation-triangle text-yellow-500 text-xl"></i>
            </div>
          </div>
        </div>
      </div>

      <div class="card bg-gradient-to-br from-red-500/10 to-red-500/5 border-red-500/20">
        <div class="card-body">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-foreground-secondary">错误日志</p>
              <p class="text-2xl font-bold text-red-500">{{ errorLogs }}</p>
            </div>
            <div class="w-12 h-12 bg-red-500/20 rounded-lg flex items-center justify-center">
              <i class="fas fa-exclamation-circle text-red-500 text-xl"></i>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 日志筛选器 -->
    <div class="card">
      <div class="card-body">
        <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div class="form-control">
            <label class="label">
              <span class="label-text">日志级别</span>
            </label>
            <select v-model="filters.level" class="select select-bordered">
              <option value="">全部级别</option>
              <option value="debug">调试</option>
              <option value="info">信息</option>
              <option value="warning">警告</option>
              <option value="error">错误</option>
              <option value="critical">严重</option>
            </select>
          </div>

          <div class="form-control">
            <label class="label">
              <span class="label-text">模块</span>
            </label>
            <select v-model="filters.module" class="select select-bordered">
              <option value="">全部模块</option>
              <option value="auth">认证</option>
              <option value="streaming">推流</option>
              <option value="files">文件</option>
              <option value="system">系统</option>
              <option value="tiktok">TikTok</option>
            </select>
          </div>

          <div class="form-control">
            <label class="label">
              <span class="label-text">操作</span>
            </label>
            <input 
              v-model="filters.action"
              type="text" 
              placeholder="搜索操作..."
              class="input input-bordered"
            >
          </div>

          <div class="form-control">
            <label class="label">
              <span class="label-text">时间范围</span>
            </label>
            <select v-model="filters.timeRange" class="select select-bordered">
              <option value="1h">最近1小时</option>
              <option value="6h">最近6小时</option>
              <option value="24h">最近24小时</option>
              <option value="7d">最近7天</option>
              <option value="30d">最近30天</option>
              <option value="all">全部时间</option>
            </select>
          </div>
        </div>

        <div class="flex gap-3 mt-4">
          <button 
            @click="applyFilters"
            class="btn btn-primary gap-2"
          >
            <i class="fas fa-filter"></i>
            应用筛选
          </button>
          <button 
            @click="resetFilters"
            class="btn btn-outline gap-2"
          >
            <i class="fas fa-undo"></i>
            重置
          </button>
          <button 
            @click="clearOldLogs"
            class="btn btn-error gap-2 ml-auto"
          >
            <i class="fas fa-trash"></i>
            清理旧日志
          </button>
        </div>
      </div>
    </div>

    <!-- 日志列表 -->
    <div class="card">
      <div class="card-body">
        <div class="flex items-center justify-between mb-6">
          <h2 class="text-xl font-semibold flex items-center">
            <i class="fas fa-list mr-2 text-primary"></i>
            日志列表
          </h2>
          <div class="flex items-center space-x-2">
            <span class="text-sm text-foreground-secondary">
              显示 {{ filteredLogs.length }} / {{ logs.length }} 条日志
            </span>
            <button 
              @click="toggleAutoScroll"
              class="btn btn-sm"
              :class="autoScroll ? 'btn-success' : 'btn-outline'"
            >
              <i class="fas fa-arrow-down"></i>
              自动滚动
            </button>
          </div>
        </div>

        <div 
          ref="logContainer"
          class="h-96 overflow-y-auto font-mono text-sm bg-background-hover rounded-lg p-4"
        >
          <div 
            v-for="(log, index) in filteredLogs" 
            :key="log.id || index"
            class="mb-2 p-2 rounded hover:bg-background-hover/80 transition-colors"
            :class="getLogLevelClass(log.level)"
          >
            <div class="flex items-start space-x-3">
              <div class="flex-shrink-0 w-6 text-center">
                <i :class="getLogIcon(log.level)" class="text-xs"></i>
              </div>
              <div class="flex-1 min-w-0">
                <div class="flex items-center space-x-2 mb-1">
                  <span class="text-xs text-foreground-secondary font-mono">
                    {{ formatLogTime(log.created_at) }}
                  </span>
                  <span class="px-2 py-0.5 text-xs rounded-full" :class="getLogLevelBadge(log.level)">
                    {{ log.level.toUpperCase() }}
                  </span>
                  <span class="text-xs text-foreground-secondary">
                    {{ log.module }}
                  </span>
                  <span v-if="log.action" class="text-xs text-foreground-secondary">
                    {{ log.action }}
                  </span>
                </div>
                <div class="text-sm">{{ log.message }}</div>
                <div v-if="log.details" class="mt-1 text-xs text-foreground-secondary bg-background/50 rounded p-2">
                  <pre class="whitespace-pre-wrap">{{ formatLogDetails(log.details) }}</pre>
                </div>
                <div v-if="log.user_id" class="mt-1 text-xs text-foreground-secondary">
                  用户ID: {{ log.user_id }}
                </div>
              </div>
            </div>
          </div>
          
          <div v-if="filteredLogs.length === 0" class="text-center text-foreground-secondary py-8">
            <i class="fas fa-search text-4xl mb-4"></i>
            <p>没有找到符合条件的日志</p>
            <button 
              @click="resetFilters"
              class="btn btn-primary mt-4 gap-2"
            >
              <i class="fas fa-undo"></i>
              重置筛选条件
            </button>
          </div>
        </div>

        <!-- 分页 -->
        <div class="flex items-center justify-between mt-6">
          <div class="flex items-center space-x-2">
            <span class="text-sm text-foreground-secondary">每页显示</span>
            <select v-model="pagination.pageSize" class="select select-bordered select-sm">
              <option :value="50">50条</option>
              <option :value="100">100条</option>
              <option :value="200">200条</option>
              <option :value="500">500条</option>
            </select>
          </div>
          
          <div class="flex items-center space-x-2">
            <button 
              @click="goToPage(pagination.currentPage - 1)"
              class="btn btn-sm btn-outline"
              :disabled="pagination.currentPage <= 1"
            >
              <i class="fas fa-chevron-left"></i>
            </button>
            
            <span class="text-sm">
              第 {{ pagination.currentPage }} / {{ totalPages }} 页
            </span>
            
            <button 
              @click="goToPage(pagination.currentPage + 1)"
              class="btn btn-sm btn-outline"
              :disabled="pagination.currentPage >= totalPages"
            >
              <i class="fas fa-chevron-right"></i>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useSystemStore } from '../stores'

const systemStore = useSystemStore()

// 响应式数据
const filters = ref({
  level: '',
  module: '',
  action: '',
  timeRange: '24h'
})

const pagination = ref({
  currentPage: 1,
  pageSize: 100
})

const isLoading = ref(false)
const autoScroll = ref(true)
const logContainer = ref(null)
let autoScrollInterval = null

// 计算属性
const logs = computed(() => systemStore.logs)

const totalLogs = computed(() => logs.value.length)

const infoLogs = computed(() => 
  logs.value.filter(log => log.level === 'info').length
)

const warningLogs = computed(() => 
  logs.value.filter(log => log.level === 'warning').length
)

const errorLogs = computed(() => 
  logs.value.filter(log => log.level === 'error').length
)

const filteredLogs = computed(() => {
  let filtered = logs.value
  
  // 应用筛选条件
  if (filters.value.level) {
    filtered = filtered.filter(log => log.level === filters.value.level)
  }
  
  if (filters.value.module) {
    filtered = filtered.filter(log => log.module === filters.value.module)
  }
  
  if (filters.value.action) {
    const query = filters.value.action.toLowerCase()
    filtered = filtered.filter(log => 
      log.action && log.action.toLowerCase().includes(query)
    )
  }
  
  if (filters.value.timeRange !== 'all') {
    const now = new Date()
    const cutoffTime = new Date()
    
    switch (filters.value.timeRange) {
      case '1h':
        cutoffTime.setHours(now.getHours() - 1)
        break
      case '6h':
        cutoffTime.setHours(now.getHours() - 6)
        break
      case '24h':
        cutoffTime.setDate(now.getDate() - 1)
        break
      case '7d':
        cutoffTime.setDate(now.getDate() - 7)
        break
      case '30d':
        cutoffTime.setDate(now.getDate() - 30)
        break
    }
    
    filtered = filtered.filter(log => 
      new Date(log.created_at) >= cutoffTime
    )
  }
  
  // 分页
  const start = (pagination.value.currentPage - 1) * pagination.value.pageSize
  const end = start + pagination.value.pageSize
  
  return filtered.slice(start, end)
})

const totalPages = computed(() => {
  let filtered = logs.value
  
  // 应用相同的筛选条件
  if (filters.value.level) {
    filtered = filtered.filter(log => log.level === filters.value.level)
  }
  
  if (filters.value.module) {
    filtered = filtered.filter(log => log.module === filters.value.module)
  }
  
  if (filters.value.action) {
    const query = filters.value.action.toLowerCase()
    filtered = filtered.filter(log => 
      log.action && log.action.toLowerCase().includes(query)
    )
  }
  
  if (filters.value.timeRange !== 'all') {
    const now = new Date()
    const cutoffTime = new Date()
    
    switch (filters.value.timeRange) {
      case '1h':
        cutoffTime.setHours(now.getHours() - 1)
        break
      case '6h':
        cutoffTime.setHours(now.getHours() - 6)
        break
      case '24h':
        cutoffTime.setDate(now.getDate() - 1)
        break
      case '7d':
        cutoffTime.setDate(now.getDate() - 7)
        break
      case '30d':
        cutoffTime.setDate(now.getDate() - 30)
        break
    }
    
    filtered = filtered.filter(log => 
      new Date(log.created_at) >= cutoffTime
    )
  }
  
  return Math.ceil(filtered.length / pagination.value.pageSize)
})

// 生命周期
onMounted(async () => {
  await loadInitialData()
  startAutoScroll()
})

onUnmounted(() => {
  stopAutoScroll()
})

// 监听
watch(filteredLogs, () => {
  if (autoScroll.value) {
    scrollToBottom()
  }
})

// 方法
const loadInitialData = async () => {
  try {
    isLoading.value = true
    await systemStore.fetchLogs()
  } catch (error) {
    console.error('加载日志失败:', error)
    ElMessage.error('加载日志失败')
  } finally {
    isLoading.value = false
  }
}

const refreshLogs = async () => {
  await loadInitialData()
}

const applyFilters = async () => {
  pagination.value.currentPage = 1
  await loadInitialData()
}

const resetFilters = () => {
  filters.value = {
    level: '',
    module: '',
    action: '',
    timeRange: '24h'
  }
  pagination.value.currentPage = 1
  loadInitialData()
}

const clearOldLogs = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要清理30天前的旧日志吗？此操作不可恢复。',
      '确认清理',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    const result = await systemStore.clearOldLogs(30)
    if (result.success) {
      ElMessage.success(`成功清理了 ${result.data.deleted_count} 条旧日志`)
      await loadInitialData()
    } else {
      ElMessage.error(result.message || '清理失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('清理日志失败:', error)
      ElMessage.error('清理失败')
    }
  }
}

const exportLogs = async () => {
  try {
    const result = await systemStore.exportLogs(filters.value)
    if (result.success && result.data?.download_url) {
      // 创建下载链接
      const link = document.createElement('a')
      link.href = result.data.download_url
      link.download = `logs_${new Date().toISOString().slice(0, 10)}.json`
      link.click()
      
      ElMessage.success('日志导出成功')
    } else {
      ElMessage.error(result.message || '导出失败')
    }
  } catch (error) {
    console.error('导出日志失败:', error)
    ElMessage.error('导出失败')
  }
}

const toggleAutoScroll = () => {
  autoScroll.value = !autoScroll.value
  if (autoScroll.value) {
    startAutoScroll()
  } else {
    stopAutoScroll()
  }
}

const startAutoScroll = () => {
  if (autoScroll.value) {
    autoScrollInterval = setInterval(() => {
      scrollToBottom()
    }, 1000)
  }
}

const stopAutoScroll = () => {
  if (autoScrollInterval) {
    clearInterval(autoScrollInterval)
    autoScrollInterval = null
  }
}

const scrollToBottom = () => {
  nextTick(() => {
    if (logContainer.value) {
      logContainer.value.scrollTop = logContainer.value.scrollHeight
    }
  })
}

const goToPage = (page) => {
  if (page >= 1 && page <= totalPages.value) {
    pagination.value.currentPage = page
  }
}

// 工具函数
const getLogLevelClass = (level) => {
  switch (level) {
    case 'error':
    case 'critical':
      return 'bg-error/10 border-l-4 border-error'
    case 'warning':
      return 'bg-warning/10 border-l-4 border-warning'
    case 'info':
      return 'bg-info/10 border-l-4 border-info'
    case 'debug':
      return 'bg-gray-500/10 border-l-4 border-gray-500'
    default:
      return 'border-l-4 border-border'
  }
}

const getLogIcon = (level) => {
  switch (level) {
    case 'error':
    case 'critical':
      return 'fas fa-exclamation-circle text-error'
    case 'warning':
      return 'fas fa-exclamation-triangle text-warning'
    case 'info':
      return 'fas fa-info-circle text-info'
    case 'debug':
      return 'fas fa-bug text-gray-500'
    default:
      return 'fas fa-circle text-foreground-secondary'
  }
}

const getLogLevelBadge = (level) => {
  switch (level) {
    case 'error':
    case 'critical':
      return 'bg-error text-error-foreground'
    case 'warning':
      return 'bg-warning text-warning-foreground'
    case 'info':
      return 'bg-info text-info-foreground'
    case 'debug':
      return 'bg-gray-500 text-white'
    default:
      return 'bg-border text-foreground'
  }
}

const formatLogTime = (timestamp) => {
  return new Date(timestamp).toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

const formatLogDetails = (details) => {
  if (typeof details === 'string') {
    try {
      const parsed = JSON.parse(details)
      return JSON.stringify(parsed, null, 2)
    } catch {
      return details
    }
  }
  return JSON.stringify(details, null, 2)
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

.btn-info {
  @apply bg-info text-white hover:bg-blue-600 focus:ring-blue-500;
}

.btn-error {
  @apply bg-error text-white hover:bg-red-600 focus:ring-red-500;
}

.btn-outline {
  @apply border border-border text-foreground hover:bg-background-hover focus:ring-primary;
}

/* 渐变背景 */
.bg-gradient-to-br {
  background-image: linear-gradient(to bottom right, var(--tw-gradient-stops));
}

.from-blue-500\\/10 {
  --tw-gradient-from: hsl(217 91% 60% / 0.1);
  --tw-gradient-to: hsl(217 91% 60% / 0);
  --tw-gradient-stops: var(--tw-gradient-from), var(--tw-gradient-to);
}

.to-blue-500\\/5 {
  --tw-gradient-to: hsl(217 91% 60% / 0.05);
}

.border-blue-500\\/20 {
  border-color: hsl(217 91% 60% / 0.2);
}

/* 代码字体 */
.font-mono {
  font-family: 'JetBrains Mono', 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
}

/* 日志容器样式 */
.h-96 {
  max-height: 24rem;
}

.overflow-y-auto {
  scrollbar-width: thin;
  scrollbar-color: hsl(var(--foreground-secondary) / 0.3) transparent;
}

.overflow-y-auto::-webkit-scrollbar {
  width: 6px;
}

.overflow-y-auto::-webkit-scrollbar-track {
  background: transparent;
}

.overflow-y-auto::-webkit-scrollbar-thumb {
  background: hsl(var(--foreground-secondary) / 0.3);
  border-radius: 3px;
}

.overflow-y-auto::-webkit-scrollbar-thumb:hover {
  background: hsl(var(--foreground-secondary) / 0.5);
}
</style>