<template>
  <div class="space-y-6">
    <!-- 页面标题 -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-3xl font-bold text-foreground">账号管理</h1>
        <p class="text-foreground-secondary mt-1">管理你的TikTok账号绑定和登录状态</p>
      </div>
      <div class="flex items-center space-x-4">
        <button 
          @click="handleAddAccount"
          class="btn btn-primary gap-2"
        >
          <i class="fas fa-plus"></i>
          添加账号
        </button>
        <button 
          @click="refreshAccounts"
          class="btn btn-outline gap-2"
          :disabled="isLoading"
        >
          <i class="fas fa-sync-alt" :class="{ 'animate-spin': isLoading }"></i>
          刷新
        </button>
      </div>
    </div>

    <!-- 账号统计卡片 -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
      <div class="card bg-gradient-to-br from-primary/10 to-primary/5 border-primary/20">
        <div class="card-body">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-foreground-secondary">总账号数</p>
              <p class="text-2xl font-bold text-primary">{{ accounts.length }}</p>
            </div>
            <div class="w-12 h-12 bg-primary/20 rounded-lg flex items-center justify-center">
              <i class="fab fa-tiktok text-primary text-xl"></i>
            </div>
          </div>
        </div>
      </div>

      <div class="card bg-gradient-to-br from-success/10 to-success/5 border-success/20">
        <div class="card-body">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-foreground-secondary">已登录</p>
              <p class="text-2xl font-bold text-success">{{ loggedInAccounts.length }}</p>
            </div>
            <div class="w-12 h-12 bg-success/20 rounded-lg flex items-center justify-center">
              <i class="fas fa-check-circle text-success text-xl"></i>
            </div>
          </div>
        </div>
      </div>

      <div class="card bg-gradient-to-br from-warning/10 to-warning/5 border-warning/20">
        <div class="card-body">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-foreground-secondary">活跃中</p>
              <p class="text-2xl font-bold text-warning">{{ activeAccounts.length }}</p>
            </div>
            <div class="w-12 h-12 bg-warning/20 rounded-lg flex items-center justify-center">
              <i class="fas fa-broadcast-tower text-warning text-xl"></i>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 账号列表 -->
    <div class="card">
      <div class="card-body">
        <div class="flex items-center justify-between mb-6">
          <h2 class="text-xl font-semibold flex items-center">
            <i class="fab fa-tiktok mr-2 text-primary"></i>
            账号列表
          </h2>
          <div class="flex items-center space-x-4">
            <input 
              v-model="searchQuery"
              type="text"
              placeholder="搜索账号..."
              class="input input-bordered input-sm"
            >
            <select v-model="statusFilter" class="select select-bordered select-sm">
              <option value="">全部状态</option>
              <option value="active">活跃</option>
              <option value="inactive">非活跃</option>
              <option value="error">错误</option>
            </select>
          </div>
        </div>

        <!-- 账号表格 -->
        <div class="overflow-x-auto">
          <table class="table table-zebra w-full">
            <thead>
              <tr>
                <th>账号信息</th>
                <th>登录状态</th>
                <th>推流状态</th>
                <th>绑定时间</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="account in filteredAccounts" :key="account.id">
                <td>
                  <div class="flex items-center space-x-3">
                    <div class="avatar">
                      <div class="w-12 h-12 rounded-full">
                        <img :src="account.avatar || '/placeholder-avatar.png'" :alt="account.username" />
                      </div>
                    </div>
                    <div>
                      <div class="font-bold">{{ account.username }}</div>
                      <div class="text-sm opacity-50">{{ account.nickname }}</div>
                    </div>
                  </div>
                </td>
                <td>
                  <div class="flex items-center space-x-2">
                    <div class="w-2 h-2 rounded-full" :class="getLoginStatusColor(account)"></div>
                    <span>{{ getLoginStatusText(account) }}</span>
                  </div>
                </td>
                <td>
                  <div class="flex items-center space-x-2">
                    <div class="w-2 h-2 rounded-full" :class="getStreamStatusColor(account)"></div>
                    <span>{{ getStreamStatusText(account) }}</span>
                  </div>
                </td>
                <td>{{ formatDate(account.created_at) }}</td>
                <td>
                  <div class="flex space-x-2">
                    <button 
                      @click="handleLogin(account)"
                      class="btn btn-sm btn-success"
                      :disabled="account.is_logged_in"
                    >
                      <i class="fas fa-sign-in-alt"></i>
                    </button>
                    <button 
                      @click="handleEdit(account)"
                      class="btn btn-sm btn-info"
                    >
                      <i class="fas fa-edit"></i>
                    </button>
                    <button 
                      @click="handleDelete(account)"
                      class="btn btn-sm btn-error"
                    >
                      <i class="fas fa-trash"></i>
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- 空状态 -->
        <div v-if="filteredAccounts.length === 0" class="text-center py-12">
          <i class="fas fa-user-slash text-4xl text-foreground-secondary mb-4"></i>
          <p class="text-foreground-secondary">暂无账号数据</p>
          <button 
            @click="handleAddAccount"
            class="btn btn-primary mt-4 gap-2"
          >
            <i class="fas fa-plus"></i>
            添加第一个账号
          </button>
        </div>
      </div>
    </div>

    <!-- 添加/编辑账号模态框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="editingAccount ? '编辑账号' : '添加账号'"
      width="500px"
      :before-close="handleDialogClose"
    >
      <el-form :model="accountForm" :rules="accountRules" ref="accountFormRef" label-width="80px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="accountForm.username" placeholder="输入TikTok用户名"></el-input>
        </el-form-item>
        <el-form-item label="昵称" prop="nickname">
          <el-input v-model="accountForm.nickname" placeholder="输入显示昵称"></el-input>
        </el-form-item>
        <el-form-item label="设备ID" prop="device_id">
          <el-input v-model="accountForm.device_id" placeholder="从手机TikTok获取DID"></el-input>
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input 
            v-model="accountForm.description" 
            type="textarea" 
            placeholder="输入账号描述"
            :rows="3"
          ></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="handleDialogClose">取消</el-button>
          <el-button type="primary" @click="handleSubmitAccount" :loading="isSubmitting">
            {{ editingAccount ? '更新' : '添加' }}
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAccountStore } from '../stores'

const accountStore = useAccountStore()

// 响应式数据
const searchQuery = ref('')
const statusFilter = ref('')
const dialogVisible = ref(false)
const editingAccount = ref(null)
const isSubmitting = ref(false)
const isLoading = ref(false)

// 表单数据
const accountForm = ref({
  username: '',
  nickname: '',
  device_id: '',
  description: ''
})

// 表单验证规则
const accountRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 2, max: 50, message: '用户名长度在 2 到 50 个字符', trigger: 'blur' }
  ],
  nickname: [
    { required: true, message: '请输入昵称', trigger: 'blur' },
    { min: 2, max: 100, message: '昵称长度在 2 到 100 个字符', trigger: 'blur' }
  ],
  device_id: [
    { required: true, message: '请输入设备ID', trigger: 'blur' }
  ]
}

// 计算属性
const accounts = computed(() => accountStore.accounts)

const loggedInAccounts = computed(() => 
  accounts.value.filter(account => account.is_logged_in)
)

const activeAccounts = computed(() => 
  accounts.value.filter(account => account.is_active)
)

const filteredAccounts = computed(() => {
  let filtered = accounts.value

  // 搜索过滤
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    filtered = filtered.filter(account => 
      account.username.toLowerCase().includes(query) ||
      account.nickname.toLowerCase().includes(query)
    )
  }

  // 状态过滤
  if (statusFilter.value) {
    filtered = filtered.filter(account => {
      switch (statusFilter.value) {
        case 'active':
          return account.is_active
        case 'inactive':
          return !account.is_active
        case 'error':
          return account.status === 'error'
        default:
          return true
      }
    })
  }

  return filtered
})

// 生命周期
onMounted(async () => {
  await loadAccounts()
})

// 方法
const loadAccounts = async () => {
  try {
    isLoading.value = true
    await accountStore.fetchAccounts()
  } catch (error) {
    console.error('加载账号失败:', error)
    ElMessage.error('加载账号失败')
  } finally {
    isLoading.value = false
  }
}

const refreshAccounts = async () => {
  await loadAccounts()
}

const handleAddAccount = () => {
  editingAccount.value = null
  accountForm.value = {
    username: '',
    nickname: '',
    device_id: '',
    description: ''
  }
  dialogVisible.value = true
}

const handleEdit = (account) => {
  editingAccount.value = account
  accountForm.value = {
    username: account.username,
    nickname: account.nickname,
    device_id: account.device_id,
    description: account.description || ''
  }
  dialogVisible.value = true
}

const handleDelete = async (account) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除账号 "${account.username}" 吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    const result = await accountStore.deleteAccount(account.id)
    if (result.success) {
      ElMessage.success('删除成功')
      await loadAccounts()
    } else {
      ElMessage.error(result.message || '删除失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除账号失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

const handleLogin = async (account) => {
  try {
    const result = await accountStore.loginAccount(account.id)
    if (result.success) {
      ElMessage.success('登录成功')
      await loadAccounts()
    } else {
      ElMessage.error(result.message || '登录失败')
    }
  } catch (error) {
    console.error('登录失败:', error)
    ElMessage.error('登录失败')
  }
}

const handleSubmitAccount = async () => {
  try {
    isSubmitting.value = true
    
    let result
    if (editingAccount.value) {
      result = await accountStore.updateAccount(editingAccount.value.id, accountForm.value)
    } else {
      result = await accountStore.createAccount(accountForm.value)
    }

    if (result.success) {
      ElMessage.success(editingAccount.value ? '更新成功' : '添加成功')
      dialogVisible.value = false
      await loadAccounts()
    } else {
      ElMessage.error(result.message || (editingAccount.value ? '更新失败' : '添加失败'))
    }
  } catch (error) {
    console.error('提交账号失败:', error)
    ElMessage.error(editingAccount.value ? '更新失败' : '添加失败')
  } finally {
    isSubmitting.value = false
  }
}

const handleDialogClose = () => {
  dialogVisible.value = false
  editingAccount.value = null
}

// 工具函数
const getLoginStatusColor = (account) => {
  return account.is_logged_in ? 'bg-success' : 'bg-error'
}

const getLoginStatusText = (account) => {
  return account.is_logged_in ? '已登录' : '未登录'
}

const getStreamStatusColor = (account) => {
  if (account.is_streaming) return 'bg-warning'
  if (account.is_active) return 'bg-success'
  return 'bg-gray-500'
}

const getStreamStatusText = (account) => {
  if (account.is_streaming) return '推流中'
  if (account.is_active) return '活跃'
  return '离线'
}

const formatDate = (dateString) => {
  if (!dateString) return '-'
  return new Date(dateString).toLocaleString('zh-CN')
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

/* 表格样式增强 */
.table {
  @apply w-full;
}

.table th {
  @apply bg-background-hover text-foreground font-medium;
}

.table td {
  @apply text-foreground;
}

.table-zebra tbody tr:nth-child(even) {
  @apply bg-background-hover/50;
}

.table-zebra tbody tr:hover {
  @apply bg-background-hover;
}

/* 表单控件样式 */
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