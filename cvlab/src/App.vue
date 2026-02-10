<template>
  <div id="app">
    <app-header />
    <main class="main-content">
      <router-view />
    </main>
    <app-footer />

    <!-- 浮动按钮组 -->
    <div class="floating-buttons-wrapper">
      <back-to-top :visibility-height="100" :animation-time="500" bg-color="#1a56db" />
      <back-to-home :visibility-height="0" :only-non-home="true" home-path="/" bg-color="#4f46e5" />
    </div>

    <!-- 实时通知弹窗 -->
    <transition name="notification-toast">
      <div 
        v-if="showNotificationToast" 
        class="notification-toast"
        @click="handleToastClick"
      >
        <div class="toast-icon">
          <el-icon :size="20"><Bell /></el-icon>
        </div>
        <div class="toast-content">
          <span class="toast-title">{{ t('notifications.newNotification') }}</span>
          <p class="toast-message">{{ latestNotification?.message }}</p>
        </div>
        <el-button class="toast-close" link @click.stop="closeToast">
          <el-icon><Close /></el-icon>
        </el-button>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { Bell, Close } from '@element-plus/icons-vue'
import AppHeader from '@/components/layout/AppHeader.vue'
import AppFooter from '@/components/layout/AppFooter.vue'
import BackToTop from '@/components/BackToTop.vue'
import BackToHome from '@/components/BackToHome.vue'
// FloatingButtons 组件暂时不使用，直接用内联样式
import websocketService from '@/services/websocket'
import { useAuthStore } from '@/store/auth'
import '@/assets/styles/global.scss'

const { t } = useI18n()
const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

// 通知弹窗状态
const showNotificationToast = ref(false)
const latestNotification = ref(null)
let toastTimer = null

// 判断是否在内部社区页面
const isInternalCommunity = computed(() => {
  return route.path.startsWith('/community')
})

// 处理新通知事件
const handleNewNotification = (event) => {
  const notification = event.detail
  latestNotification.value = notification
  showNotificationToast.value = true
  
  // 5秒后自动关闭
  if (toastTimer) {
    clearTimeout(toastTimer)
  }
  toastTimer = setTimeout(() => {
    showNotificationToast.value = false
  }, 5000)
}

// 关闭弹窗
const closeToast = () => {
  showNotificationToast.value = false
  if (toastTimer) {
    clearTimeout(toastTimer)
  }
}

// 点击弹窗跳转
const handleToastClick = () => {
  closeToast()
  
  if (latestNotification.value) {
    const notification = latestNotification.value
    if (notification.related_article) {
      router.push(`/community/articles/${notification.related_article}`)
    } else {
      router.push('/community/notifications')
    }
  }
}

// WebSocket 连接管理
const initWebSocket = () => {
  // 检查是否已经连接
  if (websocketService.isConnected()) {
    return
  }

  if (authStore.isAuthenticated && authStore.token && isInternalCommunity.value) {
    websocketService.connect()
  }
}

const disconnectWebSocket = () => {
  websocketService.stopReconnecting() // 先停止重连
  websocketService.disconnect()
}

// 监听认证状态变化
watch(
  () => [authStore.isAuthenticated, authStore.token],
  ([isAuthenticated, token], [prevAuth, prevToken]) => {
    // 只有在认证状态真正改变时才处理
    if (isAuthenticated !== prevAuth || (!!token) !== (!!prevToken)) {
      if (isAuthenticated && token && isInternalCommunity.value) {
        initWebSocket()
      } else {
        disconnectWebSocket()
      }
    }
  }
)

// 监听路由变化
watch(
  () => route.path,
  (newPath, oldPath) => {
    const isInternal = newPath.startsWith('/community')
    const wasInternal = oldPath?.startsWith('/community')

    // 只有在内部/外部状态真正改变时才处理
    if (isInternal !== wasInternal) {
      if (isInternal && authStore.isAuthenticated && authStore.token) {
        initWebSocket()
      } else if (!isInternal) {
        disconnectWebSocket()
      }
    }
  }
)

onMounted(async () => {
  // 监听新通知事件
  window.addEventListener('new-notification', handleNewNotification)

  // 等待认证状态检查完成
  try {
    const isAuthenticated = await authStore.checkAuth()
    // 如果认证成功且在内部社区页面，初始化 WebSocket
    if (isAuthenticated && authStore.token && isInternalCommunity.value) {
      // 延迟一点时间确保所有状态都已更新
      setTimeout(() => {
        initWebSocket()
      }, 100)
    }
  } catch (error) {}
})

onUnmounted(() => {
  window.removeEventListener('new-notification', handleNewNotification)
  disconnectWebSocket()
  if (toastTimer) {
    clearTimeout(toastTimer)
  }
})
</script>

<style lang="scss">
#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.main-content {
  flex: 1;
  padding-top: 70px;
}

// 通知弹窗样式
.notification-toast {
  position: fixed;
  top: 90px;
  right: 20px;
  width: 360px;
  padding: 16px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
  display: flex;
  align-items: flex-start;
  gap: 12px;
  cursor: pointer;
  z-index: 2000;
  transition: all 0.3s ease;
  
  &:hover {
    box-shadow: 0 6px 24px rgba(0, 0, 0, 0.2);
    transform: translateY(-2px);
  }
}

.toast-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #1e3a8a, #3b82f6);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  
  .el-icon {
    color: #fff;
  }
}

.toast-content {
  flex: 1;
  min-width: 0;
}

.toast-title {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  display: block;
  margin-bottom: 4px;
}

.toast-message {
  margin: 0;
  font-size: 13px;
  color: #666;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.toast-close {
  flex-shrink: 0;
  color: #999;
  
  &:hover {
    color: #333;
  }
}

// 弹窗动画
.notification-toast-enter-active,
.notification-toast-leave-active {
  transition: all 0.3s ease;
}

.notification-toast-enter-from {
  opacity: 0;
  transform: translateX(100%);
}

.notification-toast-leave-to {
  opacity: 0;
  transform: translateX(100%);
}

// 响应式
@media (max-width: 480px) {
  .notification-toast {
    width: calc(100% - 40px);
    right: 20px;
    left: 20px;
  }
}

// 悬浮按钮容器
.floating-buttons-wrapper {
  position: fixed !important;
  right: 30px !important;
  bottom: 100px !important;
  z-index: 99999 !important;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

@media (max-width: 768px) {
  .floating-buttons-wrapper {
    right: 20px !important;
    bottom: 80px !important;
  }
}
</style>
