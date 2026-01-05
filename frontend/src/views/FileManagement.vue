<template>
  <div class="space-y-6">
    <!-- 页面标题 -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-3xl font-bold text-foreground">文件管理</h1>
        <p class="text-foreground-secondary mt-1">管理你的视频和音频文件，绑定商品信息</p>
      </div>
      <div class="flex items-center space-x-4">
        <button 
          @click="handleUploadFiles"
          class="btn btn-primary gap-2"
        >
          <i class="fas fa-upload"></i>
          上传文件
        </button>
        <button 
          @click="refreshFiles"
          class="btn btn-outline gap-2"
          :disabled="isLoading"
        >
          <i class="fas fa-sync-alt" :class="{ 'animate-spin': isLoading }"></i>
          刷新
        </button>
      </div>
    </div>

    <!-- 文件统计卡片 -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
      <div class="card bg-gradient-to-br from-purple-500/10 to-purple-500/5 border-purple-500/20">
        <div class="card-body">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-foreground-secondary">总文件数</p>
              <p class="text-2xl font-bold text-purple-500">{{ totalFiles }}</p>
            </div>
            <div class="w-12 h-12 bg-purple-500/20 rounded-lg flex items-center justify-center">
              <i class="fas fa-folder-open text-purple-500 text-xl"></i>
            </div>
          </div>
        </div>
      </div>

      <div class="card bg-gradient-to-br from-blue-500/10 to-blue-500/5 border-blue-500/20">
        <div class="card-body">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-foreground-secondary">视频文件</p>
              <p class="text-2xl font-bold text-blue-500">{{ videoFiles.length }}</p>
            </div>
            <div class="w-12 h-12 bg-blue-500/20 rounded-lg flex items-center justify-center">
              <i class="fas fa-video text-blue-500 text-xl"></i>
            </div>
          </div>
        </div>
      </div>

      <div class="card bg-gradient-to-br from-green-500/10 to-green-500/5 border-green-500/20">
        <div class="card-body">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-foreground-secondary">音频文件</p>
              <p class="text-2xl font-bold text-green-500">{{ audioFiles.length }}</p>
            </div>
            <div class="w-12 h-12 bg-green-500/20 rounded-lg flex items-center justify-center">
              <i class="fas fa-music text-green-500 text-xl"></i>
            </div>
          </div>
        </div>
      </div>

      <div class="card bg-gradient-to-br from-orange-500/10 to-orange-500/5 border-orange-500/20">
        <div class="card-body">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-foreground-secondary">已绑定商品</p>
              <p class="text-2xl font-bold text-orange-500">{{ boundProducts }}</p>
            </div>
            <div class="w-12 h-12 bg-orange-500/20 rounded-lg flex items-center justify-center">
              <i class="fas fa-shopping-cart text-orange-500 text-xl"></i>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 文件目录设置 -->
    <div class="card">
      <div class="card-body">
        <h2 class="text-xl font-semibold mb-6 flex items-center">
          <i class="fas fa-cog mr-2 text-primary"></i>
          文件目录设置
        </h2>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div class="form-control">
            <label class="label">
              <span class="label-text">视频目录</span>
            </label>
            <div class="flex gap-2">
              <input 
                v-model="videoDirectory"
                type="text" 
                placeholder="选择视频目录"
                class="input input-bordered flex-1"
                readonly
              >
              <button 
                @click="selectVideoDirectory"
                class="btn btn-outline gap-2"
              >
                <i class="fas fa-folder-open"></i>
                浏览
              </button>
            </div>
          </div>

          <div class="form-control">
            <label class="label">
              <span class="label-text">音频目录</span>
            </label>
            <div class="flex gap-2">
              <input 
                v-model="audioDirectory"
                type="text" 
                placeholder="选择音频目录"
                class="input input-bordered flex-1"
                readonly
              >
              <button 
                @click="selectAudioDirectory"
                class="btn btn-outline gap-2"
              >
                <i class="fas fa-folder-open"></i>
                浏览
              </button>
            </div>
          </div>
        </div>

        <div class="mt-6 flex gap-3">
          <button 
            @click="saveDirectories"
            class="btn btn-primary gap-2"
            :disabled="!hasDirectoryChanges"
          >
            <i class="fas fa-save"></i>
            保存设置
          </button>
          <button 
            @click="scanDirectories"
            class="btn btn-info gap-2"
            :disabled="!videoDirectory && !audioDirectory"
          >
            <i class="fas fa-search"></i>
            扫描目录
          </button>
        </div>
      </div>
    </div>

    <!-- 文件列表 -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- 视频文件 -->
      <div class="card">
        <div class="card-body">
          <div class="flex items-center justify-between mb-6">
            <h3 class="text-lg font-semibold flex items-center">
              <i class="fas fa-video mr-2 text-blue-500"></i>
              视频文件
            </h3>
            <div class="flex items-center space-x-2">
              <input 
                v-model="videoSearchQuery"
                type="text"
                placeholder="搜索视频..."
                class="input input-sm input-bordered"
              >
              <select v-model="videoSortBy" class="select select-bordered select-sm">
                <option value="name">按名称</option>
                <option value="size">按大小</option>
                <option value="date">按日期</option>
                <option value="duration">按时长</option>
              </select>
            </div>
          </div>

          <div class="space-y-3 max-h-96 overflow-y-auto">
            <div 
              v-for="file in sortedVideoFiles"
              :key="file.id"
              class="p-4 bg-background-hover rounded-lg hover:bg-background-hover/80 transition-colors cursor-pointer"
              @click="selectFile(file)"
            >
              <div class="flex items-center justify-between">
                <div class="flex items-center space-x-3">
                  <div class="w-10 h-10 bg-blue-500/20 rounded-lg flex items-center justify-center">
                    <i class="fas fa-video text-blue-500"></i>
                  </div>
                  <div class="flex-1 min-w-0">
                    <p class="font-medium truncate">{{ file.name }}</p>
                    <p class="text-sm text-foreground-secondary">
                      {{ formatFileSize(file.size) }} • {{ formatDuration(file.duration) }}
                    </p>
                  </div>
                </div>
                <div class="flex items-center space-x-2">
                  <button 
                    @click.stop="bindProduct(file)"
                    class="btn btn-sm btn-warning gap-1"
                    :class="{ 'btn-success': file.product_bound }"
                  >
                    <i class="fas fa-shopping-cart"></i>
                    {{ file.product_bound ? '已绑定' : '绑定商品' }}
                  </button>
                  <button 
                    @click.stop="deleteFile(file)"
                    class="btn btn-sm btn-error gap-1"
                  >
                    <i class="fas fa-trash"></i>
                  </button>
                </div>
              </div>
            </div>
          </div>

          <!-- 空状态 -->
          <div v-if="sortedVideoFiles.length === 0" class="text-center py-8">
            <i class="fas fa-video text-4xl text-foreground-secondary mb-4"></i>
            <p class="text-foreground-secondary">暂无视频文件</p>
            <button 
              @click="handleUploadFiles"
              class="btn btn-primary mt-4 gap-2"
            >
              <i class="fas fa-upload"></i>
              上传视频文件
            </button>
          </div>
        </div>
      </div>

      <!-- 音频文件 -->
      <div class="card">
        <div class="card-body">
          <div class="flex items-center justify-between mb-6">
            <h3 class="text-lg font-semibold flex items-center">
              <i class="fas fa-music mr-2 text-green-500"></i>
              音频文件
            </h3>
            <div class="flex items-center space-x-2">
              <input 
                v-model="audioSearchQuery"
                type="text"
                placeholder="搜索音频..."
                class="input input-sm input-bordered"
              >
              <select v-model="audioSortBy" class="select select-bordered select-sm">
                <option value="name">按名称</option>
                <option value="size">按大小</option>
                <option value="date">按日期</option>
                <option value="duration">按时长</option>
              </select>
            </div>
          </div>

          <div class="space-y-3 max-h-96 overflow-y-auto">
            <div 
              v-for="file in sortedAudioFiles"
              :key="file.id"
              class="p-4 bg-background-hover rounded-lg hover:bg-background-hover/80 transition-colors cursor-pointer"
              @click="selectFile(file)"
            >
              <div class="flex items-center justify-between">
                <div class="flex items-center space-x-3">
                  <div class="w-10 h-10 bg-green-500/20 rounded-lg flex items-center justify-center">
                    <i class="fas fa-music text-green-500"></i>
                  </div>
                  <div class="flex-1 min-w-0">
                    <p class="font-medium truncate">{{ file.name }}</p>
                    <p class="text-sm text-foreground-secondary">
                      {{ formatFileSize(file.size) }} • {{ formatDuration(file.duration) }}
                    </p>
                  </div>
                </div>
                <div class="flex items-center space-x-2">
                  <button 
                    @click.stop="bindProduct(file)"
                    class="btn btn-sm btn-warning gap-1"
                    :class="{ 'btn-success': file.product_bound }"
                  >
                    <i class="fas fa-shopping-cart"></i>
                    {{ file.product_bound ? '已绑定' : '绑定商品' }}
                  </button>
                  <button 
                    @click.stop="deleteFile(file)"
                    class="btn btn-sm btn-error gap-1"
                  >
                    <i class="fas fa-trash"></i>
                  </button>
                </div>
              </div>
            </div>
          </div>

          <!-- 空状态 -->
          <div v-if="sortedAudioFiles.length === 0" class="text-center py-8">
            <i class="fas fa-music text-4xl text-foreground-secondary mb-4"></i>
            <p class="text-foreground-secondary">暂无音频文件</p>
            <button 
              @click="handleUploadFiles"
              class="btn btn-primary mt-4 gap-2"
            >
              <i class="fas fa-upload"></i>
              上传音频文件
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 商品绑定模态框 -->
    <el-dialog
      v-model="productDialogVisible"
      title="绑定商品信息"
      width="600px"
      :before-close="handleProductDialogClose"
    >
      <el-form :model="productForm" :rules="productRules" ref="productFormRef" label-width="100px">
        <el-form-item label="商品名称" prop="name">
          <el-input v-model="productForm.name" placeholder="输入商品名称"></el-input>
        </el-form-item>
        <el-form-item label="商品描述" prop="description">
          <el-input 
            v-model="productForm.description" 
            type="textarea" 
            placeholder="输入商品描述"
            :rows="3"
          ></el-input>
        </el-form-item>
        <el-form-item label="商品价格" prop="price">
          <el-input-number 
            v-model="productForm.price" 
            :precision="2" 
            :min="0"
            placeholder="输入商品价格"
          ></el-input-number>
        </el-form-item>
        <el-form-item label="商品链接" prop="url">
          <el-input v-model="productForm.url" placeholder="输入商品链接"></el-input>
        </el-form-item>
        <el-form-item label="商品图片" prop="image_url">
          <el-input v-model="productForm.image_url" placeholder="输入商品图片链接"></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="handleProductDialogClose">取消</el-button>
          <el-button type="primary" @click="handleSubmitProduct" :loading="isSubmittingProduct">
            绑定商品
          </el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 文件上传模态框 -->
    <el-dialog
      v-model="uploadDialogVisible"
      title="上传文件"
      width="500px"
      :before-close="handleUploadDialogClose"
    >
      <el-upload
        ref="uploadRef"
        class="upload-demo"
        drag
        :action="uploadAction"
        :headers="uploadHeaders"
        :data="uploadData"
        :multiple="true"
        :accept="acceptFileTypes"
        :before-upload="beforeUpload"
        :on-success="handleUploadSuccess"
        :on-error="handleUploadError"
        :file-list="fileList"
      >
        <i class="el-icon-upload"></i>
        <div class="el-upload__text">将文件拖到此处，或<em>点击上传</em></div>
        <div class="el-upload__tip" slot="tip">
          支持的视频格式：mp4, avi, mov, mkv<br>
          支持的音频格式：mp3, wav, flac, m4a
        </div>
      </el-upload>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useFileStore } from '../stores'

const fileStore = useFileStore()

// 响应式数据
const videoDirectory = ref('')
const audioDirectory = ref('')
const videoSearchQuery = ref('')
const audioSearchQuery = ref('')
const videoSortBy = ref('name')
const audioSortBy = ref('name')
const productDialogVisible = ref(false)
const uploadDialogVisible = ref(false)
const isSubmittingProduct = ref(false)
const isLoading = ref(false)
const selectedFile = ref(null)
const fileList = ref([])

// 商品表单
const productForm = ref({
  name: '',
  description: '',
  price: 0,
  url: '',
  image_url: ''
})

// 商品验证规则
const productRules = {
  name: [
    { required: true, message: '请输入商品名称', trigger: 'blur' },
    { min: 2, max: 100, message: '商品名称长度在 2 到 100 个字符', trigger: 'blur' }
  ],
  description: [
    { max: 500, message: '商品描述最多 500 个字符', trigger: 'blur' }
  ],
  price: [
    { required: true, message: '请输入商品价格', trigger: 'blur' },
    { type: 'number', min: 0, message: '价格必须大于等于 0', trigger: 'blur' }
  ],
  url: [
    { required: true, message: '请输入商品链接', trigger: 'blur' },
    { type: 'url', message: '请输入有效的URL地址', trigger: 'blur' }
  ]
}

// 计算属性
const videoFiles = computed(() => fileStore.videoFiles)
const audioFiles = computed(() => fileStore.audioFiles)
const totalFiles = computed(() => videoFiles.value.length + audioFiles.value.length)
const boundProducts = computed(() => 
  [...videoFiles.value, ...audioFiles.value].filter(file => file.product_bound).length
)

const hasDirectoryChanges = computed(() => {
  return videoDirectory.value !== fileStore.videoDirectory || 
         audioDirectory.value !== fileStore.audioDirectory
})

const sortedVideoFiles = computed(() => {
  let files = [...videoFiles.value]
  
  // 搜索过滤
  if (videoSearchQuery.value) {
    const query = videoSearchQuery.value.toLowerCase()
    files = files.filter(file => file.name.toLowerCase().includes(query))
  }
  
  // 排序
  return files.sort((a, b) => {
    switch (videoSortBy.value) {
      case 'size':
        return b.size - a.size
      case 'date':
        return new Date(b.created_at) - new Date(a.created_at)
      case 'duration':
        return (b.duration || 0) - (a.duration || 0)
      default:
        return a.name.localeCompare(b.name)
    }
  })
})

const sortedAudioFiles = computed(() => {
  let files = [...audioFiles.value]
  
  // 搜索过滤
  if (audioSearchQuery.value) {
    const query = audioSearchQuery.value.toLowerCase()
    files = files.filter(file => file.name.toLowerCase().includes(query))
  }
  
  // 排序
  return files.sort((a, b) => {
    switch (audioSortBy.value) {
      case 'size':
        return b.size - a.size
      case 'date':
        return new Date(b.created_at) - new Date(a.created_at)
      case 'duration':
        return (b.duration || 0) - (a.duration || 0)
      default:
        return a.name.localeCompare(b.name)
    }
  })
})

const uploadAction = computed(() => '/api/files/upload')
const uploadHeaders = computed(() => ({
  'Authorization': `Bearer ${localStorage.getItem('token')}`
}))
const uploadData = computed(() => ({
  type: 'media'
}))
const acceptFileTypes = computed(() => 
  '.mp4,.avi,.mov,.mkv,.mp3,.wav,.flac,.m4a'
)

// 生命周期
onMounted(async () => {
  await loadInitialData()
})

// 方法
const loadInitialData = async () => {
  try {
    isLoading.value = true
    await Promise.all([
      fileStore.fetchFiles(),
      fileStore.fetchDirectories()
    ])
    
    // 设置目录路径
    videoDirectory.value = fileStore.videoDirectory || ''
    audioDirectory.value = fileStore.audioDirectory || ''
  } catch (error) {
    console.error('加载初始数据失败:', error)
    ElMessage.error('加载数据失败')
  } finally {
    isLoading.value = false
  }
}

const refreshFiles = async () => {
  await loadInitialData()
}

const selectVideoDirectory = async () => {
  try {
    // 调用后端API选择目录
    const result = await fileStore.selectDirectory('video')
    if (result.success && result.data?.path) {
      videoDirectory.value = result.data.path
    }
  } catch (error) {
    console.error('选择视频目录失败:', error)
    ElMessage.error('选择目录失败')
  }
}

const selectAudioDirectory = async () => {
  try {
    // 调用后端API选择目录
    const result = await fileStore.selectDirectory('audio')
    if (result.success && result.data?.path) {
      audioDirectory.value = result.data.path
    }
  } catch (error) {
    console.error('选择音频目录失败:', error)
    ElMessage.error('选择目录失败')
  }
}

const saveDirectories = async () => {
  try {
    const result = await fileStore.updateDirectories({
      video_directory: videoDirectory.value,
      audio_directory: audioDirectory.value
    })
    
    if (result.success) {
      ElMessage.success('目录设置保存成功')
    } else {
      ElMessage.error(result.message || '保存失败')
    }
  } catch (error) {
    console.error('保存目录设置失败:', error)
    ElMessage.error('保存失败')
  }
}

const scanDirectories = async () => {
  try {
    isLoading.value = true
    const result = await fileStore.scanDirectories()
    if (result.success) {
      ElMessage.success('目录扫描完成')
      await refreshFiles()
    } else {
      ElMessage.error(result.message || '扫描失败')
    }
  } catch (error) {
    console.error('扫描目录失败:', error)
    ElMessage.error('扫描失败')
  } finally {
    isLoading.value = false
  }
}

const selectFile = (file) => {
  selectedFile.value = file
}

const bindProduct = (file) => {
  selectedFile.value = file
  
  // 如果文件已有商品信息，填充表单
  if (file.product_info) {
    productForm.value = {
      name: file.product_info.name || '',
      description: file.product_info.description || '',
      price: file.product_info.price || 0,
      url: file.product_info.url || '',
      image_url: file.product_info.image_url || ''
    }
  } else {
    productForm.value = {
      name: '',
      description: '',
      price: 0,
      url: '',
      image_url: ''
    }
  }
  
  productDialogVisible.value = true
}

const deleteFile = async (file) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除文件 "${file.name}" 吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    const result = await fileStore.deleteFile(file.id)
    if (result.success) {
      ElMessage.success('删除成功')
      await refreshFiles()
    } else {
      ElMessage.error(result.message || '删除失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除文件失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

const handleUploadFiles = () => {
  uploadDialogVisible.value = true
  fileList.value = []
}

const beforeUpload = (file) => {
  const isValidType = [
    'video/mp4', 'video/avi', 'video/quicktime', 'video/x-msvideo', 'video/x-matroska',
    'audio/mpeg', 'audio/wav', 'audio/flac', 'audio/mp4'
  ].includes(file.type)
  
  const isValidSize = file.size / 1024 / 1024 < 500 // 500MB限制
  
  if (!isValidType) {
    ElMessage.error('不支持的文件格式')
    return false
  }
  
  if (!isValidSize) {
    ElMessage.error('文件大小不能超过500MB')
    return false
  }
  
  return true
}

const handleUploadSuccess = (response, file) => {
  ElMessage.success(`文件 "${file.name}" 上传成功`)
}

const handleUploadError = (error, file) => {
  console.error('文件上传失败:', error)
  ElMessage.error(`文件 "${file.name}" 上传失败`)
}

const handleSubmitProduct = async () => {
  if (!selectedFile.value) return
  
  try {
    isSubmittingProduct.value = true
    
    const result = await fileStore.bindProduct(selectedFile.value.id, productForm.value)
    if (result.success) {
      ElMessage.success('商品绑定成功')
      productDialogVisible.value = false
      await refreshFiles()
    } else {
      ElMessage.error(result.message || '商品绑定失败')
    }
  } catch (error) {
    console.error('商品绑定失败:', error)
    ElMessage.error('商品绑定失败')
  } finally {
    isSubmittingProduct.value = false
  }
}

const handleProductDialogClose = () => {
  productDialogVisible.value = false
  selectedFile.value = null
}

const handleUploadDialogClose = () => {
  uploadDialogVisible.value = false
  fileList.value = []
  // 刷新文件列表
  refreshFiles()
}

// 工具函数
const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

const formatDuration = (seconds) => {
  if (!seconds || seconds === 0) return '未知时长'
  
  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  const secs = Math.floor(seconds % 60)
  
  if (hours > 0) {
    return `${hours}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
  } else {
    return `${minutes}:${secs.toString().padStart(2, '0')}`
  }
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

.btn-warning {
  @apply bg-warning text-white hover:bg-yellow-600 focus:ring-yellow-500;
}

.btn-error {
  @apply bg-error text-white hover:bg-red-600 focus:ring-red-500;
}

.btn-outline {
  @apply border border-border text-foreground hover:bg-background-hover focus:ring-primary;
}

.btn-success {
  @apply bg-success text-white hover:bg-green-600 focus:ring-green-500;
}

/* 渐变背景 */
.bg-gradient-to-br {
  background-image: linear-gradient(to bottom right, var(--tw-gradient-stops));
}

.from-purple-500\\/10 {
  --tw-gradient-from: hsl(271 76% 53% / 0.1);
  --tw-gradient-to: hsl(271 76% 53% / 0);
  --tw-gradient-stops: var(--tw-gradient-from), var(--tw-gradient-to);
}

.to-purple-500\\/5 {
  --tw-gradient-to: hsl(271 76% 53% / 0.05);
}

.border-purple-500\\/20 {
  border-color: hsl(271 76% 53% / 0.2);
}
</style>