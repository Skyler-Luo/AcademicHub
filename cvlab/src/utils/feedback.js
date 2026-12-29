/**
 * 操作反馈消息提示工具
 * 统一处理各种操作的反馈消息
 */
import 'element-plus/es/components/notification/style/css'
import { Loading } from '@element-plus/icons-vue'
import 'element-plus/es/components/message-box/style/css'
import { ElMessage, ElNotification, ElMessageBox } from 'element-plus'

/**
 * 成功消息提示
 * @param {string} message - 消息内容
 * @param {object} options - 额外配置
 */
export function showSuccess(message, options = {}) {
  ElMessage({
    message,
    type: 'success',
    duration: 2000,
    showClose: true,
    ...options
  })
}

/**
 * 错误消息提示
 * @param {string} message - 消息内容
 * @param {object} options - 额外配置
 */
export function showError(message, options = {}) {
  ElMessage({
    message,
    type: 'error',
    duration: 3000,
    showClose: true,
    ...options
  })
}

/**
 * 警告消息提示
 * @param {string} message - 消息内容
 * @param {object} options - 额外配置
 */
export function showWarning(message, options = {}) {
  ElMessage({
    message,
    type: 'warning',
    duration: 3000,
    showClose: true,
    ...options
  })
}

/**
 * 信息消息提示
 * @param {string} message - 消息内容
 * @param {object} options - 额外配置
 */
export function showInfo(message, options = {}) {
  ElMessage({
    message,
    type: 'info',
    duration: 2000,
    showClose: true,
    ...options
  })
}

/**
 * 加载中消息提示
 * @param {string} message - 消息内容
 * @returns {object} - 返回消息实例，可调用 close() 关闭
 */
export function showLoading(message = '加载中...') {
  return ElMessage({
    message,
    type: 'info',
    duration: 0,
    showClose: false,
    icon: Loading
  })
}

/**
 * 通知提示（右上角）
 * @param {string} title - 标题
 * @param {string} message - 消息内容
 * @param {string} type - 类型：success, warning, info, error
 * @param {object} options - 额外配置
 */
export function showNotification(title, message, type = 'info', options = {}) {
  ElNotification({
    title,
    message,
    type,
    duration: 4500,
    position: 'top-right',
    ...options
  })
}

/**
 * 确认对话框
 * @param {string} message - 消息内容
 * @param {string} title - 标题
 * @param {object} options - 额外配置
 * @returns {Promise}
 */
export function showConfirm(message, title = '提示', options = {}) {
  return ElMessageBox.confirm(message, title, {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning',
    ...options
  })
}

/**
 * 删除确认对话框
 * @param {string} itemName - 要删除的项目名称
 * @returns {Promise}
 */
export function confirmDelete(itemName = '此项') {
  return showConfirm(
    `确定要删除${itemName}吗？此操作不可恢复。`,
    '删除确认',
    {
      confirmButtonText: '删除',
      confirmButtonClass: 'el-button--danger',
      type: 'error'
    }
  )
}

/**
 * 操作结果反馈
 * 根据操作类型显示对应的成功消息
 * @param {string} action - 操作类型
 * @param {string} itemName - 操作对象名称
 */
export function showActionResult(action, itemName = '') {
  const messages = {
    create: `${itemName}创建成功`,
    update: `${itemName}更新成功`,
    delete: `${itemName}删除成功`,
    save: `${itemName}保存成功`,
    submit: `${itemName}提交成功`,
    publish: `${itemName}发布成功`,
    upload: `${itemName}上传成功`,
    download: `${itemName}下载已开始`,
    copy: '已复制到剪贴板',
    like: '点赞成功',
    unlike: '已取消点赞',
    favorite: '收藏成功',
    unfavorite: '已取消收藏',
    follow: '关注成功',
    unfollow: '已取消关注',
    share: '分享链接已复制',
    login: '登录成功',
    logout: '已退出登录',
    register: '注册成功',
    send: '发送成功',
    mark_read: '已标记为已读',
    mark_all_read: '已全部标记为已读'
  }

  const message = messages[action] || `${action}成功`
  showSuccess(message)
}

/**
 * API 错误处理
 * 根据错误类型显示对应的错误消息
 * @param {Error} error - 错误对象
 * @param {string} defaultMessage - 默认错误消息
 */
export function handleApiError(error, defaultMessage = '操作失败，请稍后重试') {
  let message = defaultMessage

  if (error.response) {
    const { status, data } = error.response
    
    switch (status) {
      case 400:
        message = data?.detail || data?.message || '请求参数错误'
        break
      case 401:
        message = '登录已过期，请重新登录'
        break
      case 403:
        message = '您没有权限执行此操作'
        break
      case 404:
        message = '请求的资源不存在'
        break
      case 409:
        message = data?.detail || '数据冲突，请刷新后重试'
        break
      case 413:
        message = '上传的文件过大'
        break
      case 422:
        message = data?.detail || '数据验证失败'
        break
      case 429:
        message = '请求过于频繁，请稍后再试'
        break
      case 500:
        message = '服务器错误，请稍后重试'
        break
      case 502:
      case 503:
      case 504:
        message = '服务暂时不可用，请稍后重试'
        break
      default:
        message = data?.detail || data?.message || defaultMessage
    }
  } else if (error.request) {
    message = '网络连接失败，请检查网络'
  } else if (error.message) {
    message = error.message
  }

  showError(message)
  return message
}

/**
 * 表单验证错误提示
 * @param {string} fieldName - 字段名称
 */
export function showValidationError(fieldName) {
  showWarning(`请正确填写${fieldName}`)
}

/**
 * 网络状态提示
 */
export function showNetworkStatus(online) {
  if (online) {
    showSuccess('网络已恢复')
  } else {
    showWarning('网络连接已断开')
  }
}

export default {
  showSuccess,
  showError,
  showWarning,
  showInfo,
  showLoading,
  showNotification,
  showConfirm,
  confirmDelete,
  showActionResult,
  handleApiError,
  showValidationError,
  showNetworkStatus
}
