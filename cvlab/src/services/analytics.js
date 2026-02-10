import apiClient from './api'

/**
 * 获取分析数据
 * @param {string} timeRange - 时间范围 (7d, 30d, 90d, 365d)
 * @param {number} userId - 用户ID (可选)
 * @returns {Promise<Object>} 分析数据
 */
export async function getAnalyticsData(timeRange = '30d', userId = null) {
    const params = { time_range: timeRange }
    if (userId) {
        params.user_id = userId
    }
    
    const response = await apiClient.get('/search/analytics/', { params })
    return response.data
}
