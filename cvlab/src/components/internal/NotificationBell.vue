<template>
  <div class="notification-bell" v-click-outside="closeDropdown">
    <el-badge :value="unreadCount" :hidden="unreadCount === 0" :max="99" class="bell-badge">
      <el-button 
        class="bell-button" 
        :class="{ 'has-unread': unreadCount > 0 }"
        @click="toggleDropdown"
        circle
      >
        <el-icon :size="20"><Bell /></el-icon>
      </el-button>
    </el-badge>

    <transition name="dropdown-fade">
      <div v-if="dropdownVisible" class="notification-dropdown">
        <div class="dropdown-header">
          <span class="header-title">{{ t('notifications.title') }}</span>
          <el-button 
            v-if="unreadCount > 0"
            type="primary" 
            link 
            size="small"
            @click="handleMarkAllRead"
            :loading="markingAllRead"
          >
            {{ t('notifications.markAllRead') }}
          </el-button>
        </div>

        <div class="dropdown-content">
          <div v-if="loading" class="loading-state">
            <el-icon class="is-loading"><Loading /></el-icon>
            <span>{{ t('common.loading') }}</span>
          </div>

          <div v-else-if="notifications.length === 0" class="empty-state">
            <el-icon :size="40"><BellFilled /></el-icon>
            <span>{{ t('notifications.empty') }}</span>
          </div>

          <div v-else class="notification-list">
            <div 
              v-for="notification in notifications" 
              :key="notification.id"
              class="notification-item"
              :class="{ 'unread': !notification.is_read }"
              @click="handleNotificationClick(notification)"
            >
              <div class="notification-icon">
                <el-icon :size="16">
                  <component :is="getNotificationIcon(notification.notification_type)" />
                </el-icon>
              </div>
              <div class="notification-content">
                <p class="notification-message">{{ getNotificationMessage(notification) }}</p>
                <span class="notification-time">{{ formatTime(notification.created_at) }}</span>
              </div>
              <div v-if="!notification.is_read" class="unread-dot"></div>
            </div>
          </div>
        </div>

        <div class="dropdown-footer">
          <router-link to="/community/notifications" @click="closeDropdown">
            {{ t('notifications.viewAll') }}
          </router-link>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import { Bell, BellFilled, Loading, ChatDotRound, Star, Document, Warning } from '@element-plus/icons-vue'
import { getNotifications, getUnreadCount, markAllAsRead } from '@/services/notifications'
import { openNotification } from '@/utils/notificationNavigation'
import websocketService from '@/services/websocket'
import { useAuthStore } from '@/store/auth'

const { t } = useI18n()
const router = useRouter()
const authStore = useAuthStore()

// 状态
const dropdownVisible = ref(false)
const loading = ref(false)
const markingAllRead = ref(false)
const notifications = ref([])
const unreadCount = ref(0)

// 自定义指令：点击外部关闭
const vClickOutside = {
  mounted(el, binding) {
    el._clickOutside = (event) => {
      if (!(el === event.target || el.contains(event.target))) {
        binding.value()
      }
    }
    document.addEventListener('click', el._clickOutside)
  },
  unmounted(el) {
    document.removeEventListener('click', el._clickOutside)
  }
}

// 获取通知图标
const getNotificationIcon = (type) => {
  const iconMap = {
    'comment': ChatDotRound,
    'reply': ChatDotRound,
    'mention': Star,
    'announcement': Warning,
    'like': Star,
    'favorite': Star,
    'system': Warning
  }
  return iconMap[type] || Bell
}

// 获取通知消息（优先使用 message，回退到 content）
const getNotificationMessage = (notification) => {
  return notification.message || notification.content || '新通知'
}

// 格式化时间
const formatTime = (dateStr) => {
  const date = new Date(dateStr)
  const now = new Date()
  const diff = now - date
  
  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)
  
  if (minutes < 1) return t('time.justNow')
  if (minutes < 60) return t('time.minutesAgo', { n: minutes })
  if (hours < 24) return t('time.hoursAgo', { n: hours })
  if (days < 7) return t('time.daysAgo', { n: days })
  
  return date.toLocaleDateString()
}

// 切换下拉菜单
const toggleDropdown = () => {
  dropdownVisible.value = !dropdownVisible.value
  if (dropdownVisible.value) {
    fetchNotifications()
  }
}

// 关闭下拉菜单
const closeDropdown = () => {
  dropdownVisible.value = false
}

// 获取通知列表
let listRequest = 0
const fetchNotifications = async () => {
  const request = ++listRequest
  loading.value = true
  try {
    const response = await getNotifications({ page: 1, pageSize: 10 })
    if (request === listRequest) notifications.value = response.results || []
  } catch (error) {
  } finally {
    if (request === listRequest) loading.value = false
  }
}

// 获取未读数量
let countRequest = 0
const fetchUnreadCount = async () => {
  const request = ++countRequest
  try {
    const response = await getUnreadCount()
    if (request === countRequest) unreadCount.value = response.count || 0
  } catch (error) {
  }
}

// 处理通知点击
const handleNotificationClick = (notification) => {
  closeDropdown()
  return openNotification(router, notification)
}

// 标记全部已读
const handleMarkAllRead = async () => {
  markingAllRead.value = true
  try {
    await markAllAsRead()
    notifications.value.forEach(n => n.is_read = true)
    unreadCount.value = 0
    window.dispatchEvent(new CustomEvent('notification-read'))
    ElMessage.success(t('notifications.markedAllRead'))
  } catch (error) {
    ElMessage.error(t('notifications.markAllReadFailed'))
  } finally {
    markingAllRead.value = false
  }
}

// WebSocket 消息处理
const handleWebSocketMessage = (data) => {
  if (data.type === 'notification') {
    // 多人点赞会更新同一条通知，未读数以服务端为准。
    fetchUnreadCount()
    if (dropdownVisible.value) fetchNotifications()

    // 触发自定义事件，供 App.vue 显示弹窗
    window.dispatchEvent(new CustomEvent('new-notification', { 
      detail: data.notification 
    }))
  }
}

// 监听通知已读事件
const handleNotificationRead = () => {
  fetchUnreadCount()
  if (dropdownVisible.value) fetchNotifications()
}

// 临时断线时保留未读数，切换账号后清空上一位用户的通知。
watch(() => authStore.user?.id, userId => {
  ++countRequest
  ++listRequest
  loading.value = false
  closeDropdown()
  notifications.value = []
  unreadCount.value = 0
  if (userId) fetchUnreadCount()
})

// WebSocket 连接状态处理
let unsubscribeMessage = null
let unsubscribeConnection = null

onMounted(() => {
  // 获取初始未读数量
  fetchUnreadCount()
  
  // 订阅 WebSocket 消息
  unsubscribeMessage = websocketService.onMessage(handleWebSocketMessage)
  unsubscribeConnection = websocketService.onConnection(connected => {
    if (connected) {
      fetchUnreadCount()
      if (dropdownVisible.value) fetchNotifications()
    }
  })
  
  // 监听通知已读事件
  window.addEventListener('notification-read', handleNotificationRead)
})

onUnmounted(() => {
  // 取消订阅
  unsubscribeConnection?.()
  if (unsubscribeMessage) {
    unsubscribeMessage()
  }
  
  // 移除事件监听
  window.removeEventListener('notification-read', handleNotificationRead)
})

// 暴露方法供外部调用
defineExpose({
  fetchUnreadCount,
  fetchNotifications
})
</script>


<style lang="scss" scoped>
.notification-bell {
  position: relative;
  display: inline-flex;
  align-items: center;
}

.bell-badge {
  :deep(.el-badge__content) {
    font-size: 10px;
    height: 16px;
    line-height: 16px;
    padding: 0 5px;
  }
}

.bell-button {
  background: transparent;
  border: none;
  color: var(--text-color, #333);
  transition: all 0.3s ease;
  
  &:hover {
    background: rgba(30, 58, 138, 0.1);
    color: var(--primary-color, #1e3a8a);
  }
  
  &.has-unread {
    animation: bell-shake 0.5s ease-in-out;
  }
}

@keyframes bell-shake {
  0%, 100% { transform: rotate(0); }
  25% { transform: rotate(10deg); }
  50% { transform: rotate(-10deg); }
  75% { transform: rotate(5deg); }
}

.notification-dropdown {
  position: absolute;
  top: calc(100% + 10px);
  right: 0;
  width: 360px;
  max-height: 480px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
  z-index: 1000;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.dropdown-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #eee;
  
  .header-title {
    font-size: 16px;
    font-weight: 600;
    color: #333;
  }
}

.dropdown-content {
  flex: 1;
  overflow-y: auto;
  max-height: 360px;
}

.loading-state,
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
  color: #999;
  gap: 12px;
  
  .el-icon {
    color: #ddd;
  }
}

.notification-list {
  padding: 8px 0;
}

.notification-item {
  display: flex;
  align-items: flex-start;
  padding: 12px 20px;
  cursor: pointer;
  transition: background-color 0.2s ease;
  position: relative;
  
  &:hover {
    background-color: #f5f7fa;
  }
  
  &.unread {
    background-color: rgba(30, 58, 138, 0.04);
    
    &:hover {
      background-color: rgba(30, 58, 138, 0.08);
    }
  }
}

.notification-icon {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: linear-gradient(135deg, #1e3a8a, #3b82f6);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-right: 12px;
  
  .el-icon {
    color: #fff;
  }
}

.notification-content {
  flex: 1;
  min-width: 0;
}

.notification-message {
  margin: 0 0 4px;
  font-size: 14px;
  color: #333;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.notification-time {
  font-size: 12px;
  color: #999;
}

.unread-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #f56c6c;
  flex-shrink: 0;
  margin-left: 8px;
  margin-top: 6px;
}

.dropdown-footer {
  padding: 12px 20px;
  border-top: 1px solid #eee;
  text-align: center;
  
  a {
    color: var(--primary-color, #1e3a8a);
    font-size: 14px;
    text-decoration: none;
    
    &:hover {
      text-decoration: underline;
    }
  }
}

// 下拉动画
.dropdown-fade-enter-active,
.dropdown-fade-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}

.dropdown-fade-enter-from,
.dropdown-fade-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

// 响应式
@media (max-width: 480px) {
  .notification-dropdown {
    width: 320px;
    right: -60px;
  }
}
</style>
