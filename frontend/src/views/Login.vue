<template>
  <div class="min-h-screen bg-gradient-to-br from-background to-surface flex items-center justify-center px-4">
    <div class="w-full max-w-md">
      <!-- Logo和标题 -->
      <div class="text-center mb-8">
        <div class="w-20 h-20 bg-gradient-to-br from-primary to-primary-hover rounded-2xl flex items-center justify-center mx-auto mb-4 shadow-lg">
          <i class="fab fa-tiktok text-white text-3xl"></i>
        </div>
        <h1 class="text-3xl font-bold text-foreground mb-2">TikTok直播助手</h1>
        <p class="text-foreground-secondary">专业直播推流工具</p>
      </div>

      <!-- 登录表单 -->
      <div class="card bg-surface border border-border shadow-xl">
        <div class="card-body">
          <h2 class="card-title text-2xl mb-6">用户登录</h2>
          
          <form @submit.prevent="handleLogin" class="space-y-4">
            <div class="form-control">
              <label class="label">
                <span class="label-text">用户名</span>
              </label>
              <input 
                v-model="loginForm.username"
                type="text" 
                placeholder="请输入用户名"
                class="input input-bordered w-full"
                :class="{ 'input-error': errors.username }"
                required
              />
              <label v-if="errors.username" class="label">
                <span class="label-text-alt text-error">{{ errors.username }}</span>
              </label>
            </div>

            <div class="form-control">
              <label class="label">
                <span class="label-text">密码</span>
              </label>
              <input 
                v-model="loginForm.password"
                type="password" 
                placeholder="请输入密码"
                class="input input-bordered w-full"
                :class="{ 'input-error': errors.password }"
                required
              />
              <label v-if="errors.password" class="label">
                <span class="label-text-alt text-error">{{ errors.password }}</span>
              </label>
            </div>

            <div class="form-control">
              <label class="label cursor-pointer">
                <span class="label-text">记住我</span> 
                <input 
                  v-model="loginForm.remember"
                  type="checkbox" 
                  class="checkbox checkbox-primary"
                />
              </label>
            </div>

            <div class="form-control mt-6">
              <button 
                type="submit" 
                class="btn btn-primary w-full gap-2"
                :disabled="isLoading"
              >
                <i v-if="!isLoading" class="fas fa-sign-in-alt"></i>
                <span v-if="isLoading" class="loading loading-spinner loading-sm"></span>
                {{ isLoading ? '登录中...' : '登录' }}
              </button>
            </div>
          </form>

          <!-- 注册链接 -->
          <div class="text-center mt-6">
            <p class="text-sm text-foreground-secondary">
              还没有账号？
              <router-link to="/register" class="link link-primary">
                立即注册
              </router-link>
            </p>
          </div>
        </div>
      </div>

      <!-- 底部信息 -->
      <div class="text-center mt-8">
        <p class="text-sm text-foreground-secondary">
          © 2024 TikTok直播助手 - 专业直播推流工具
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores'
import { ElMessage } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()

// 响应式数据
const loginForm = reactive({
  username: '',
  password: '',
  remember: false
})

const errors = reactive({
  username: '',
  password: ''
})

const isLoading = ref(false)

// 方法
const validateForm = () => {
  let isValid = true
  
  // 重置错误
  errors.username = ''
  errors.password = ''

  // 验证用户名
  if (!loginForm.username.trim()) {
    errors.username = '请输入用户名'
    isValid = false
  } else if (loginForm.username.length < 3) {
    errors.username = '用户名至少需要3个字符'
    isValid = false
  }

  // 验证密码
  if (!loginForm.password) {
    errors.password = '请输入密码'
    isValid = false
  } else if (loginForm.password.length < 6) {
    errors.password = '密码至少需要6个字符'
    isValid = false
  }

  return isValid
}

const handleLogin = async () => {
  if (!validateForm()) {
    return
  }

  isLoading.value = true

  try {
    await userStore.login(loginForm)
    
    ElMessage.success('登录成功！')
    
    // 跳转到首页
    router.push('/')
    
  } catch (error) {
    console.error('登录失败:', error)
    
    if (error.response?.status === 401) {
      ElMessage.error('用户名或密码错误')
    } else if (error.response?.status === 422) {
      // 验证错误
      const validationErrors = error.response.data.errors
      if (validationErrors.username) {
        errors.username = validationErrors.username[0]
      }
      if (validationErrors.password) {
        errors.password = validationErrors.password[0]
      }
    } else {
      ElMessage.error('登录失败，请稍后重试')
    }
  } finally {
    isLoading.value = false
  }
}
</script>

<style scoped>
/* 卡片样式增强 */
.card {
  @apply bg-surface border border-border rounded-xl shadow-lg;
}

.card-body {
  @apply p-6;
}

/* 表单样式增强 */
.input-bordered {
  @apply border-border focus:border-primary focus:ring-1 focus:ring-primary/20;
}

.input-error {
  @apply border-error focus:border-error focus:ring-error/20;
}

/* 按钮样式增强 */
.btn-primary {
  @apply bg-gradient-to-r from-primary to-primary-hover border-0 shadow-lg hover:shadow-xl transition-all duration-200;
}

.btn-primary:disabled {
  @apply opacity-50 cursor-not-allowed;
}

/* 链接样式 */
.link-primary {
  @apply text-primary hover:text-primary-hover font-medium;
}

/* 复选框样式 */
.checkbox-primary {
  @apply border-border checked:bg-primary checked:border-primary;
}
</style>