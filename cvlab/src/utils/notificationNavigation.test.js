import { afterEach, describe, expect, it, vi } from 'vitest'
import { markAsRead } from '@/services/notifications'
import { openNotification } from './notificationNavigation'

vi.mock('@/services/notifications', () => ({ markAsRead: vi.fn() }))

describe('打开通知', () => {
  afterEach(() => {
    vi.restoreAllMocks()
    vi.clearAllMocks()
  })

  it('立即定位到评论，服务器确认后才同步已读状态', async () => {
    const router = { push: vi.fn() }
    const item = { id: 8, related_article: 4, related_comment: 27, is_read: false }
    const dispatch = vi.spyOn(window, 'dispatchEvent')
    let finish
    markAsRead.mockReturnValueOnce(new Promise(resolve => { finish = resolve }))

    const opening = openNotification(router, item)
    expect(router.push).toHaveBeenCalledWith({ path: '/community/articles/4', hash: '#comment-27' })
    expect(markAsRead).toHaveBeenCalledWith(8)
    expect(item.is_read).toBe(false)
    expect(dispatch).not.toHaveBeenCalled()
    finish()
    await opening
    expect(item.is_read).toBe(true)
    expect(dispatch).toHaveBeenCalledWith(expect.objectContaining({ type: 'notification-read' }))
    await openNotification(router, item)
    expect(markAsRead).toHaveBeenCalledTimes(1)
  })

  it('已读写入失败仍能打开文章，并保留未读状态供重试', async () => {
    const router = { push: vi.fn() }
    const item = { id: 5, related_article: 3, is_read: false }
    const dispatch = vi.spyOn(window, 'dispatchEvent')
    markAsRead.mockRejectedValueOnce(new Error('offline'))
    await openNotification(router, item)
    expect(router.push).toHaveBeenCalledWith({ path: '/community/articles/3', hash: '' })
    expect(item.is_read).toBe(false)
    expect(dispatch).not.toHaveBeenCalled()
  })

  it('无关联文章时打开通知中心，已读消息无需重复提交', async () => {
    const router = { push: vi.fn() }
    await openNotification(router, { id: 3, is_read: true })
    expect(router.push).toHaveBeenCalledWith('/community/profile/notifications')
    expect(markAsRead).not.toHaveBeenCalled()
  })
})
