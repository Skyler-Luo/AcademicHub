/**
 * 日程 API 服务
 * 提供日程事件和事件类型的 CRUD 操作
 */
import { apiClient, parsePaginatedResponse, buildQueryParams } from './api'
import { fetchAllPages } from './pagination'

/**
 * 获取事件列表
 * @param {Object} options 查询参数
 * @param {string} options.startDate 开始日期 (YYYY-MM-DD)
 * @param {string} options.endDate 结束日期 (YYYY-MM-DD)
 * @param {string} options.eventType 事件类型 (meeting/seminar/deadline/other)
 * @param {number} options.page 页码
 * @param {number} options.pageSize 每页数量
 * @returns {Promise<Object>} 分页事件列表
 */
export async function getEvents(options = {}) {
  const { startDate, endDate, eventType, overlap, page = 1, pageSize = 50 } = options
  const params = buildQueryParams({
    start_date: startDate,
    end_date: endDate,
    event_type: eventType,
    overlap,
    page,
    page_size: pageSize
  })
  const response = await apiClient.get('/calendar/events/', { params })
  return parsePaginatedResponse(response)
}

/**
 * 获取事件详情
 * @param {number} id 事件 ID
 * @returns {Promise<Object>} 事件详情
 */
export async function getEvent(id) {
  const response = await apiClient.get(`/calendar/events/${id}/`)
  return response.data
}

/**
 * 创建事件 (管理员)
 * @param {Object} data 事件数据
 * @param {string} data.title 标题
 * @param {string} data.description 描述
 * @param {string} data.event_type 事件类型
 * @param {string} data.start_time 开始时间 (ISO 格式)
 * @param {string} data.end_time 结束时间 (ISO 格式)
 * @param {string} data.location 地点
 * @returns {Promise<Object>} 创建的事件
 */
export async function createEvent(data) {
  const response = await apiClient.post('/calendar/events/', data)
  return response.data
}

/**
 * 更新事件 (管理员)
 * @param {number} id 事件 ID
 * @param {Object} data 更新数据
 * @returns {Promise<Object>} 更新后的事件
 */
export async function updateEvent(id, data) {
  const response = await apiClient.patch(`/calendar/events/${id}/`, data)
  return response.data
}

/**
 * 删除事件 (管理员)
 * @param {number} id 事件 ID
 * @returns {Promise<void>}
 */
export async function deleteEvent(id) {
  await apiClient.delete(`/calendar/events/${id}/`)
}

/**
 * 获取指定月份的事件
 * @param {number} year 年份
 * @param {number} month 月份 (1-12)
 * @returns {Promise<Object>} 该月的事件列表
 */
export async function getMonthEvents(year, month) {
  // 计算月份的开始和结束日期
  const startDate = `${year}-${String(month).padStart(2, '0')}-01`
  const lastDay = new Date(year, month, 0).getDate()
  const endDate = `${year}-${String(month).padStart(2, '0')}-${lastDay}`
  
  return fetchAllPages(page => getEvents({ startDate, endDate, overlap: true, page, pageSize: 100 }))
}

// 按本地日期处理跨日事件，避免把恰好在午夜结束的日程多显示一天。
export function eventsOnDate(events, date) {
  const start = new Date(date.getFullYear(), date.getMonth(), date.getDate()).getTime()
  const next = new Date(date.getFullYear(), date.getMonth(), date.getDate() + 1).getTime()
  return events.filter(event => {
    const from = Date.parse(event.start_time)
    return from < next && (from >= start || Date.parse(event.end_time) > start)
  })
}

// ==================== 事件类型 API ====================

/**
 * 获取事件类型列表
 * @returns {Promise<Array>} 事件类型列表
 */
export async function getEventTypes() {
  const response = await apiClient.get('/calendar/event-types/')
  return response.data
}

/**
 * 获取事件类型详情
 * @param {number} id 事件类型 ID
 * @returns {Promise<Object>} 事件类型详情
 */
export async function getEventType(id) {
  const response = await apiClient.get(`/calendar/event-types/${id}/`)
  return response.data
}

/**
 * 创建事件类型 (管理员)
 * @param {Object} data 事件类型数据
 * @returns {Promise<Object>} 创建的事件类型
 */
export async function createEventType(data) {
  const response = await apiClient.post('/calendar/event-types/', data)
  return response.data
}

/**
 * 更新事件类型 (管理员)
 * @param {number} id 事件类型 ID
 * @param {Object} data 更新数据
 * @returns {Promise<Object>} 更新后的事件类型
 */
export async function updateEventType(id, data) {
  const response = await apiClient.patch(`/calendar/event-types/${id}/`, data)
  return response.data
}

/**
 * 删除事件类型 (管理员)
 * @param {number} id 事件类型 ID
 * @returns {Promise<void>}
 */
export async function deleteEventType(id) {
  await apiClient.delete(`/calendar/event-types/${id}/`)
}
