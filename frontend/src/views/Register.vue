<template>
  <div class="min-h-screen bg-gradient-to-br from-background to-surface flex items-center justify-center px-4">
    <div class="w-full max-w-md">
      <!-- Logo和标题 -->
      <div class="text-center mb-8">
        <div class="w-20 h-20 bg-gradient-to-br from-primary to-primary-hover rounded-2xl flex items-center justify-center mx-auto mb-4 shadow-lg">
          <i class="fab fa-tiktok text-white text-3xl"></i>
        </div>
        <h1 class="text-3xl font-bold text-foreground mb-2">TikTok直播助手</h1>
        <p class="text-foreground-secondary">创建新账号</p>
      </div>

      <!-- 注册表单 -->
      <div class="card bg-surface border border-border shadow-xl">
        <div class="card-body">
          <h2 class="card-title text-2xl mb-6">用户注册</h2>
          
          <form @submit.prevent="handleRegister" class="space-y-4">
            <div class="form-control">
              <label class="label">
                <span class="label-text">用户名</span>
              </label>
              <input 
                v-model="registerForm.username"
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
                <span class="label-text">邮箱</span>
              </label>
              <input 
                v-model="registerForm.email"
                type="email" 
                placeholder="请输入邮箱地址"
                class="input input-bordered w-full"
                :class="{ 'input-error': errors.email }"
                required
              />
              <label v-if="errors.email" class="label">
                <span class="label-text-alt text-error">{{ errors.email }}</span>
              </label>
            </div>

            <div class="form-control">
              <label class="label">
                <span class="label-text">密码</span>
              </label>
              <input 
                v-model="registerForm.password"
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
              <label class="label">
                <span class="label-text">确认密码</span>
              </label>
              <input 
                v-model="registerForm.password_confirmation"
                type="password" 
                placeholder="请再次输入密码"
                class="input input-bordered w-full"
                :class="{ 'input-error': errors.password_confirmation }"
                required
              />
              <label v-if="errors.password_confirmation" class="label">
                <span class="label-text-alt text-error">{{ errors.password_confirmation }}</span>
              </label>
            </div>

            <div class="form-control">
              <label class="label cursor-pointer">
                <span class="label-text">我同意用户协议</span> 
                <input 
                  v-model="registerForm.agree_terms"
                  type="checkbox" 
                  class="checkbox checkbox-primary"
                />
              </label>
              <label v-if="errors.agree_terms" class="label">
                <span class="label-text-alt text-error">{{ errors.agree_terms }}</span>
              </label>
            </div>

            <div class="form-control mt-6">
              <button 
                type="submit" 
                class="btn btn-primary w-full gap-2"
                :disabled="isLoading"
              >
                <i v-if="!isLoading" class="fas fa-user-plus"></i>
                <span v-if="isLoading" class="loading loading-spinner loading-sm"></span>
                {{ isLoading ? '注册中...' : '注册' }}
              </button>
            </div>
          </form>

          <!-- 登录链接 -->
          <div class="text-center mt-6">
            <p class="text-sm text-foreground-secondary">
              已有账号？
              <router-link to="/login" class="link link-primary">
                立即登录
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
const registerForm = reactive({
  username: '',
  email: '',
  password: '',
  password_confirmation: '',
  agree_terms: false
})

const errors = reactive({
  username: '',
  email: '',
  password: '',
  password_confirmation: '',
  agree_terms: ''
})

const isLoading = ref(false)

// 方法
const validateForm = () => {
  let isValid = true
  
  // 重置错误
  errors.username = ''
  errors.email = ''
  errors.password = ''
  errors.password_confirmation = ''
  errors.agree_terms = ''

  // 验证用户名
  if (!registerForm.username.trim()) {
    errors.username = '请输入用户名'
    isValid = false
  } else if (registerForm.username.length < 3) {
    errors.username = '用户名至少需要3个字符'
    isValid = false
  } else if (registerForm.username.length > 20) {
    errors.username = '用户名不能超过20个字符'
    isValid = false
  }

  // 验证邮箱
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  if (!registerForm.email.trim()) {
    errors.email = '请输入邮箱地址'
    isValid = false
  } else if (!emailRegex.test(registerForm.email)) {
    errors.email = '请输入有效的邮箱地址'
    isValid = false
  }

  // 验证密码
  if (!registerForm.password) {
    errors.password = '请输入密码'
    isValid = false
  } else if (registerForm.password.length < 6) {
    errors.password = '密码至少需要6个字符'
    isValid = false
  } else if (registerForm.password.length > 50) {
    errors.password = '密码不能超过50个字符'
    isValid = false
  }

  // 验证确认密码
  if (!registerForm.password_confirmation) {
    errors.password_confirmation = '请确认密码'
    isValid = false
  } else if (registerForm.password !== registerForm.password_confirmation) {
    errors.password_confirmation = '两次输入的密码不一致'
    isValid = false
  }

  // 验证用户协议
  if (!registerForm.agree_terms) {
    errors.agree_terms = '请同意用户协议'
    isValid = false
  }

  return isValid
}

const handleRegister = async () => {
  if (!validateForm()) {
    return
  }

  isLoading.value = true

  try {
    await userStore.register(registerForm)
    
    ElMessage.success('注册成功！正在跳转到登录页面...')
    
    // 跳转到登录页面
    setTimeout(() => {
      router.push('/login')
    }, 1500)
    
  } catch (error) {
    console.error('注册失败:', error)
    
    if (error.response?.status === 422) {
      // 验证错误
      const validationErrors = error.response.data.errors
      if (validationErrors.username) {
        errors.username = validationErrors.username[0]
      }
      if (validationErrors.email) {
        errors.email = validationErrors.email[0]
      }
      if (validationErrors.password) {
        errors.password = validationErrors.password[0]
      }
    } else if (error.response?.status === 409) {
      // 用户名或邮箱已存在
      if (error.response.data.error.includes('username')) {
        errors.username = '该用户名已被使用'
      }
      if (error.response.data.error.includes('email')) {
        errors.email = '该邮箱已被注册'
      }
    } else {
      ElMessage.error('注册失败，请稍后重试')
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