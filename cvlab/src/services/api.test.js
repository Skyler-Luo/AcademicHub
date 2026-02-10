/**
 * API 服务层属性测试
 * 
 * **Feature: internal-community, Property 25: API Token 注入**
 * **Feature: internal-community, Property 26: API 错误标准化**
 * **Feature: internal-community, Property 27: 分页数据结构**
 * **Validates: Requirements 13.2, 13.3, 13.4**
 */
import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import * as fc from 'fast-check'
import axios from 'axios'

// Mock axios
vi.mock('axios', () => {
  const mockAxios = {
    create: vi.fn(() => mockAxios),
    interceptors: {
      request: { use: vi.fn() },
      response: { use: vi.fn() }
    },
    get: vi.fn(),
    post: vi.fn(),
    patch: vi.fn(),
    delete: vi.fn()
  }
  return { default: mockAxios }
})

// Mock Element Plus
vi.mock('element-plus', () => ({
  ElMessage: {
    error: vi.fn()
  }
}))

// Mock router
vi.mock('@/router', () => ({
  default: {
    push: vi.fn()
  }
}))

describe('API 服务层属性测试', () => {
  let requestInterceptor
  let responseInterceptor
  
  beforeEach(async () => {
    // 清除模块缓存以重新加载
    vi.resetModules()
    
    // 捕获拦截器
    axios.interceptors.request.use.mockImplementation((onFulfilled) => {
      requestInterceptor = onFulfilled
      return 0
    })
    
    axios.interceptors.response.use.mockImplementation((onFulfilled, onRejected) => {
      responseInterceptor = { onFulfilled, onRejected }
      return 0
    })
    
    // 重新导入模块以触发拦截器注册
    await import('./api.js')
  })
  
  afterEach(() => {
    vi.clearAllMocks()
    localStorage.clear()
  })

  describe('Property 25: API Token 注入', () => {
    /**
     * **Feature: internal-community, Property 25: API Token 注入**
     * *For any* 需要认证的 API 请求，请求头应包含格式为 'Bearer {token}' 的 Authorization 字段
     * **Validates: Requirements 13.2**
     */
    it('应为任意有效 token 添加正确格式的 Authorization 头', () => {
      fc.assert(
        fc.property(
          // 生成非空字符串作为 token
          fc.string({ minLength: 1, maxLength: 200 }).filter(s => s.trim().length > 0),
          (token) => {
            // 设置 token
            localStorage.setItem('token', token)
            
            // 模拟请求配置
            const config = { headers: {} }
            
            // 执行请求拦截器
            const result = requestInterceptor(config)
            
            // 验证 Authorization 头格式
            expect(result.headers.Authorization).toBe(`Bearer ${token}`)
            
            // 清理
            localStorage.removeItem('token')
          }
        ),
        { numRuns: 100 }
      )
    })

    it('无 token 时不应添加 Authorization 头', () => {
      localStorage.removeItem('token')
      
      const config = { headers: {} }
      const result = requestInterceptor(config)
      
      expect(result.headers.Authorization).toBeUndefined()
    })
  })

  describe('Property 26: API 错误标准化', () => {
    /**
     * **Feature: internal-community, Property 26: API 错误标准化**
     * *For any* API 错误响应，应返回包含 error 或 detail 字段的 JSON 对象
     * **Validates: Requirements 13.3**
     */
    it('应正确处理任意 HTTP 错误状态码', async () => {
      const errorStatusCodes = [400, 401, 403, 404, 500, 502, 503]
      
      for (const status of errorStatusCodes) {
        await fc.assert(
          fc.asyncProperty(
            // 生成错误消息
            fc.string({ minLength: 1, maxLength: 100 }),
            async (errorMessage) => {
              const error = {
                response: {
                  status,
                  data: { detail: errorMessage }
                }
              }
              
              // 响应拦截器应该拒绝错误
              await expect(responseInterceptor.onRejected(error)).rejects.toBeDefined()
            }
          ),
          { numRuns: 20 }
        )
      }
    })

    it('应处理网络错误（无响应）', async () => {
      const error = { code: 'ECONNABORTED' }
      
      await expect(responseInterceptor.onRejected(error)).rejects.toBeDefined()
    })
  })

  describe('Property 27: 分页数据结构', () => {
    /**
     * **Feature: internal-community, Property 27: 分页数据结构**
     * *For any* 分页 API 响应，应包含 count、next、previous 和 results 字段
     * **Validates: Requirements 13.4**
     */
    it('parsePaginatedResponse 应正确解析任意分页响应', async () => {
      const { parsePaginatedResponse } = await import('./api.js')
      
      fc.assert(
        fc.property(
          // 生成分页数据
          fc.record({
            count: fc.nat({ max: 10000 }),
            next: fc.option(fc.webUrl(), { nil: null }),
            previous: fc.option(fc.webUrl(), { nil: null }),
            results: fc.array(fc.object(), { maxLength: 50 })
          }),
          (paginationData) => {
            const response = { data: paginationData }
            const result = parsePaginatedResponse(response)
            
            // 验证返回结构包含所有必需字段
            expect(result).toHaveProperty('count')
            expect(result).toHaveProperty('next')
            expect(result).toHaveProperty('previous')
            expect(result).toHaveProperty('results')
            
            // 验证数据正确性
            expect(result.count).toBe(paginationData.count)
            expect(result.next).toBe(paginationData.next)
            expect(result.previous).toBe(paginationData.previous)
            expect(result.results).toEqual(paginationData.results)
          }
        ),
        { numRuns: 100 }
      )
    })

    it('应处理缺失字段的响应', async () => {
      const { parsePaginatedResponse } = await import('./api.js')
      
      fc.assert(
        fc.property(
          // 生成部分字段缺失的数据
          fc.record({
            count: fc.option(fc.nat(), { nil: undefined }),
            results: fc.option(fc.array(fc.object()), { nil: undefined })
          }),
          (partialData) => {
            const response = { data: partialData }
            const result = parsePaginatedResponse(response)
            
            // 应该有默认值
            expect(typeof result.count).toBe('number')
            expect(Array.isArray(result.results)).toBe(true)
            expect(result.next === null || typeof result.next === 'string').toBe(true)
            expect(result.previous === null || typeof result.previous === 'string').toBe(true)
          }
        ),
        { numRuns: 50 }
      )
    })
  })

  describe('buildQueryParams 辅助函数', () => {
    it('应过滤掉空值参数', async () => {
      const { buildQueryParams } = await import('./api.js')
      
      fc.assert(
        fc.property(
          fc.record({
            validKey: fc.string({ minLength: 1 }),
            nullKey: fc.constant(null),
            undefinedKey: fc.constant(undefined),
            emptyKey: fc.constant('')
          }),
          (params) => {
            const result = buildQueryParams(params)
            
            // 空值应被过滤
            expect(result.nullKey).toBeUndefined()
            expect(result.undefinedKey).toBeUndefined()
            expect(result.emptyKey).toBeUndefined()
            
            // 有效值应保留
            if (params.validKey) {
              expect(result.validKey).toBe(params.validKey)
            }
          }
        ),
        { numRuns: 50 }
      )
    })
  })
})
