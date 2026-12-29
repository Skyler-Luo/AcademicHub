/**
 * 用户 API 服务
 * 提供用户信息获取、更新、密码修改等功能
 */
import { apiClient, parsePaginatedResponse } from './api'

/**
 * 获取当前用户信息
 * @returns {Promise<Object>} 用户详情
 */
export async function getProfile() {
  const response = await apiClient.get('/accounts/profile/')
  return response.data
}

export async function requestPasswordReset(data) {
  const response = await apiClient.post('/accounts/password-reset/', data)
  return response.data
}

export async function confirmPasswordReset(data) {
  await apiClient.post('/accounts/password-reset/confirm/', data)
}

export async function registerUser(data) {
  const response = await apiClient.post('/accounts/register/', data)
  return response.data
}

/**
 * 更新用户信息
 * @param {string} username 用户名
 * @param {Object} data 更新数据
 * @returns {Promise<Object>} 更新后的用户信息
 */
export async function updateProfile(username, data) {
  const response = await apiClient.patch(`/accounts/users/${encodeURIComponent(username)}/info/`, data)
  return response.data
}

/**
 * 上传头像
 * @param {string} username 用户名
 * @param {File} file 头像文件
 * @returns {Promise<Object>} 更新后的用户信息
 */
export async function uploadAvatar(username, file) {
  const formData = new FormData()
  formData.append('avatar', file)
  const response = await apiClient.patch(`/accounts/users/${encodeURIComponent(username)}/info/`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
  return response.data
}

/**
 * 修改密码
 * @param {Object} data 密码数据
 * @param {string} data.old_password 原密码
 * @param {string} data.new_password 新密码
 * @returns {Promise<Object>} 操作结果
 */
export async function changePassword(data) {
  const response = await apiClient.post('/accounts/users/change_password/', data)
  return response.data
}

/**
 * 获取用户统计数据
 * @returns {Promise<Object>} 统计数据
 */
export async function getUserStats() {
  // 通过获取我的文章和收藏来计算统计
  const [articlesRes, favoritesRes] = await Promise.all([
    apiClient.get('/articles/my/', { params: { page_size: 1 } }),
    apiClient.get('/articles/favorites/', { params: { page_size: 1 } })
  ])
  return {
    articleCount: articlesRes.data.count || 0,
    favoriteCount: favoritesRes.data.count || 0
  }
}

/**
 * 获取用户列表（用于管理员选择用户）
 * @param {Object} options 查询参数
 * @param {string} options.search 搜索关键词（用户名或邮箱）
 * @param {number} options.page 页码
 * @param {number} options.page_size 每页数量
 * @returns {Promise<Object>} 用户列表（分页格式）
 */
export async function getUserList(options = {}) {
  const { search, page = 1, page_size = 100 } = options
  const params = {}
  if (search) {
    params.search = search
  }
  params.page = page
  params.page_size = page_size

  const response = await apiClient.get('/accounts/users/', { params })
  return parsePaginatedResponse(response)
}
