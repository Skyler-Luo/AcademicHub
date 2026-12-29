<template>
  <div class="notifications-view">
    <header class="section-header">
      <div class="container">
        <div class="header-top">
          <el-button text @click="goBack" class="back-btn">
            <el-icon>
              <ArrowLeft />
            </el-icon>
            {{ t('profile.title') }}
          </el-button>
        </div>
        <div class="header-main">
          <div class="header-text">
            <h1>{{ t('notifications.title') }}</h1>
            <p>{{ t('notifications.description') }}</p>
          </div>
          <div class="header-actions" v-if="notifications.length > 0 || isAdmin">
            <el-button v-if="isAdmin" type="warning" @click="openAnnouncementDialog" class="announcement-btn">
              <el-icon>
                <Promotion />
              </el-icon>
              发布公告
            </el-button>
            <el-button v-if="notifications.length > 0" type="primary" @click="markAllRead" :loading="markingAll">
              <el-icon>
                <Check />
              </el-icon>
              {{ t('notifications.markAllRead') }}
            </el-button>
          </div>
        </div>
      </div>
    </header>

    <section class="notifications-content">
      <div class="container">
        <!-- 加载状态 - 骨架屏 -->
        <div v-if="loading" class="loading-container">
          <div class="skeleton-notification" v-for="i in 5" :key="i">
            <div class="skeleton-icon shimmer"></div>
            <div class="skeleton-content">
              <div class="skeleton-title shimmer"></div>
              <div class="skeleton-text shimmer"></div>
              <div class="skeleton-time shimmer"></div>
            </div>
          </div>
        </div>

        <!-- 空状态 -->
        <div v-else-if="notifications.length === 0" class="empty-state">
          <div class="empty-icon">
            <el-icon :size="60">
              <Bell />
            </el-icon>
          </div>
          <h3>{{ t('notifications.emptyState.title') }}</h3>
          <p>{{ t('notifications.emptyState.description') }}</p>
        </div>

        <!-- 通知列表 -->
        <div v-else class="notifications-list">
          <div v-for="notification in notifications" :key="notification.id" class="notification-item"
            :class="{ unread: !notification.is_read }" @click="showNotificationDetail(notification)">
            <div class="notification-icon">
              <el-icon :size="24" v-if="notification.notification_type === 'comment'">
                <ChatDotRound />
              </el-icon>
              <el-icon :size="24" v-else-if="notification.notification_type === 'reply'">
                <ChatLineRound />
              </el-icon>
              <div v-else-if="notification.notification_type === 'like'" class="notification-like-icon">
                <HandThumbUpIcon :size="24" />
              </div>
              <div v-else-if="notification.notification_type === 'favorite'" class="notification-favorite-icon">
                <Star />
              </div>
              <el-icon :size="24" v-else-if="notification.notification_type === 'system'">
                <Warning />
              </el-icon>
              <el-icon :size="24" v-else>
                <Bell />
              </el-icon>
            </div>
            <div class="notification-content">
              <div class="notification-title" v-if="getNotificationTitle(notification)">
                {{ getNotificationTitle(notification) }}
              </div>
              <div class="notification-message">{{ getNotificationMessage(notification) }}</div>
              <div class="notification-time">{{ formatTime(notification.created_at) }}</div>
            </div>
            <div class="notification-status" v-if="!notification.is_read">
              <span class="unread-dot"></span>
            </div>
          </div>

          <!-- 分页 -->
          <div class="pagination-container">
            <el-pagination :pager-count="5" background layout="prev, pager, next, total" :total="totalNotifications"
              :page-size="pageSize" :current-page="currentPage" @current-change="handlePageChange" />
          </div>
        </div>
      </div>
    </section>

    <!-- 通知详情弹窗 -->
    <el-dialog v-model="detailDialogVisible" :title="null" width="600px" :show-close="false"
      class="notification-detail-dialog" @close="handleDialogClose">
      <div v-if="selectedNotification" class="notification-detail">
        <!-- 简化头部 -->
        <div class="detail-header">
          <div class="notification-info">
            <div class="notification-icon">
              <el-icon v-if="selectedNotification.notification_type === 'comment'">
                <ChatDotRound />
              </el-icon>
              <el-icon v-else-if="selectedNotification.notification_type === 'reply'">
                <ChatLineRound />
              </el-icon>
              <HandThumbUpIcon v-else-if="selectedNotification.notification_type === 'like'" class="like-icon" />
              <el-icon v-else-if="selectedNotification.notification_type === 'favorite'">
                <Star />
              </el-icon>
              <el-icon v-else-if="selectedNotification.notification_type === 'system'">
                <Warning />
              </el-icon>
              <el-icon v-else-if="selectedNotification.notification_type === 'announcement'">
                <Promotion />
              </el-icon>
              <el-icon v-else>
                <Bell />
              </el-icon>
            </div>
            <div class="notification-text">
              <h3>{{ getNotificationTitle(selectedNotification) }}</h3>
              <span class="notification-time">{{ formatFullTime(selectedNotification.created_at) }}</span>
            </div>
          </div>
          <el-button text @click="detailDialogVisible = false" :icon="Close" />
        </div>

        <!-- 通知内容 -->
        <div class="detail-content">
          <p class="message">{{ selectedNotification.content || selectedNotification.message }}</p>

          <!-- 关联内容 -->
          <div v-if="selectedNotification.related_article_title" class="related-item">
            <div class="related-label">
              <el-icon>
                <Document />
              </el-icon>
              <span>相关文章</span>
            </div>
            <div class="related-text">{{ selectedNotification.related_article_title }}</div>
          </div>

          <div v-if="selectedNotification.related_comment_content" class="related-item">
            <div class="related-label">
              <el-icon>
                <ChatDotRound />
              </el-icon>
              <span>评论内容</span>
            </div>
            <div class="related-text">{{ selectedNotification.related_comment_content }}</div>
          </div>
        </div>

        <!-- 操作按钮 -->
        <div class="detail-actions">
          <el-button @click="detailDialogVisible = false">关闭</el-button>
          <el-button type="primary" @click="goToRelatedContent" v-if="selectedNotification?.related_article">
            查看详情
          </el-button>
        </div>
      </div>
    </el-dialog>

    <!-- 发布公告弹窗 -->
    <el-dialog v-model="announcementDialogVisible" title="发布公告通知" width="580px" class="announcement-dialog">
      <el-form :model="announcementForm" label-position="top" class="announcement-form">
        <el-form-item class="content-form-item" label="公告内容" required>
          <el-input v-model="announcementForm.content" type="textarea" :autosize="{ minRows: 6, maxRows: 10 }"
            placeholder="请输入公告内容..." maxlength="500" show-word-limit class="content-textarea" />
          <div class="form-tip">内容将以系统公告的形式推送给目标用户</div>
        </el-form-item>

        <el-form-item class="target-form-item" label="发送对象">
          <el-radio-group v-model="announcementForm.target" class="target-radio-group">
            <el-radio value="all" class="target-radio">
              <div class="radio-content">
                <div class="radio-title">所有用户</div>
                <div class="radio-desc">向系统内所有已注册用户发送该公告</div>
              </div>
            </el-radio>
            <el-radio value="selected" class="target-radio">
              <div class="radio-content">
                <div class="radio-title">选择指定用户</div>
                <div class="radio-desc">仅向你在下方选择的用户列表发送</div>
              </div>
            </el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item v-if="announcementForm.target === 'selected'" label="选择用户" required>
          <el-select v-model="announcementForm.user_ids" multiple filterable remote reserve-keyword
            placeholder="请输入用户名或邮箱搜索" :remote-method="searchUsers" :loading="userListLoading" style="width: 100%"
            :max-collapse-tags="3" collapse-tags-tooltip>
            <el-option v-for="user in userList" :key="user.id"
              :label="`${user.username}${user.email ? ' (' + user.email + ')' : ''}`" :value="user.id" />
          </el-select>
          <div v-if="announcementForm.user_ids.length > 0" style="margin-top: 8px; color: #666; font-size: 12px;">
            已选择 {{ announcementForm.user_ids.length }} 位用户
          </div>
        </el-form-item>
      </el-form>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="announcementDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleCreateAnnouncement" :loading="submittingAnnouncement">
            发布公告
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Bell, Check, ChatDotRound, ChatLineRound, Star, Document, Warning, Promotion, Close } from '@element-plus/icons-vue'
import { HandThumbUpIcon } from '@heroicons/vue/24/outline'
import { getNotifications, markAsRead, markAllAsRead, createAnnouncement } from '@/services/notifications'
import { getUserList } from '@/services/user'
import { notificationTarget } from '@/utils/notificationNavigation'
import { useAuthStore } from '@/store/auth'

const { t } = useI18n()
const router = useRouter()
const authStore = useAuthStore()

// 状态
const loading = ref(false)
const markingAll = ref(false)
const notifications = ref([])
const currentPage = ref(1)
const pageSize = ref(20)
const totalNotifications = ref(0)

// 通知详情弹窗状态
const detailDialogVisible = ref(false)
const selectedNotification = ref(null)

// 发布公告弹窗状态
const announcementDialogVisible = ref(false)
const announcementForm = ref({
  content: '',
  target: 'all',
  user_ids: []
})
const submittingAnnouncement = ref(false)

// 用户选择器状态
const userList = ref([])
const userListLoading = ref(false)
const userSearchKeyword = ref('')

// 判断是否为管理员
const isAdmin = computed(() => {
  return !!authStore.user?.is_staff
})

// 格式化时间
const formatTime = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  const now = new Date()
  const diff = now - date

  // 小于1分钟
  if (diff < 60000) return '刚刚'
  // 小于1小时
  if (diff < 3600000) return `${Math.floor(diff / 60000)} 分钟前`
  // 小于24小时
  if (diff < 86400000) return `${Math.floor(diff / 3600000)} 小时前`
  // 小于7天
  if (diff < 604800000) return `${Math.floor(diff / 86400000)} 天前`
  // 其他
  return date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' })
}

// 格式化完整时间（用于详情弹窗）
const formatFullTime = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 获取通知标题
const getNotificationTitle = (notification) => {
  if (!notification) return ''
  const typeMap = {
    'comment': '新评论',
    'reply': '新回复',
    'mention': '提及了你',
    'announcement': '系统公告',
    'like': '点赞',
    'favorite': '收藏',
    'system': '系统通知'
  }
  return typeMap[notification.notification_type] || '通知'
}

// 获取通知标签类型
const getNotificationTagType = (type) => {
  const tagTypeMap = {
    'comment': 'primary',
    'reply': 'success',
    'mention': 'warning',
    'announcement': 'danger',
    'like': 'success',
    'favorite': 'warning',
    'system': 'info'
  }
  return tagTypeMap[type] || 'info'
}

// 获取通知消息
const getNotificationMessage = (notification) => {
  // 优先使用 message 字段，回退到 content
  let message = notification.message || notification.content || '新通知'

  // 截断过长的消息
  if (message.length > 100) {
    message = message.substring(0, 100) + '...'
  }

  return message
}

// 获取通知列表
let listRequest = 0
const fetchNotifications = async () => {
  const request = ++listRequest
  loading.value = true
  try {
    const response = await getNotifications({
      page: currentPage.value,
      pageSize: pageSize.value
    })
    if (request !== listRequest) return
    notifications.value = response.results
    totalNotifications.value = response.count
  } catch (error) {
    if (request === listRequest) ElMessage.error('获取通知列表失败')
  } finally {
    if (request === listRequest) loading.value = false
  }
}

// 分页变化
const handlePageChange = (page) => {
  currentPage.value = page
  fetchNotifications()
}

// 全部标记已读
const markAllRead = async () => {
  markingAll.value = true
  try {
    await markAllAsRead()
    // 使用 Vue 的响应式更新，创建新数组
    notifications.value = notifications.value.map(n => ({ ...n, is_read: true }))
    ElMessage.success(t('notifications.markAllReadSuccess'))
    // 触发全局事件，通知 NotificationBell 更新未读数量
    window.dispatchEvent(new CustomEvent('notification-read'))
  } catch (error) {
    ElMessage.error(t('notifications.markAllReadFailed'))
  } finally {
    markingAll.value = false
  }
}

// 显示通知详情弹窗（不立即标记为已读）
const showNotificationDetail = (notification) => {
  selectedNotification.value = notification
  detailDialogVisible.value = true
}

// 弹窗关闭时标记为已读
const handleDialogClose = async () => {
  // 用户可能在已读请求返回前打开下一条通知。
  const notification = selectedNotification.value
  if (!notification || notification.is_read) return

  try {
    await markAsRead(notification.id)
    const item = notifications.value.find(n => n.id === notification.id)
    if (item) item.is_read = true
    window.dispatchEvent(new CustomEvent('notification-read'))
  } catch {
    ElMessage.error(t('notifications.markAllReadFailed'))
  }
}

// 跳转到相关内容
const goToRelatedContent = () => {
  const notification = selectedNotification.value
  if (!notification?.related_article) return
  // 已读状态由弹窗关闭回调更新，避免重复写入。
  detailDialogVisible.value = false
  router.push(notificationTarget(notification))
}

// 导航
const goBack = () => router.push('/community/profile')

// 搜索用户
let userRequest = 0
const searchUsers = async (query) => {
  const request = ++userRequest
  if (!query || query.length < 1) {
    userListLoading.value = false
    userList.value = []
    return
  }

  userListLoading.value = true
  try {
    const response = await getUserList({ search: query, page_size: 50 })
    if (request === userRequest) userList.value = response.results || []
  } catch (error) {
    if (request !== userRequest) return
    ElMessage.error('搜索用户失败')
    userList.value = []
  } finally {
    if (request === userRequest) userListLoading.value = false
  }
}

// 打开发布公告弹窗
const openAnnouncementDialog = () => {
  ++userRequest
  userListLoading.value = false
  announcementForm.value = {
    content: '',
    target: 'all',
    user_ids: []
  }
  userList.value = []
  userSearchKeyword.value = ''
  announcementDialogVisible.value = true
}

// 发布公告
const handleCreateAnnouncement = async () => {
  if (submittingAnnouncement.value) return
  if (!announcementForm.value.content.trim()) {
    ElMessage.warning('请输入公告内容')
    return
  }

  if (announcementForm.value.target === 'selected' && announcementForm.value.user_ids.length === 0) {
    ElMessage.warning('请至少选择一个用户')
    return
  }

  submittingAnnouncement.value = true
  try {
    const result = await createAnnouncement(announcementForm.value)
    ElMessage.success(result.message || '公告发布成功')
    announcementDialogVisible.value = false
    // 刷新通知列表
    currentPage.value = 1
    fetchNotifications()
  } catch (error) {
    ElMessage.error(error.response?.data?.error || '发布公告失败')
  } finally {
    submittingAnnouncement.value = false
  }
}

// 初始化
onMounted(() => {
  fetchNotifications()
  window.addEventListener('new-notification', fetchNotifications)
  window.addEventListener('notification-read', fetchNotifications)
})

onUnmounted(() => {
  window.removeEventListener('new-notification', fetchNotifications)
  window.removeEventListener('notification-read', fetchNotifications)
})
</script>

<style lang="scss" scoped>
.notifications-view {
  width: 100%;
}

.section-header {
  background: linear-gradient(120deg, var(--primary-color), var(--secondary-color));
  padding: 50px 0 40px;
  color: white;

  .container {
    text-align: center;
  }

  .header-top {
    margin-bottom: 15px;
    text-align: left;
  }

  .back-btn {
    color: rgba(255, 255, 255, 0.8);
    padding: 0;

    &:hover {
      color: white;
    }
  }

  .header-main {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 16px;
  }

  .header-text {
    text-align: center;

    h1 {
      font-size: 2.2rem;
      margin-bottom: 1rem;
      font-weight: 700;
      text-align: center;
    }

    p {
      font-size: 1.1rem;
      max-width: 800px;
      margin: 0 auto;
      opacity: 0.9;
      text-align: center;
    }
  }

  .header-actions {
    display: flex;
    justify-content: center;
    flex-wrap: wrap;
    gap: 12px;


    .announcement-btn {
      background: linear-gradient(135deg, #ff9900, #ff6a00);
      border: none;
      color: white;

      &:hover {
        opacity: 0.9;
      }
    }
  }
}

.notifications-content {
  padding: 40px 0;

  .loading-container {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  // 骨架屏动画
  @keyframes shimmer {
    0% {
      background-position: -200% 0;
    }

    100% {
      background-position: 200% 0;
    }
  }

  .shimmer {
    background: linear-gradient(90deg, #f0f0f0 25%, #e8e8e8 50%, #f0f0f0 75%);
    background-size: 200% 100%;
    animation: shimmer 1.5s infinite;
    border-radius: 4px;
  }

  .skeleton-notification {
    display: flex;
    gap: 16px;
    padding: 16px 20px;
    background: white;
    border-radius: 12px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);

    .skeleton-icon {
      width: 48px;
      height: 48px;
      border-radius: 50%;
      flex-shrink: 0;
    }

    .skeleton-content {
      flex: 1;
      min-width: 0;
    }

    .skeleton-title {
      height: 18px;
      width: 50%;
      margin-bottom: 8px;
    }

    .skeleton-text {
      height: 14px;
      margin-bottom: 8px;
    }

    .skeleton-time {
      height: 12px;
      width: 60px;
    }
  }

  .empty-state {
    text-align: center;
    padding: 60px 20px;
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);

    .empty-icon {
      color: #ccc;
      margin-bottom: 20px;
    }

    h3 {
      font-size: 1.5rem;
      margin-bottom: 10px;
      color: #333;
    }

    p {
      color: #666;
    }
  }

  .notifications-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .notification-item {
    display: flex;
    gap: 16px;
    padding: 16px 20px;
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
    cursor: pointer;
    transition: all 0.3s;

    &:hover {
      box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
    }

    &.unread {
      background: linear-gradient(to right, rgba(var(--primary-color-rgb, 64, 158, 255), 0.05), white);
      border-left: 3px solid var(--primary-color);
    }

    .notification-icon {
      flex-shrink: 0;
      width: 48px;
      height: 48px;
      border-radius: 50%;
      background: #f5f7fa;
      display: flex;
      align-items: center;
      justify-content: center;
      color: var(--primary-color);
    }

    .notification-like-icon {
      width: 24px;
      height: 24px;
      color: var(--primary-color);

      svg {
        width: 100%;
        height: 100%;
        stroke-width: 2;
      }
    }

    .notification-favorite-icon {
      width: 24px;
      height: 24px;
      color: #ff9900;

      .el-icon {
        font-size: 24px;
      }
    }

    .notification-content {
      flex: 1;
      min-width: 0;

      .notification-title {
        font-size: 15px;
        font-weight: 600;
        color: #333;
        margin-bottom: 4px;
      }

      .notification-message {
        font-size: 14px;
        color: #666;
        line-height: 1.5;
        margin-bottom: 6px;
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
    }

    .notification-status {
      flex-shrink: 0;
      display: flex;
      align-items: center;

      .unread-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: var(--primary-color);
      }
    }
  }

  .pagination-container {
    margin-top: 30px;
    display: flex;
    justify-content: center;
  }
}

// 通知详情弹窗样式
:deep(.notification-detail-dialog) {
  .el-dialog__header {
    display: none;
  }

  .el-dialog__body {
    padding: 0;
  }
}

.notification-detail {
  .detail-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 20px;
    border-bottom: 1px solid #eee;

    .notification-info {
      display: flex;
      align-items: center;
      gap: 12px;
      flex: 1;
    }

    .notification-icon {
      width: 40px;
      height: 40px;
      border-radius: 8px;
      background: #f5f7fa;
      display: flex;
      align-items: center;
      justify-content: center;
      color: var(--primary-color);

      .like-icon {
        width: 20px;
        height: 20px;
        stroke-width: 2;
      }
    }

    .notification-text {
      h3 {
        font-size: 16px;
        font-weight: 600;
        color: #333;
        margin: 0 0 4px 0;
      }

      .notification-time {
        font-size: 13px;
        color: #999;
      }
    }
  }

  .detail-content {
    padding: 20px;

    .message {
      font-size: 15px;
      line-height: 1.6;
      color: #333;
      margin: 0 0 20px 0;
      white-space: pre-wrap;
      word-break: break-word;
    }

    .related-item {
      margin-bottom: 16px;
      padding: 12px;
      background: #f9fafb;
      border-radius: 8px;

      &:last-child {
        margin-bottom: 0;
      }

      .related-label {
        display: flex;
        align-items: center;
        gap: 6px;
        font-size: 12px;
        color: #666;
        margin-bottom: 8px;
        font-weight: 500;

        .el-icon {
          color: var(--primary-color);
        }
      }

      .related-text {
        font-size: 14px;
        color: #333;
        line-height: 1.5;
        word-break: break-word;
      }
    }
  }

  .detail-actions {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    padding: 16px 20px 20px;
    border-top: 1px solid #eee;
  }
}

// 发布公告弹窗样式
:deep(.announcement-dialog) {
  .el-dialog__header {
    padding: 18px 24px;
    border-bottom: 1px solid #eef2f6;
    background: #f8fafc;
  }

  .el-dialog__title {
    font-size: 16px;
    font-weight: 600;
    color: #111827;
  }

  .el-dialog__body {
    padding: 20px 24px;
  }

  .el-dialog__footer {
    padding: 16px 24px;
    border-top: 1px solid #eef2f6;
    background: #f8fafc;
  }

  .announcement-form {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .el-form-item {
    margin-bottom: 0;
  }

  .el-form-item__label {
    font-weight: 600;
    color: #333;
    margin-bottom: 6px;
  }

  .content-form-item {
    .form-tip {
      margin-top: 8px;
      font-size: 12px;
      color: #6b7280;
      padding: 6px 10px;
      border-radius: 6px;
      background: #f3f4f6;
    }
  }

  :deep(.el-textarea__inner) {
    border-radius: 10px;
    background: #ffffff;
    border-color: #e5e7eb;

    &:focus {
      border-color: var(--primary-color);
      box-shadow: 0 0 0 3px rgba(26, 86, 219, 0.12);
    }
  }

  .el-radio-group {
    display: flex;
    flex-direction: row;
    gap: 12px;
    padding: 12px;
    border-radius: 10px;
    border: 1px solid #eef2f6;
    background: #f9fafb;

    .el-radio {
      flex: 1;
      min-width: 0;
      margin: 0;
      display: flex;
      align-items: flex-start;
      height: auto;
      padding: 10px 12px;
      border-radius: 8px;
      background: #ffffff;
      border: 1px solid transparent;

      :deep(.el-radio__input) {
        flex-shrink: 0;
        margin: 0;
        margin-top: 2px;
        padding: 0;
        height: 16px;
        width: 16px;
        display: flex;
        align-items: center;
        justify-content: center;
        position: relative;

        .el-radio__inner {
          width: 16px;
          height: 16px;
          margin: 0;
        }
      }

      :deep(.el-radio__label) {
        padding-left: 8px;
        line-height: 20px;
        word-break: break-word;
        flex: 1;
        margin: 0;
      }
    }
  }

  .target-radio {
    &.is-checked {
      border-color: rgba(26, 86, 219, 0.5);
      background: rgba(26, 86, 219, 0.06);
    }
  }

  .radio-content {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .radio-title {
    font-size: 14px;
    font-weight: 600;
    color: #111827;
  }

  .radio-desc {
    font-size: 12px;
    color: #6b7280;
  }

  .el-select {
    :deep(.el-select__wrapper) {
      border-radius: 10px;
      background: #ffffff;
      border-color: #e5e7eb;
    }

    :deep(.el-select__tags) {
      max-height: 120px;
      overflow-y: auto;
    }
  }
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

@media (max-width: 768px) {
  .section-header {
    .header-main {
      flex-direction: column;
      gap: 20px;
    }

    .header-text h1 {
      font-size: 1.6rem;
    }

    .header-actions {
      width: 100%;
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 12px;

      .el-button {
        width: 100%;
        min-width: 0;
        height: 40px;
        padding: 0 10px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 6px;
        box-sizing: border-box;
        line-height: 1;
        border-radius: 8px;

        .el-icon {
          font-size: 16px;
        }

        span {
          display: inline-flex;
          align-items: center;
          gap: 6px;
          min-width: 0;
          white-space: nowrap;
        }
      }
    }
  }

  .section-header {
    .header-actions {
      .announcement-btn {
        min-width: 0;
      }
    }
  }

  .notification-item {
    .notification-icon {
      width: 40px;
      height: 40px;
    }
  }

  // 通知详情弹窗移动端优化
  :deep(.notification-detail-dialog) {
    .el-dialog {
      width: 95% !important;
      margin: 20px auto !important;
      max-height: 90vh;
      display: flex;
      flex-direction: column;
    }

    .el-dialog__body {
      flex: 1;
      overflow-y: auto;
    }
  }

  .notification-detail {
    .detail-header {
      padding: 20px 16px 16px;

      .header-left {
        gap: 12px;
      }

      .notification-type-icon {
        width: 40px;
        height: 40px;
      }

      .header-info {
        .notification-title {
          font-size: 18px;
        }

        .notification-meta {
          flex-wrap: wrap;
          gap: 6px;

          .el-tag {
            font-size: 11px;
            height: 22px;
          }

          .notification-time {
            font-size: 12px;
          }
        }
      }
    }

    .detail-content {
      padding: 20px 16px;

      .main-message {
        margin-bottom: 20px;

        .message-text {
          font-size: 15px;
        }
      }

      .related-card {
        .card-content {
          padding: 12px;

          .article-title {
            font-size: 14px;
          }

          .comment-text {
            font-size: 13px;
          }
        }
      }
    }

    .detail-actions {
      padding: 16px;
      flex-direction: column;
      gap: 8px;

      .el-button {
        width: 100%;
        min-width: auto;
      }
    }
  }

  // 发布公告弹窗移动端优化
  :deep(.announcement-dialog) {
    .el-dialog {
      width: 95% !important;
      margin: 20px auto !important;
      max-height: 90vh;
      display: flex;
      flex-direction: column;
    }

    .el-dialog__body {
      flex: 1;
      overflow-y: auto;
    }

    .el-radio-group {
      flex-direction: column;
    }
  }

  .dialog-header {
    padding: 20px 16px 16px;

    .header-left {
      gap: 12px;
    }

    .header-icon {
      width: 40px;
      height: 40px;
    }

    .header-info {
      .dialog-title {
        font-size: 18px;
      }

      .dialog-subtitle {
        font-size: 13px;
      }
    }
  }

  .dialog-content {
    padding: 20px 16px;
  }

  .announcement-form {
    .content-form-item {
      .content-textarea {
        :deep(.el-textarea__inner) {
          font-size: 14px;
          min-height: 100px;
        }
      }

      .form-tip {
        font-size: 12px;
        padding: 6px 10px;
      }
    }

    .target-form-item {
      .target-radio-group {
        .target-radio {
          .radio-content {
            padding: 12px;

            .radio-title {
              font-size: 14px;
            }

            .radio-desc {
              font-size: 12px;
            }
          }
        }
      }
    }
  }

  .dialog-actions {
    padding: 16px;
    flex-direction: column;
    gap: 8px;

    .cancel-btn,
    .submit-btn {
      width: 100%;
      min-width: auto;
    }
  }
}
</style>
