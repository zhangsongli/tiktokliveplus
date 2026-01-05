import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '../views/Dashboard.vue'
import AccountManagement from '../views/AccountManagement.vue'
import FileManagement from '../views/FileManagement.vue'
import StreamingControl from '../views/StreamingControl.vue'
import SystemLogs from '../views/SystemLogs.vue'
import Settings from '../views/Settings.vue'

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: Dashboard,
    meta: { title: '控制台' }
  },
  {
    path: '/accounts',
    name: 'AccountManagement',
    component: AccountManagement,
    meta: { title: '账号管理' }
  },
  {
    path: '/files',
    name: 'FileManagement',
    component: FileManagement,
    meta: { title: '文件管理' }
  },
  {
    path: '/streaming',
    name: 'StreamingControl',
    component: StreamingControl,
    meta: { title: '推流控制' }
  },
  {
    path: '/logs',
    name: 'SystemLogs',
    component: SystemLogs,
    meta: { title: '系统日志' }
  },
  {
    path: '/settings',
    name: 'Settings',
    component: Settings,
    meta: { title: '系统设置' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  // 设置页面标题
  document.title = to.meta.title ? `${to.meta.title} - TikTok直播助手` : 'TikTok直播助手'
  next()
})

export default router