import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '../utils/api'

// 用户状态管理
export const useUserStore = defineStore('user', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || '')
  const isAuthenticated = computed(() => !!token.value)

  const login = async (credentials) => {
    try {
      const response = await api.post('/auth/login', credentials)
      token.value = response.data.token
      user.value = response.data.user
      localStorage.setItem('token', token.value)
      return response.data
    } catch (error) {
      throw error
    }
  }

  const register = async (userData) => {
    try {
      const response = await api.post('/auth/register', userData)
      token.value = response.data.token
      user.value = response.data.user
      localStorage.setItem('token', token.value)
      return response.data
    } catch (error) {
      throw error
    }
  }

  const logout = () => {
    token.value = ''
    user.value = null
    localStorage.removeItem('token')
  }

  const updateProfile = async (profileData) => {
    try {
      const response = await api.put('/auth/profile', profileData)
      user.value = response.data.user
      return response.data
    } catch (error) {
      throw error
    }
  }

  return {
    user,
    token,
    isAuthenticated,
    login,
    register,
    logout,
    updateProfile
  }
})

// TikTok账号状态管理
export const useTikTokStore = defineStore('tiktok', () => {
  const accounts = ref([])
  const currentAccount = ref(null)
  const streamKey = ref('')
  const isStreaming = ref(false)
  const streamStatus = ref('offline')

  const fetchAccounts = async () => {
    try {
      const response = await api.get('/tiktok/accounts')
      accounts.value = response.data.accounts
      return response.data
    } catch (error) {
      throw error
    }
  }

  const addAccount = async (accountData) => {
    try {
      const response = await api.post('/tiktok/accounts', accountData)
      accounts.value.push(response.data.account)
      return response.data
    } catch (error) {
      throw error
    }
  }

  const removeAccount = async (accountId) => {
    try {
      await api.delete(`/tiktok/accounts/${accountId}`)
      accounts.value = accounts.value.filter(acc => acc.id !== accountId)
      if (currentAccount.value?.id === accountId) {
        currentAccount.value = null
      }
    } catch (error) {
      throw error
    }
  }

  const getStreamKey = async (accountId) => {
    try {
      const response = await api.post(`/tiktok/accounts/${accountId}/stream-key`)
      streamKey.value = response.data.stream_key
      return response.data
    } catch (error) {
      throw error
    }
  }

  const startStreaming = async (config) => {
    try {
      const response = await api.post('/streaming/start', config)
      isStreaming.value = true
      streamStatus.value = 'streaming'
      return response.data
    } catch (error) {
      throw error
    }
  }

  const stopStreaming = async () => {
    try {
      const response = await api.post('/streaming/stop')
      isStreaming.value = false
      streamStatus.value = 'offline'
      return response.data
    } catch (error) {
      throw error
    }
  }

  return {
    accounts,
    currentAccount,
    streamKey,
    isStreaming,
    streamStatus,
    fetchAccounts,
    addAccount,
    removeAccount,
    getStreamKey,
    startStreaming,
    stopStreaming
  }
})

// 文件管理状态
export const useFileStore = defineStore('files', () => {
  const videoFiles = ref([])
  const audioFiles = ref([])
  const videoDirectory = ref('')
  const audioDirectory = ref('')
  const currentFile = ref(null)

  const fetchFiles = async () => {
    try {
      const [videoResponse, audioResponse] = await Promise.all([
        api.get('/files/videos'),
        api.get('/files/audios')
      ])
      videoFiles.value = videoResponse.data.files
      audioFiles.value = audioResponse.data.files
      videoDirectory.value = videoResponse.data.directory
      audioDirectory.value = audioResponse.data.directory
    } catch (error) {
      throw error
    }
  }

  const selectDirectory = async (type) => {
    try {
      const response = await api.post('/files/select-directory', { type })
      if (type === 'video') {
        videoDirectory.value = response.data.directory
        videoFiles.value = response.data.files
      } else {
        audioDirectory.value = response.data.directory
        audioFiles.value = response.data.files
      }
      return response.data
    } catch (error) {
      throw error
    }
  }

  const bindProduct = async (fileId, productData) => {
    try {
      const response = await api.post(`/files/${fileId}/bind-product`, productData)
      // 更新本地文件数据
      const file = [...videoFiles.value, ...audioFiles.value].find(f => f.id === fileId)
      if (file) {
        file.product = response.data.product
      }
      return response.data
    } catch (error) {
      throw error
    }
  }

  const unbindProduct = async (fileId) => {
    try {
      const response = await api.delete(`/files/${fileId}/unbind-product`)
      const file = [...videoFiles.value, ...audioFiles.value].find(f => f.id === fileId)
      if (file) {
        file.product = null
      }
      return response.data
    } catch (error) {
      throw error
    }
  }

  return {
    videoFiles,
    audioFiles,
    videoDirectory,
    audioDirectory,
    currentFile,
    fetchFiles,
    selectDirectory,
    bindProduct,
    unbindProduct
  }
})

// 系统状态管理
export const useSystemStore = defineStore('system', () => {
  const logs = ref([])
  const systemStatus = ref('offline')
  const isLoading = ref(false)
  const error = ref(null)

  const fetchLogs = async (limit = 100) => {
    try {
      const response = await api.get(`/system/logs?limit=${limit}`)
      logs.value = response.data.logs
      return response.data
    } catch (error) {
      throw error
    }
  }

  const addLog = (log) => {
    logs.value.unshift(log)
    // 限制日志数量
    if (logs.value.length > 1000) {
      logs.value = logs.value.slice(0, 1000)
    }
  }

  const clearLogs = async () => {
    try {
      await api.delete('/system/logs')
      logs.value = []
    } catch (error) {
      throw error
    }
  }

  const exportLogs = async () => {
    try {
      const response = await api.get('/system/logs/export', {
        responseType: 'blob'
      })
      // 创建下载链接
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `logs_${new Date().toISOString()}.txt`)
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
    } catch (error) {
      throw error
    }
  }

  const updateStatus = (status) => {
    systemStatus.value = status
  }

  const setLoading = (loading) => {
    isLoading.value = loading
  }

  const setError = (err) => {
    error.value = err
  }

  return {
    logs,
    systemStatus,
    isLoading,
    error,
    fetchLogs,
    addLog,
    clearLogs,
    exportLogs,
    updateStatus,
    setLoading,
    setError
  }
})

// 兼容旧名称的导出
export const useAccountStore = useTikTokStore
export const useStreamingStore = useTikTokStore
  const logs = ref([])
  const systemStatus = ref('offline')
  const isLoading = ref(false)
  const error = ref(null)

  const fetchLogs = async (limit = 100) => {
    try {
      const response = await api.get(`/system/logs?limit=${limit}`)
      logs.value = response.data.logs
      return response.data
    } catch (error) {
      throw error
    }
  }

  const addLog = (log) => {
    logs.value.unshift(log)
    // 限制日志数量
    if (logs.value.length > 1000) {
      logs.value = logs.value.slice(0, 1000)
    }
  }

  const clearLogs = async () => {
    try {
      await api.delete('/system/logs')
      logs.value = []
    } catch (error) {
      throw error
    }
  }

  const exportLogs = async () => {
    try {
      const response = await api.get('/system/logs/export', {
        responseType: 'blob'
      })
      // 创建下载链接
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `logs_${new Date().toISOString()}.txt`)
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
    } catch (error) {
      throw error
    }
  }

  const updateStatus = (status) => {
    systemStatus.value = status
  }

  const setLoading = (loading) => {
    isLoading.value = loading
  }

  const setError = (err) => {
    error.value = err
  }

  return {
    logs,
    systemStatus,
    isLoading,
    error,
    fetchLogs,
    addLog,
    clearLogs,
    exportLogs,
    updateStatus,
    setLoading,
    setError
  }
})