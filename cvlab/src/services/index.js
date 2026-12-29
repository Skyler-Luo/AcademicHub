/**
 * API 服务层统一导出
 */

// 基础 API 客户端
export { 
  apiClient, 
  getToken, 
  setToken, 
  removeToken,
  parsePaginatedResponse,
  buildQueryParams 
} from './api'

// 文章服务
export * from './articles'

// 评论服务
export * from './comments'

// 通知服务
export * from './notifications'

// 日程服务
export * from './calendar'

// 数据分析服务
export * from './analytics'

// 搜索和统计服务
export * from './search'

// 文档资源服务
export * from './documents'

// 外部公开内容服务
export * from './publicContent'

// 用户服务
export * from './user'
