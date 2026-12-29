/**
 * WebSocket 服务
 * 提供实时通知的 WebSocket 连接管理
 * 
 */
import { getToken } from './api'

/**
 * WebSocket 连接状态枚举
 */
export const WebSocketState = {
  CONNECTING: 0,
  OPEN: 1,
  CLOSING: 2,
  CLOSED: 3
}

/**
 * WebSocket 服务类
 * 实现连接、断开、自动重连逻辑
 */
class WebSocketService {
  constructor() {
    this.ws = null
    this.url = null
    this.reconnectAttempts = 0
    this.maxReconnectAttempts = 5
    this.reconnectDelay = 3000 // 初始重连延迟 3 秒
    this.maxReconnectDelay = 30000 // 最大重连延迟 30 秒
    this.reconnectTimer = null
    this.messageHandlers = new Set()
    this.connectionHandlers = new Set()
    this.errorHandlers = new Set()
    this.isManualClose = false
    this.instanceId = Math.random().toString(36).substring(2, 11) // 实例标识

    // 全局清理：确保只有一个实例在运行
    if (window._websocketService) {
      window._websocketService.forceDisconnect()
    }
    window._websocketService = this
  }

  /**
   * 获取 WebSocket URL
   * @returns {string} WebSocket URL
   */
  getWebSocketUrl() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const host = process.env.VUE_APP_WS_HOST || window.location.host
    const token = getToken()

    if (!token) {
      throw new Error('未找到认证 Token')
    }

    return `${protocol}//${host}/ws/?token=${encodeURIComponent(token)}`
  }

  /**
   * 建立 WebSocket 连接
   * @returns {boolean} 是否成功发起连接
   */
  connect() {
    // 如果已经连接或正在连接，不重复连接
    if (this.ws && (this.ws.readyState === WebSocketState.OPEN ||
      this.ws.readyState === WebSocketState.CONNECTING)) {
      return false
    }

    const token = getToken()

    if (!token) {
      return false
    }

    this.isManualClose = false
    clearTimeout(this.reconnectTimer)
    this.reconnectTimer = null

    try {
      this.url = this.getWebSocketUrl()
      this.ws = new WebSocket(this.url)
      this._setupEventHandlers()
      return true
    } catch (error) {
      this._notifyError(error)
      return false
    }
  }

  /**
   * 设置 WebSocket 事件处理器
   * @private
   */
  _setupEventHandlers() {
    const socket = this.ws
    socket.onopen = () => {
      if (socket !== this.ws) return
      this.reconnectAttempts = 0
      this._notifyConnection(true)
    }

    socket.onclose = (event) => {
      if (socket !== this.ws) return
      this.ws = null
      this._notifyConnection(false)

      // 非手动关闭且有有效 token 时尝试重连
      if (!this.ws && !this.isManualClose && ![4001, 4002].includes(event.code) && getToken()) {
        this._scheduleReconnect()
      }
    }

    socket.onerror = (error) => {
      if (socket !== this.ws) return
      this._notifyError(error)
    }

    socket.onmessage = (event) => {
      if (socket !== this.ws) return
      try {
        const data = JSON.parse(event.data)
        this._notifyMessage(data)
      } catch (error) {
      }
    }
  }

  /**
   * 安排重连
   * @private
   */
  _scheduleReconnect() {
    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      this._notifyError(new Error('达到最大重连次数'))
      return
    }

    // 清除之前的重连定时器
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer)
    }

    // 计算重连延迟（指数退避）
    const delay = Math.min(
      this.reconnectDelay * Math.pow(2, this.reconnectAttempts),
      this.maxReconnectDelay
    )

    this.reconnectTimer = setTimeout(() => {
      this.reconnectTimer = null
      // 重连前检查是否还有有效的 token
      const token = getToken()
      if (!token) {
        return
      }

      this.reconnectAttempts++
      this.connect()
    }, delay)
  }

  /**
   * 断开 WebSocket 连接
   */
  disconnect() {
    this.isManualClose = true

    // 清除重连定时器
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer)
      this.reconnectTimer = null
    }

    if (this.ws) {
      const socket = this.ws
      this.ws = null
      socket.close(1000, '用户主动断开')
      this._notifyConnection(false)
    }

    this.reconnectAttempts = 0
  }

  /**
   * 强制断开连接（用于清理旧实例）
   * 与 disconnect() 的区别是会立即清理所有资源，不触发任何回调
   */
  forceDisconnect() {
    this.isManualClose = true

    // 清除重连定时器
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer)
      this.reconnectTimer = null
    }

    // 清除所有事件处理器
    this.messageHandlers.clear()
    this.connectionHandlers.clear()
    this.errorHandlers.clear()

    // 关闭 WebSocket 连接
    if (this.ws) {
      // 移除所有事件监听器，防止触发回调
      this.ws.onopen = null
      this.ws.onclose = null
      this.ws.onerror = null
      this.ws.onmessage = null

      try {
        this.ws.close(1000, '实例被替换')
      } catch (error) {
      }
      this.ws = null
    }

    this.reconnectAttempts = 0
  }

  /**
   * 停止重连尝试
   */
  stopReconnecting() {
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer)
      this.reconnectTimer = null
    }
    this.reconnectAttempts = 0
  }

  /**
   * 发送消息
   * @param {Object} data 要发送的数据
   * @returns {boolean} 是否发送成功
   */
  send(data) {
    if (!this.ws || this.ws.readyState !== WebSocketState.OPEN) {
      return false
    }

    try {
      this.ws.send(JSON.stringify(data))
      return true
    } catch (error) {
      return false
    }
  }

  /**
   * 获取当前连接状态
   * @returns {number} WebSocket 状态码
   */
  getState() {
    return this.ws ? this.ws.readyState : WebSocketState.CLOSED
  }

  /**
   * 检查是否已连接
   * @returns {boolean} 是否已连接
   */
  isConnected() {
    return !!(this.ws && this.ws.readyState === WebSocketState.OPEN)
  }

  /**
   * 注册消息处理器
   * @param {Function} handler 消息处理函数
   * @returns {Function} 取消注册的函数
   */
  onMessage(handler) {
    this.messageHandlers.add(handler)
    return () => this.messageHandlers.delete(handler)
  }

  /**
   * 注册连接状态处理器
   * @param {Function} handler 连接状态处理函数
   * @returns {Function} 取消注册的函数
   */
  onConnection(handler) {
    this.connectionHandlers.add(handler)
    return () => this.connectionHandlers.delete(handler)
  }

  /**
   * 注册错误处理器
   * @param {Function} handler 错误处理函数
   * @returns {Function} 取消注册的函数
   */
  onError(handler) {
    this.errorHandlers.add(handler)
    return () => this.errorHandlers.delete(handler)
  }

  /**
   * 通知所有消息处理器
   * @param {Object} data 消息数据
   * @private
   */
  _notifyMessage(data) {
    this.messageHandlers.forEach(handler => {
      try {
        handler(data)
      } catch (error) {
      }
    })
  }

  /**
   * 通知所有连接状态处理器
   * @param {boolean} connected 是否已连接
   * @private
   */
  _notifyConnection(connected) {
    this.connectionHandlers.forEach(handler => {
      try {
        handler(connected)
      } catch (error) {
      }
    })
  }

  /**
   * 通知所有错误处理器
   * @param {Error} error 错误对象
   * @private
   */
  _notifyError(error) {
    this.errorHandlers.forEach(handler => {
      try {
        handler(error)
      } catch (err) {
      }
    })
  }

  /**
   * 重置重连计数
   */
  resetReconnectAttempts() {
    this.reconnectAttempts = 0
  }

  /**
   * 获取重连尝试次数
   * @returns {number} 重连尝试次数
   */
  getReconnectAttempts() {
    return this.reconnectAttempts
  }

  /**
   * 获取最大重连次数
   * @returns {number} 最大重连次数
   */
  getMaxReconnectAttempts() {
    return this.maxReconnectAttempts
  }
}

// 创建单例实例
const websocketService = new WebSocketService()

export default websocketService
export { WebSocketService }
