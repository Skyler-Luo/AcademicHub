/**
 * API 客户端基础配置
 * 提供统一的 axios 实例，包含 JWT Token 注入和错误处理
 */
import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'

// API 基础路径
const baseURL = process.env.VUE_APP_API_BASE || '/api'

// 创建 axios 实例
export const apiClient = axios.create({
  baseURL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

/**
 * 获取存储的 Token
 * 优先从 localStorage 获取，如果没有则从 sessionStorage 获取
 * @returns {string|null} JWT Token
 */
export function getToken() {
  return localStorage.getItem('token') || sessionStorage.getItem('token')
}

/**
 * 设置 Token
 * @param {string} token JWT Token
 * @param {boolean} remember 是否记住登录状态（true: localStorage, false: sessionStorage）
 */
export function setToken(token, remember = true) {
  if (remember) {
    localStorage.setItem('token', token)
    sessionStorage.removeItem('token') // 清除 sessionStorage 中的旧 token
  } else {
    sessionStorage.setItem('token', token)
    localStorage.removeItem('token') // 清除 localStorage 中的旧 token
  }
}

/**
 * 移除 Token
 */
export function removeToken() {
  localStorage.removeItem('token')
  sessionStorage.removeItem('token')
}

/**
 * 请求拦截器 - 自动添加 JWT Token
 */
apiClient.interceptors.request.use(
  (config) => {
    const token = getToken()
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

/**
 * 响应拦截器 - 统一错误处理
 */
apiClient.interceptors.response.use(
  (response) => {
    return response
  },
  async (error) => {
    const { response, config } = error

    if (response) {
      const { status, data } = response
      const nonFieldErrors = Array.isArray(data?.non_field_errors)
        ? data.non_field_errors[0]
        : data?.non_field_errors

      const errorMessage = data?.detail || data?.error || data?.message || nonFieldErrors || '操作失败'

      switch (status) {
        case 400:
          // 验证错误 - 显示具体错误信息
          ElMessage.error(errorMessage)
          break
        case 401:
          // Token 过期或无效
          if (config?.url?.includes('/token/')) {
            // 登录失败交由业务层（登录页/Store）展示，避免与全局提示重复
            break
          }

          const hadToken = !!getToken()
          removeToken()

          // 如果之前有 token 且是 GET 请求，尝试无 token 重试
          if (hadToken && config.method === 'get' && !config._retry) {
            config._retry = true
            delete config.headers.Authorization
            return apiClient(config)
          }

          // 只有在需要认证的操作时才跳转登录页
          if (config.method !== 'get') {
            ElMessage.error('登录已过期，请重新登录')
            router.push('/login')
          }
          break
        case 403:
          ElMessage.error('您没有权限执行此操作')
          break
        case 404:
          // 静默处理 404，让调用方决定如何处理
          break
        case 500:
          ElMessage.error('服务器错误，请稍后重试')
          break
        default:
          ElMessage.error(errorMessage)
      }
    } else if (error.code === 'ECONNABORTED') {
      ElMessage.error('请求超时，请检查网络连接')
    } else {
      ElMessage.error('网络连接失败')
    }

    return Promise.reject(error)
  }
)

/**
 * 解析分页响应数据
 * @param {Object} response API 响应
 * @returns {Object} 标准化的分页数据结构
 */
export function parsePaginatedResponse(response) {
  const data = response.data
  return {
    count: data.count || 0,
    next: data.next || null,
    previous: data.previous || null,
    results: data.results || []
  }
}

/**
 * 构建查询参数
 * @param {Object} params 参数对象
 * @returns {Object} 过滤掉空值的参数
 */
export function buildQueryParams(params) {
  const filtered = {}
  for (const [key, value] of Object.entries(params)) {
    if (value !== null && value !== undefined && value !== '') {
      filtered[key] = value
    }
  }
  return filtered
}

export default apiClient
