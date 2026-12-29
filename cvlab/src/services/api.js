/**
 * API 客户端基础配置
 * 提供统一的 axios 实例，包含 JWT Token 注入和错误处理
 */
import axios from 'axios'
import router from '@/router'
import { useAuthStore } from '@/store/auth'

// 成功请求无需加载提示组件。保留原始错误供调用方处理。
function showError(message) {
  import('element-plus/es/components/message/index')
    .then(({ ElMessage }) => ElMessage.error(message))
    .catch(() => console.error(message))
}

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
    if (config._retry && config.headers.Authorization !== `Bearer ${token}`) {
      return Promise.reject(new axios.CanceledError('登录状态已切换'))
    }
    const anonymous = /^\/(?:token|public|accounts\/(?:register|password-reset))\//.test(config.url)
    if (token && !anonymous) {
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
    if (error.code === 'ERR_CANCELED') return Promise.reject(error)
    const { response, config } = error

    if (response) {
      const { status, data } = response
      const nonFieldErrors = Array.isArray(data?.non_field_errors)
        ? data.non_field_errors[0]
        : data?.non_field_errors

      const fields = data && typeof data === 'object' ? Object.values(data) : []
      const fieldError = fields.find(value => Array.isArray(value) && typeof value[0] === 'string')?.[0]
      const errorMessage = data?.detail || data?.error || data?.message || nonFieldErrors || fieldError || '操作失败'

      switch (status) {
        case 400:
          // 验证错误 - 显示具体错误信息
          showError(errorMessage)
          break
        case 401: {
          // 只处理当前会话的请求，避免旧请求在账号切换后清除新凭证。
          const token = getToken()
          if (!token || config?.url?.startsWith('/token/') ||
              config?.headers?.Authorization !== `Bearer ${token}`) break

          const auth = useAuthStore()
          if (!config._retry && await auth.refreshToken()) {
            if (!auth.token || auth.token !== getToken()) break
            config.headers.Authorization = `Bearer ${auth.token}`
            return apiClient({ ...config, _retry: true })
          }
          if (getToken() && getToken() !== token) break
          await auth.logout()
          const route = router.currentRoute.value
          if (route.meta.requiresAuth || route.path.startsWith('/community')) {
            showError('登录已过期，请重新登录')
            router.push({ name: 'login', query: { redirect: route.fullPath } })
          }
          break
        }
        case 403:
          showError('您没有权限执行此操作')
          break
        case 404:
          // 静默处理 404，让调用方决定如何处理
          break
        case 500:
          showError('服务器错误，请稍后重试')
          break
        default:
          showError(errorMessage)
      }
    } else if (error.code === 'ECONNABORTED') {
      showError('请求超时，请检查网络连接')
    } else {
      showError('网络连接失败')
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
