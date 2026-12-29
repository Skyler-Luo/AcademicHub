/**
 * 通知 API 服务
 * 提供通知的获取、标记已读等功能
 */
import { apiClient, parsePaginatedResponse, buildQueryParams } from './api'

/**
 * 获取通知列表
 * @param {Object} options 查询参数
 * @param {number} options.page 页码
 * @param {number} options.pageSize 每页数量
 * @param {boolean} options.unread 是否只获取未读
 * @returns {Promise<Object>} 分页通知列表
 */
export async function getNotifications(options = {}) {
  const { page = 1, pageSize = 20, unread } = options
  const params = buildQueryParams({
    page,
    page_size: pageSize,
    is_read: unread === true ? false : undefined
  })
  const response = await apiClient.get('/notifications/', { params })
  return parsePaginatedResponse(response)
}

/**
 * 获取未读通知数量
 * @returns {Promise<Object>} 包含 count 字段
 */
export async function getUnreadCount() {
  const response = await apiClient.get('/notifications/unread_count/')
  return response.data
}

/**
 * 标记单个通知为已读
 * @param {number} id 通知 ID
 * @returns {Promise<Object>} 更新后的通知
 */
export async function markAsRead(id) {
  const response = await apiClient.post(`/notifications/${id}/mark_read/`)
  return response.data
}

/**
 * 标记所有通知为已读
 * @returns {Promise<Object>} 操作结果
 */
export async function markAllAsRead() {
  const response = await apiClient.post('/notifications/mark_all_read/')
  return response.data
}

/**
 * 获取通知详情
 * @param {number} id 通知 ID
 * @returns {Promise<Object>} 通知详情
 */
export async function getNotification(id) {
  const response = await apiClient.get(`/notifications/${id}/`)
  return response.data
}

/**
 * 删除通知
 * @param {number} id 通知 ID
 * @returns {Promise<void>}
 */
export async function deleteNotification(id) {
  await apiClient.delete(`/notifications/${id}/`)
}

/**
 * 创建公告通知（仅管理员）
 * @param {Object} data 公告数据
 * @param {string} data.content 公告内容
 * @param {string} data.target 目标用户类型 ('all' 或 'selected')
 * @returns {Promise<Object>} 创建结果
 */
export async function createAnnouncement(data) {
  const response = await apiClient.post('/notifications/create_announcement/', data)
  return response.data
}
