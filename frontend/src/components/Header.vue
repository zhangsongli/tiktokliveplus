<template>
  <header class="bg-surface border-b border-border shadow-sm">
    <div class="container mx-auto px-4 py-4">
      <div class="flex items-center justify-between">
        <!-- Logo和标题 -->
        <div class="flex items-center space-x-4">
          <router-link to="/" class="flex items-center space-x-3 group">
            <div class="w-12 h-12 bg-gradient-to-br from-primary to-primary-hover rounded-xl flex items-center justify-center group-hover:scale-105 transition-transform duration-200">
              <i class="fab fa-tiktok text-white text-xl"></i>
            </div>
            <div>
              <h1 class="text-xl font-bold text-foreground group-hover:text-primary transition-colors">
                TikTok直播助手
              </h1>
              <p class="text-sm text-foreground-secondary">专业直播推流工具</p>
            </div>
          </router-link>
        </div>

        <!-- 导航菜单 -->
        <nav class="hidden md:flex items-center space-x-6">
          <router-link 
            v-for="item in navItems" 
            :key="item.path"
            :to="item.path"
            class="flex items-center space-x-2 px-3 py-2 rounded-lg transition-all duration-200 hover:bg-background-hover"
            :class="{ 'bg-primary/10 text-primary': $route.path === item.path }"
          >
            <i :class="item.icon" class="text-sm"></i>
            <span class="text-sm font-medium">{{ item.name }}</span>
          </router-link>
        </nav>

        <!-- 右侧功能区 -->
        <div class="flex items-center space-x-4">
          <!-- 系统状态 -->
          <div class="hidden lg:flex items-center space-x-3">
            <div class="text-right">
              <p class="text-xs text-foreground-secondary">系统状态</p>
              <p class="text-sm font-semibold" :class="systemStatusClass">
                {{ systemStatusText }}
              </p>
            </div>
            <div class="w-3 h-3 rounded-full" :class="systemStatusIndicator"></div>
          </div>

          <!-- 用户菜单 -->
          <div class="dropdown dropdown-end">
            <label tabindex="0" class="btn btn-ghost btn-circle avatar">
              <div class="w-10 rounded-full bg-gradient-to-br from-primary to-primary-hover flex items-center justify-center">
                <i class="fas fa-user text-white"></i>
              </div>
            </label>
            <ul tabindex="0" class="mt-3 p-2 shadow menu menu-compact dropdown-content bg-surface rounded-box w-52 border border-border">
              <li>
                <a class="justify-between">
                  个人资料
                  <span class="badge">New</span>
                </a>
              </li>
              <li><a>设置</a></li>
              <li><a>帮助</a></li>
              <li class="border-t border-border mt-2 pt-2">
                <a @click="handleLogout" class="text-error">
                  <i class="fas fa-sign-out-alt mr-2"></i>
                  退出登录
                </a>
              </li>
            </ul>
          </div>

          <!-- 移动端菜单按钮 -->
          <button 
            @click="toggleMobileMenu"
            class="md:hidden btn btn-ghost btn-circle"
          >
            <i class="fas fa-bars"></i>
          </button>
        </div>
      </div>

      <!-- 移动端导航菜单 -->
      <div v-if="showMobileMenu" class="md:hidden mt-4 pt-4 border-t border-border">
        <nav class="flex flex-col space-y-2">
          <router-link 
            v-for="item in navItems" 
            :key="item.path"
            :to="item.path"
            class="flex items-center space-x-3 px-3 py-2 rounded-lg transition-all duration-200 hover:bg-background-hover"
            :class="{ 'bg-primary/10 text-primary': $route.path === item.path }"
            @click="showMobileMenu = false"
          >
            <i :class="item.icon"></i>
            <span>{{ item.name }}</span>
          </router-link>
        </nav>
      </div>
    </div>
  </header>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore, useSystemStore } from '../stores'
import { ElMessage } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()
const systemStore = useSystemStore()

// 响应式数据
const showMobileMenu = ref(false)

// 导航菜单项
const navItems = [
  { name: '控制台', path: '/', icon: 'fas fa-tachometer-alt' },
  { name: '账号管理', path: '/accounts', icon: 'fas fa-user-circle' },
  { name: '文件管理', path: '/files', icon: 'fas fa-folder-open' },
  { name: '推流控制', path: '/streaming', icon: 'fas fa-broadcast-tower' },
  { name: '系统日志', path: '/logs', icon: 'fas fa-terminal' }
]

// 计算属性
const systemStatusText = computed(() => {
  switch (systemStore.systemStatus) {
    case 'online':
      return '在线'
    case 'streaming':
      return '推流中'
    case 'error':
      return '错误'
    default:
      return '离线'
  }
})

const systemStatusClass = computed(() => {
  switch (systemStore.systemStatus) {
    case 'online':
    case 'streaming':
      return 'text-success'
    case 'error':
      return 'text-error'
    default:
      return 'text-foreground-secondary'
  }
})

const systemStatusIndicator = computed(() => {
  switch (systemStore.systemStatus) {
    case 'online':
    case 'streaming':
      return 'bg-success animate-pulse'
    case 'error':
      return 'bg-error'
    default:
      return 'bg-foreground-secondary'
  }
})

// 生命周期
onMounted(() => {
  // 初始化系统状态
  systemStore.updateStatus()
})

// 方法
const toggleMobileMenu = () => {
  showMobileMenu.value = !showMobileMenu.value
}

const handleLogout = async () => {
  try {
    await userStore.logout()
    ElMessage.success('退出登录成功')
    router.push('/login')
  } catch (error) {
    console.error('退出登录失败:', error)
    ElMessage.error('退出登录失败')
  }
}
</script>

<style scoped>
/* 导航链接样式 */
.router-link-active {
  @apply bg-primary/10 text-primary;
}

.router-link-active:hover {
  @apply bg-primary/20;
}

/* 下拉菜单样式 */
.dropdown-content {
  @apply shadow-lg;
}

/* 头像样式 */
.avatar {
  @apply cursor-pointer;
}

.avatar:hover {
  @apply scale-105;
}

/* 移动端菜单动画 */
.mobile-menu-enter-active,
.mobile-menu-leave-active {
  transition: all 0.3s ease;
}

.mobile-menu-enter-from,
.mobile-menu-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}
</style>