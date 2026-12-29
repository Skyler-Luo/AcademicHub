/**
 * 搜索 API 服务
 * 提供全局搜索和仪表盘统计功能
 */
import { apiClient, buildQueryParams, getToken } from './api'

/**
 * 全局搜索
 * @param {Object} options 搜索参数
 * @param {string} options.q 搜索关键词
 * @param {string} options.type 内容类型筛选 (article/document)
 * @param {number} options.page 页码
 * @param {number} options.pageSize 每页数量
 * @returns {Promise<Object>} 搜索结果，按类型分组
 */
export async function globalSearch(options = {}) {
  const { q, type, page = 1, pageSize = 20 } = options
  const params = buildQueryParams({
    q,
    type,
    page,
    page_size: pageSize
  })
  const response = await apiClient.get('/search/', { params })
  return response.data
}

// 仪表盘数据缓存 (避免重复请求)
let dashboardCache
const CACHE_TTL = 30000

// 仪表盘四个组件并发加载时复用同一个请求，失败后允许立即重试。
export function getFullDashboard(forceRefresh = false) {
  const token = getToken()
  if (!forceRefresh && token && dashboardCache?.token === token && Date.now() < dashboardCache.expires) {
    return dashboardCache.promise
  }

  const entry = { token, expires: Date.now() + CACHE_TTL }
  entry.promise = apiClient.get('/search/dashboard/')
    .then(response => response.data)
    .catch(error => {
      if (dashboardCache === entry) dashboardCache = null
      throw error
    })
  dashboardCache = entry
  return entry.promise
}

/**
 * 获取仪表盘统计数据
 * @returns {Promise<Object>} 统计数据
 */
export async function getDashboardStats() {
  const data = await getFullDashboard()
  return data.statistics
}

/**
 * 获取热门文章
 * @param {number} limit 数量限制
 * @returns {Promise<Array>} 热门文章列表
 */
export async function getHotArticles(limit = 10) {
  const data = await getFullDashboard()
  const articles = data.popular_articles || []
  return articles.slice(0, limit)
}

/**
 * 获取最近活跃用户
 * @param {number} limit 数量限制
 * @returns {Promise<Array>} 活跃用户列表
 */
export async function getActiveUsers(limit = 10) {
  const data = await getFullDashboard()
  const members = data.recent_members || []
  return members.slice(0, limit)
}

/**
 * 获取最新动态
 * @param {number} limit 数量限制
 * @returns {Promise<Array>} 最新动态列表
 */
export async function getRecentActivities(limit = 20) {
  const data = await getFullDashboard()
  const activities = data.latest_activities || []
  return activities.slice(0, limit)
}

/**
 * 搜索文章
 * @param {string} keyword 关键词
 * @returns {Promise<Object>} 文章搜索结果
 */
export async function searchArticles(keyword) {
  return globalSearch({ q: keyword, type: 'article' })
}

/**
 * 搜索文档
 * @param {string} keyword 关键词
 * @returns {Promise<Object>} 文档搜索结果
 */
export async function searchDocuments(keyword) {
  return globalSearch({ q: keyword, type: 'document' })
}
