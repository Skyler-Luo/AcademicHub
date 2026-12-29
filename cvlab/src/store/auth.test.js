import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { AxiosError } from 'axios'
import { useAuthStore } from './auth'
import { apiClient, getToken, setToken } from '@/services/api'
import { getFullDashboard } from '@/services'

vi.mock('element-plus/es/components/message/index', () => ({ ElMessage: { error: vi.fn() } }))
vi.mock('@/router', () => ({
  default: { push: vi.fn(), currentRoute: { value: { path: '/', meta: {} } } }
}))

function unauthorized(config) {
  throw new AxiosError('Unauthorized', 'ERR_BAD_REQUEST', config, null,
    { status: 401, data: {}, config })
}

describe('登录状态与请求重试', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
    sessionStorage.clear()
    setToken('expired', false)
    sessionStorage.setItem('refreshToken', 'session')
  })

  it('资料验证失败时不会生成占位用户', async () => {
    apiClient.defaults.adapter = unauthorized
    const auth = useAuthStore()
    expect(await auth.checkAuth()).toBe(false)
    expect(auth.user).toBeNull()
    expect(auth.isAuthenticated).toBe(false)
    expect(getToken()).toBeNull()
  })

  it('并发 401 共用一次刷新，保持会话存储并使用新令牌重试', async () => {
    let refreshes = 0
    apiClient.defaults.adapter = async config => {
      if (config.url === '/token/refresh/') {
        refreshes++
        expect(config.headers.Authorization).toBeUndefined()
        return { data: { access: 'updated' } }
      }
      if (config.headers.Authorization !== 'Bearer updated') unauthorized(config)
      return { data: { username: 'demo' } }
    }
    const auth = useAuthStore()
    const [valid, response] = await Promise.all([auth.checkAuth(), apiClient.get('/notifications/')])
    expect(valid).toBe(true)
    expect(response.data.username).toBe('demo')
    expect(refreshes).toBe(1)
    expect(auth.token).toBe('updated')
    expect(localStorage.getItem('token')).toBeNull()
    expect(sessionStorage.getItem('token')).toBe('updated')
  })

  it('注销后忽略迟到的刷新响应', async () => {
    const auth = useAuthStore()
    apiClient.defaults.adapter = async () => ({ data: { access: 'late' } })
    const pending = auth.refreshToken()
    await auth.logout()
    expect(await pending).toBe(false)
    expect(getToken()).toBeNull()
    expect(auth.token).toBeNull()
  })

  it('旧请求的 401 不影响新账号', async () => {
    apiClient.defaults.adapter = async config => {
      setToken('other')
      unauthorized(config)
    }
    await expect(apiClient.get('/accounts/profile/')).rejects.toBeInstanceOf(AxiosError)
    expect(getToken()).toBe('other')
  })

  it('并发加载仪表盘共用一次请求，失败后不缓存错误', async () => {
    setToken('dashboard')
    const adapter = vi.fn()
      .mockRejectedValueOnce(new Error('offline'))
      .mockResolvedValue({ data: { count: 3 } })
    apiClient.defaults.adapter = adapter
    await expect(getFullDashboard()).rejects.toThrow('offline')
    const results = await Promise.all(Array.from({ length: 4 }, () => getFullDashboard()))
    expect(adapter).toHaveBeenCalledTimes(2)
    expect(results).toEqual(Array(4).fill({ count: 3 }))
  })

  it('仪表盘缓存按会话隔离', async () => {
    apiClient.defaults.adapter = async config => ({ data: config.headers.Authorization })
    expect(await getFullDashboard()).toBe('Bearer expired')
    setToken('other')
    expect(await getFullDashboard()).toBe('Bearer other')
  })
})
