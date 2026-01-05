<template>
  <div id="app" class="min-h-screen bg-background text-foreground">
    <!-- 导航栏 -->
    <nav class="bg-surface border-b border-border sticky top-0 z-50">
      <div class="container mx-auto px-4">
        <div class="flex items-center justify-between h-16">
          <!-- Logo和标题 -->
          <div class="flex items-center space-x-4">
            <div class="w-10 h-10 bg-primary rounded-lg flex items-center justify-center">
              <i class="fab fa-tiktok text-primary-foreground text-lg"></i>
            </div>
            <div>
              <h1 class="text-xl font-bold">TikTok直播助手</h1>
              <p class="text-xs text-foreground-secondary">专业直播推流工具</p>
            </div>
          </div>

          <!-- 桌面导航菜单 -->
          <div class="hidden md:flex items-center space-x-6">
            <router-link 
              v-for="item in navItems" 
              :key="item.path"
              :to="item.path"
              class="flex items-center space-x-2 px-3 py-2 rounded-lg transition-colors hover:bg-background-hover"
              :class="{ 'bg-primary text-primary-foreground': $route.path === item.path }"
            >
              <i :class="item.icon"></i>
              <span>{{ item.name }}</span>
            </router-link>
          </div>

          <!-- 用户菜单 -->
          <div class="flex items-center space-x-4">
            <!-- 系统状态 -->
            <div class="hidden sm:flex items-center space-x-2">
              <div class="w-2 h-2 rounded-full" :class="statusColor"></div>
              <span class="text-sm">{{ systemStatus }}</span>
            </div>

            <!-- 用户菜单 -->
            <el-dropdown trigger="click">
              <div class="flex items-center space-x-2 cursor-pointer hover:bg-background-hover px-3 py-2 rounded-lg transition-colors">
                <div class="w-8 h-8 bg-primary rounded-full flex items-center justify-center">
                  <i class="fas fa-user text-primary-foreground text-sm"></i>
                </div>
                <span class="hidden sm:block text-sm">{{ userName }}</span>
                <i class="fas fa-chevron-down text-xs"></i>
              </div>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item @click="$router.push('/profile')">
                    <i class="fas fa-user mr-2"></i>个人资料
                  </el-dropdown-item>
                  <el-dropdown-item @click="$router.push('/settings')">
                    <i class="fas fa-cog mr-2"></i>系统设置
                  </el-dropdown-item>
                  <el-dropdown-item divided @click="handleLogout">
                    <i class="fas fa-sign-out-alt mr-2"></i>退出登录
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>

            <!-- 移动端菜单按钮 -->
            <button 
              @click="toggleMobileMenu"
              class="md:hidden p-2 rounded-lg hover:bg-background-hover transition-colors"
            >
              <i class="fas fa-bars text-lg"></i>
            </button>
          </div>
        </div>
      </div>

      <!-- 移动端导航菜单 -->
      <transition name="slide-down">
        <div v-if="isMobileMenuOpen" class="md:hidden bg-surface border-t border-border">
          <div class="container mx-auto px-4 py-4">
            <div class="space-y-2">
              <router-link 
                v-for="item in navItems" 
                :key="item.path"
                :to="item.path"
                @click="closeMobileMenu"
                class="flex items-center space-x-3 p-3 rounded-lg transition-colors hover:bg-background-hover"
                :class="{ 'bg-primary text-primary-foreground': $route.path === item.path }"
              >
                <i :class="item.icon" class="w-5 text-center"></i>
                <span>{{ item.name }}</span>
              </router-link>
            </div>
            
            <!-- 移动端系统状态 -->
            <div class="mt-4 pt-4 border-t border-border">
              <div class="flex items-center space-x-2 p-3">
                <div class="w-2 h-2 rounded-full" :class="statusColor"></div>
                <span class="text-sm">{{ systemStatus }}</span>
              </div>
            </div>
          </div>
        </div>
      </transition>
    </nav>

    <!-- 主要内容区域 -->
    <main class="container mx-auto px-4 py-6">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>

    <!-- 底部信息 -->
    <footer class="bg-surface border-t border-border mt-12">
      <div class="container mx-auto px-4 py-6">
        <div class="text-center text-foreground-secondary text-sm">
          <p>© 2024 TikTok直播助手 - 专业直播推流工具</p>
          <p class="mt-1">版本 {{ appVersion }} | 技术支持: support@tiktok-assistant.com</p>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore, useSystemStore } from './stores'

const router = useRouter()
const userStore = useUserStore()
const systemStore = useSystemStore()

// 移动端菜单状态
const isMobileMenuOpen = ref(false)

// 触摸手势支持
let touchStartX = 0
let touchEndX = 0

// 移动端菜单控制
const toggleMobileMenu = () => {
  isMobileMenuOpen.value = !isMobileMenuOpen.value
}

const closeMobileMenu = () => {
  isMobileMenuOpen.value = false
}

// 触摸手势处理
const handleTouchStart = (e) => {
  touchStartX = e.changedTouches[0].screenX
}

const handleTouchEnd = (e) => {
  touchEndX = e.changedTouches[0].screenX
  handleSwipeGesture()
}

const handleSwipeGesture = () => {
  const swipeThreshold = 50
  const diff = touchStartX - touchEndX
  
  // 右滑打开菜单
  if (diff < -swipeThreshold && touchStartX < 50) {
    isMobileMenuOpen.value = true
  }
  // 左滑关闭菜单
  else if (diff > swipeThreshold && isMobileMenuOpen.value) {
    isMobileMenuOpen.value = false
  }
}

// 点击外部关闭菜单
const handleClickOutside = (e) => {
  if (isMobileMenuOpen.value && !e.target.closest('nav')) {
    isMobileMenuOpen.value = false
  }
}

// 路由变化时关闭菜单
router.afterEach(() => {
  closeMobileMenu()
})

// 生命周期管理
onMounted(() => {
  document.addEventListener('touchstart', handleTouchStart)
  document.addEventListener('touchend', handleTouchEnd)
  document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  document.removeEventListener('touchstart', handleTouchStart)
  document.removeEventListener('touchend', handleTouchEnd)
  document.removeEventListener('click', handleClickOutside)
})

// 导航菜单项
const navItems = [
  { name: '控制台', path: '/', icon: 'fas fa-tachometer-alt' },
  { name: '账号管理', path: '/accounts', icon: 'fab fa-tiktok' },
  { name: '文件管理', path: '/files', icon: 'fas fa-folder-open' },
  { name: '推流控制', path: '/streaming', icon: 'fas fa-broadcast-tower' },
  { name: '系统日志', path: '/logs', icon: 'fas fa-terminal' }
]

// 计算属性
const userName = computed(() => userStore.user?.username || '用户')
const systemStatus = computed(() => {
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

const appVersion = computed(() => 'v1.0.0')

// 方法
const handleLogout = async () => {
  try {
    await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    userStore.logout()
    ElMessage.success('退出登录成功')
    router.push('/login')
  } catch (error) {
    // 用户取消操作
  }
}
</script>

<style scoped>
/* 路由切换动画 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* 移动端菜单动画 */
.slide-down-enter-active,
.slide-down-leave-active {
  transition: all 0.3s ease;
  transform-origin: top;
}

.slide-down-enter-from,
.slide-down-leave-to {
  opacity: 0;
  transform: scaleY(0);
}

/* 移动端菜单样式 */
@media (max-width: 767px) {
  .mobile-menu-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
    z-index: 40;
  }
}

/* 触摸优化 */
@media (hover: none) and (pointer: coarse) {
  .btn:hover {
    transform: none;
  }
  
  .btn:active {
    transform: scale(0.98);
  }
}

/* 自定义滚动条 */
::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

::-webkit-scrollbar-track {
  background: transparent;
}

::-webkit-scrollbar-thumb {
  background: hsl(var(--foreground-secondary) / 0.3);
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: hsl(var(--foreground-secondary) / 0.5);
}

/* 移动端优化 */
@media (max-width: 640px) {
  .container {
    padding-left: 1rem;
    padding-right: 1rem;
  }
}

/* 防止移动端菜单打开时页面滚动 */
body.mobile-menu-open {
  overflow: hidden;
  position: fixed;
  width: 100%;
}
</style>