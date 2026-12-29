import { markAsRead } from '@/services/notifications'

export function notificationTarget(notification) {
  if (!notification.related_article) return '/community/profile/notifications'
  return {
    path: `/community/articles/${notification.related_article}`,
    hash: notification.related_comment ? `#comment-${notification.related_comment}` : ''
  }
}

// 点击弹窗和铃铛列表时立即跳转，后台确认已读后再同步列表和角标。
export async function openNotification(router, notification) {
  if (!notification) return
  router.push(notificationTarget(notification))
  if (notification.is_read || !notification.id) return

  try {
    await markAsRead(notification.id)
  } catch {
    // 请求失败时保留未读状态，用户可从通知列表重试。
    return
  }
  notification.is_read = true
  window.dispatchEvent(new CustomEvent('notification-read'))
}
