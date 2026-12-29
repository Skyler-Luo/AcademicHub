<template>
  <div id="app">
    <app-header />
    <main class="main-content">
      <router-view :key="contentPages.includes($route.name) ? $route.path + $i18n.locale : $route.path" />
    </main>

    <!-- 浮动按钮组 -->
    <div class="floating-buttons-wrapper">
      <back-to-top :aria-label="$t('common.backToTop')" :visibility-height="100" :animation-time="500" bg-color="#1a56db" />
      <back-to-home :aria-label="$t('nav.home')" :visibility-height="0" :only-non-home="true" home-path="/" bg-color="#4f46e5" />
    </div>

    <app-footer />

    <!-- 实时通知弹窗 -->
    <transition name="notification-toast">
      <NotificationToast v-if="showNotificationToast" :message="latestNotification?.message || latestNotification?.content"
                         @open="handleToastClick" @close="closeToast" />
    </transition>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, computed, defineAsyncComponent } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import websocketService from '@/services/websocket'
import { openNotification } from '@/utils/notificationNavigation'
import { useAuthStore } from '@/store/auth'

const AppHeader = defineAsyncComponent(() => import(/* webpackChunkName: "layout" */ '@/components/layout/AppHeader.vue'))
const AppFooter = defineAsyncComponent(() => import(/* webpackChunkName: "layout" */ '@/components/layout/AppFooter.vue'))
const BackToTop = defineAsyncComponent(() => import(/* webpackChunkName: "layout" */ '@/components/BackToTop.vue'))
const BackToHome = defineAsyncComponent(() => import(/* webpackChunkName: "layout" */ '@/components/BackToHome.vue'))
const NotificationToast = defineAsyncComponent(() => import('@/components/internal/NotificationToast.vue'))

const contentPages = ['home', 'about', 'team', 'research', 'news']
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

// 关闭仅收起弹窗，主动打开才标记已读。
const handleToastClick = () => {
  const notification = latestNotification.value
  closeToast()
  return openNotification(router, notification)
}

// 登录令牌变化或离开社区时关闭旧连接，防止跨会话接收通知。
watch(
  () => isInternalCommunity.value && authStore.isAuthenticated && authStore.token,
  token => {
    websocketService.disconnect()
    closeToast()
    latestNotification.value = null
    if (token) websocketService.connect()
  },
  { immediate: true }
)

onMounted(async () => {
  window.addEventListener('new-notification', handleNewNotification)
  // 受保护路由和登录页由导航守卫验证，公开页面在渲染后恢复会话。
  await router.isReady()
  if (!isInternalCommunity.value && !['login', 'register'].includes(route.name) && !authStore.isAuthenticated) {
    await authStore.checkAuth()
  }
})

onUnmounted(() => {
  window.removeEventListener('new-notification', handleNewNotification)
  websocketService.disconnect()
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

// 层级低于弹窗。小屏上在页脚前保留独立的操作区，不遮挡分页与表单。
.floating-buttons-wrapper {
  position: fixed;
  right: 30px;
  bottom: 100px;
  z-index: 900;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

@media (max-width: 768px) {
  .floating-buttons-wrapper {
    position: relative;
    inset: auto;
    flex-direction: row;
    justify-content: flex-end;
    padding: 0 20px 20px;
  }
}
</style>
