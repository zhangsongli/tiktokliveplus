<template>
  <div class="flex items-center space-x-2">
    <div 
      class="w-3 h-3 rounded-full transition-all duration-300"
      :class="indicatorClass"
    ></div>
    <span class="text-sm font-medium" :class="textClass">
      {{ statusText }}
    </span>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  status: {
    type: String,
    default: 'offline',
    validator: (value) => ['offline', 'online', 'streaming', 'error', 'warning'].includes(value)
  },
  showText: {
    type: Boolean,
    default: true
  },
  pulse: {
    type: Boolean,
    default: false
  }
})

const statusConfig = {
  offline: {
    text: '离线',
    color: 'bg-error',
    textColor: 'text-error'
  },
  online: {
    text: '在线',
    color: 'bg-success',
    textColor: 'text-success'
  },
  streaming: {
    text: '推流中',
    color: 'bg-success',
    textColor: 'text-success'
  },
  error: {
    text: '错误',
    color: 'bg-error',
    textColor: 'text-error'
  },
  warning: {
    text: '警告',
    color: 'bg-warning',
    textColor: 'text-warning'
  }
}

const indicatorClass = computed(() => {
  const config = statusConfig[props.status]
  return [
    config.color,
    {
      'animate-pulse': props.pulse || props.status === 'streaming'
    }
  ]
})

const textClass = computed(() => {
  const config = statusConfig[props.status]
  return config.textColor
})

const statusText = computed(() => {
  const config = statusConfig[props.status]
  return config.text
})
</script>

<style scoped>
/* 状态指示器动画 */
.animate-pulse {
  animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}
</style>