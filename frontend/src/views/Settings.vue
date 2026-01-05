<template>
  <div class="p-6">
    <div class="mb-6">
      <h1 class="text-2xl font-bold text-gray-900">系统设置</h1>
      <p class="text-gray-600">配置系统参数和偏好设置</p>
    </div>

    <div class="bg-white rounded-lg shadow">
      <div class="p-6">
        <h2 class="text-lg font-semibold mb-4">基本设置</h2>
        
        <div class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">
              系统语言
            </label>
            <select class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500">
              <option value="zh-CN">简体中文</option>
              <option value="en-US">English</option>
            </select>
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">
              主题模式
            </label>
            <select class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500">
              <option value="light">浅色模式</option>
              <option value="dark">深色模式</option>
              <option value="auto">自动模式</option>
            </select>
          </div>

          <div>
            <label class="flex items-center">
              <input type="checkbox" class="mr-2" checked>
              <span class="text-sm font-medium text-gray-700">启用自动更新</span>
            </label>
          </div>

          <div>
            <label class="flex items-center">
              <input type="checkbox" class="mr-2" checked>
              <span class="text-sm font-medium text-gray-700">启用通知提醒</span>
            </label>
          </div>
        </div>

        <div class="mt-6 pt-6 border-t">
          <h3 class="text-lg font-semibold mb-4">高级设置</h3>
          
          <div class="space-y-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">
                API请求超时时间 (秒)
              </label>
              <input type="number" value="30" class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500">
            </div>

            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">
                最大并发推流数
              </label>
              <input type="number" value="5" class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500">
            </div>
          </div>
        </div>

        <div class="mt-6 pt-6 border-t">
          <button class="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500">
            保存设置
          </button>
          <button class="ml-3 bg-gray-300 text-gray-700 px-4 py-2 rounded-md hover:bg-gray-400 focus:outline-none focus:ring-2 focus:ring-gray-500">
            重置默认
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Settings',
  data() {
    return {
      settings: {
        language: 'zh-CN',
        theme: 'light',
        autoUpdate: true,
        notifications: true,
        apiTimeout: 30,
        maxStreams: 5
      }
    }
  },
  methods: {
    saveSettings() {
      // 保存设置逻辑
      console.log('保存设置:', this.settings)
    },
    resetSettings() {
      // 重置默认设置
      console.log('重置默认设置')
    }
  }
}
</script>