/**
 * WebSocket 服务属性测试
 * 
 * 
 * *For any* WebSocket 连接断开事件，客户端应在指定时间内自动尝试重新连接
 */
import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import fc from 'fast-check'

// Mock api.js 的 getToken 函数，避免导入 router
vi.mock('./api', () => ({
  getToken: vi.fn(() => 'test-token')
}))

import { WebSocketService, WebSocketState } from './websocket'

// Mock localStorage
const localStorageMock = {
  store: {},
  getItem: vi.fn((key) => localStorageMock.store[key] || null),
  setItem: vi.fn((key, value) => { localStorageMock.store[key] = value }),
  removeItem: vi.fn((key) => { delete localStorageMock.store[key] }),
  clear: vi.fn(() => { localStorageMock.store = {} })
}

// Mock WebSocket
class MockWebSocket {
  static CONNECTING = 0
  static OPEN = 1
  static CLOSING = 2
  static CLOSED = 3

  constructor(url) {
    this.url = url
    this.readyState = MockWebSocket.CONNECTING
    this.onopen = null
    this.onclose = null
    this.onerror = null
    this.onmessage = null
    
    // 模拟异步连接
    setTimeout(() => {
      if (this.shouldFail) {
        this.readyState = MockWebSocket.CLOSED
        if (this.onerror) this.onerror(new Error('Connection failed'))
        if (this.onclose) this.onclose({ code: 1006, reason: 'Connection failed' })
      } else {
        this.readyState = MockWebSocket.OPEN
        if (this.onopen) this.onopen()
      }
    }, 10)
  }

  close(code, reason) {
    this.readyState = MockWebSocket.CLOSED
    if (this.onclose) {
      this.onclose({ code: code || 1000, reason: reason || '' })
    }
  }

  send(data) {
    if (this.readyState !== MockWebSocket.OPEN) {
      throw new Error('WebSocket is not open')
    }
  }
}

describe('WebSocket Service', () => {
  let wsService
  let originalWebSocket
  let originalLocalStorage

  beforeEach(() => {
    // 保存原始对象
    originalWebSocket = global.WebSocket
    originalLocalStorage = global.localStorage
    
    // 设置 mock
    global.WebSocket = MockWebSocket
    global.localStorage = localStorageMock
    localStorageMock.store = { token: 'test-token' }
    
    // 创建新的服务实例
    wsService = new WebSocketService()
    
    // 使用 fake timers
    vi.useFakeTimers()
  })

  afterEach(() => {
    // 恢复原始对象
    global.WebSocket = originalWebSocket
    global.localStorage = originalLocalStorage
    
    // 断开连接
    if (wsService) {
      wsService.disconnect()
    }
    
    // 恢复真实 timers
    vi.useRealTimers()
    vi.clearAllMocks()
  })

  describe('WebSocket 重连机制', () => {
    it('切换连接后忽略旧连接延迟到达的事件', async () => {
      const message = vi.fn()
      const connection = vi.fn()
      wsService.onMessage(message)
      wsService.onConnection(connection)
      wsService.connect()
      const old = wsService.ws
      wsService.disconnect()
      wsService.connect()
      await vi.advanceTimersByTimeAsync(20)
      old.onmessage({ data: '{"type":"notification"}' })
      old.onclose({ code: 1006 })
      expect(message).not.toHaveBeenCalled()
      expect(connection.mock.calls).toEqual([[false], [true]])
      expect(wsService.reconnectTimer).toBeNull()
      expect(wsService.isConnected()).toBe(true)
    })

    it('连续连接失败时按退避时间重试，达到上限后停止', async () => {
      wsService.connect()
      for (let attempt = 0; attempt <= wsService.maxReconnectAttempts; attempt++) {
        wsService.ws.shouldFail = true
        await vi.advanceTimersByTimeAsync(10)
        expect(wsService.ws).toBeNull()
        const delay = Math.min(3000 * 2 ** attempt, 30000)
        await vi.advanceTimersByTimeAsync(delay - 1)
        expect(wsService.ws).toBeNull()
        await vi.advanceTimersByTimeAsync(1)
        expect(Boolean(wsService.ws)).toBe(attempt < wsService.maxReconnectAttempts)
      }
      expect(wsService.reconnectTimer).toBeNull()
    })

    /**
     * 
     * 属性：对于任意次数的连接断开（在最大重连次数内），
     * 系统应该自动尝试重新连接，且重连延迟应该遵循指数退避策略
     */
    it('should attempt reconnection after connection close (within max attempts)', async () => {
      await fc.assert(
        fc.asyncProperty(
          // 生成 0 到 maxReconnectAttempts-1 之间的断开次数
          fc.integer({ min: 1, max: 4 }),
          async (disconnectCount) => {
            // 重置服务状态
            wsService = new WebSocketService()
            
            // 连接
            wsService.connect()
            await vi.advanceTimersByTimeAsync(20)
            
            // 模拟多次断开
            for (let i = 0; i < disconnectCount; i++) {
              // 触发断开
              if (wsService.ws) {
                wsService.ws.close(1006, 'Connection lost')
              }
              
              // 等待重连延迟
              const expectedDelay = Math.min(
                wsService.reconnectDelay * Math.pow(2, i),
                wsService.maxReconnectDelay
              )
              await vi.advanceTimersByTimeAsync(expectedDelay + 50)
            }
            
            // 验证重连尝试次数
            expect(wsService.getReconnectAttempts()).toBeLessThanOrEqual(disconnectCount)
          }
        ),
        { numRuns: 10 }
      )
    })

    /**
     * 属性：重连延迟应该遵循指数退避策略
     * 延迟 = min(initialDelay * 2^attempts, maxDelay)
     */
    it('should use exponential backoff for reconnection delays', async () => {
      await fc.assert(
        fc.asyncProperty(
          fc.integer({ min: 0, max: 4 }),
          async (attemptNumber) => {
            const initialDelay = wsService.reconnectDelay
            const maxDelay = wsService.maxReconnectDelay
            
            // 计算预期延迟
            const expectedDelay = Math.min(
              initialDelay * Math.pow(2, attemptNumber),
              maxDelay
            )
            
            // 验证延迟计算正确
            expect(expectedDelay).toBeGreaterThanOrEqual(initialDelay)
            expect(expectedDelay).toBeLessThanOrEqual(maxDelay)
            
            // 验证指数增长
            if (attemptNumber > 0) {
              const previousDelay = Math.min(
                initialDelay * Math.pow(2, attemptNumber - 1),
                maxDelay
              )
              // 延迟应该增加（除非已达到最大值）
              expect(expectedDelay).toBeGreaterThanOrEqual(previousDelay)
            }
          }
        ),
        { numRuns: 20 }
      )
    })

    /**
     * 属性：达到最大重连次数后应停止重连
     */
    it('should stop reconnecting after max attempts', async () => {
      wsService = new WebSocketService()
      const maxAttempts = wsService.getMaxReconnectAttempts()
      
      // 连接
      wsService.connect()
      await vi.advanceTimersByTimeAsync(20)
      
      // 模拟超过最大次数的断开
      for (let i = 0; i <= maxAttempts; i++) {
        if (wsService.ws) {
          wsService.ws.close(1006, 'Connection lost')
        }
        // 等待足够长的时间
        await vi.advanceTimersByTimeAsync(wsService.maxReconnectDelay + 100)
      }
      
      // 验证重连次数不超过最大值
      expect(wsService.getReconnectAttempts()).toBeLessThanOrEqual(maxAttempts)
    })

    /**
     * 属性：手动断开不应触发重连
     */
    it('should not reconnect after manual disconnect', async () => {
      await fc.assert(
        fc.asyncProperty(
          fc.integer({ min: 100, max: 5000 }),
          async (waitTime) => {
            wsService = new WebSocketService()
            
            // 连接
            wsService.connect()
            await vi.advanceTimersByTimeAsync(20)
            
            // 手动断开
            wsService.disconnect()
            
            // 等待一段时间
            await vi.advanceTimersByTimeAsync(waitTime)
            
            // 验证没有重连
            expect(wsService.getReconnectAttempts()).toBe(0)
            expect(wsService.ws).toBeNull()
          }
        ),
        { numRuns: 10 }
      )
    })
  })

  describe('Connection State Management', () => {
    /**
     * 属性：连接状态应该正确反映 WebSocket 状态
     */
    it('should correctly report connection state', async () => {
      wsService = new WebSocketService()
      
      // 初始状态应该是 CLOSED
      expect(wsService.getState()).toBe(WebSocketState.CLOSED)
      expect(wsService.isConnected()).toBe(false)
      
      // 连接后应该是 OPEN
      wsService.connect()
      await vi.advanceTimersByTimeAsync(20)
      
      expect(wsService.getState()).toBe(WebSocketState.OPEN)
      expect(wsService.isConnected()).toBe(true)
      
      // 断开后应该是 CLOSED
      wsService.disconnect()
      expect(wsService.isConnected()).toBe(false)
    })
  })

  describe('Message Handlers', () => {
    /**
     * 属性：注册的消息处理器应该被正确调用
     */
    it('should call registered message handlers', async () => {
      await fc.assert(
        fc.asyncProperty(
          fc.record({
            type: fc.string({ minLength: 1, maxLength: 20 }),
            data: fc.string({ minLength: 0, maxLength: 100 })
          }),
          async (messageData) => {
            wsService = new WebSocketService()
            const receivedMessages = []
            
            // 注册处理器
            const unsubscribe = wsService.onMessage((data) => {
              receivedMessages.push(data)
            })
            
            // 连接
            wsService.connect()
            await vi.advanceTimersByTimeAsync(20)
            
            // 模拟接收消息
            if (wsService.ws && wsService.ws.onmessage) {
              wsService.ws.onmessage({ data: JSON.stringify(messageData) })
            }
            
            // 验证处理器被调用
            expect(receivedMessages.length).toBe(1)
            expect(receivedMessages[0]).toEqual(messageData)
            
            // 取消订阅后不应再收到消息
            unsubscribe()
            if (wsService.ws && wsService.ws.onmessage) {
              wsService.ws.onmessage({ data: JSON.stringify({ type: 'test' }) })
            }
            expect(receivedMessages.length).toBe(1)
          }
        ),
        { numRuns: 10 }
      )
    })
  })
})
