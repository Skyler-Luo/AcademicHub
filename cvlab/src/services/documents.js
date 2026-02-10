/**
 * 文档资源 API 服务
 * 提供文档的 CRUD 操作、上传、下载等功能
 */
import { apiClient, parsePaginatedResponse, buildQueryParams } from './api'

/**
 * 允许的文件类型映射
 */
export const FILE_TYPES = {
  // 图片
  'image/jpeg': { label: '图片 (JPG)', icon: 'Picture', color: '#67C23A', category: 'image' },
  'image/png': { label: '图片 (PNG)', icon: 'Picture', color: '#67C23A', category: 'image' },
  'image/gif': { label: '图片 (GIF)', icon: 'Picture', color: '#67C23A', category: 'image' },
  'image/webp': { label: '图片 (WebP)', icon: 'Picture', color: '#67C23A', category: 'image' },
  
  // 文档
  'application/pdf': { label: 'PDF 文档', icon: 'Document', color: '#E6A23C', category: 'pdf' },
  'application/msword': { label: 'Word 文档', icon: 'Document', color: '#409EFF', category: 'word' },
  'application/vnd.openxmlformats-officedocument.wordprocessingml.document': { label: 'Word 文档', icon: 'Document', color: '#409EFF', category: 'word' },
  'application/vnd.ms-excel': { label: 'Excel 表格', icon: 'Document', color: '#67C23A', category: 'excel' },
  'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': { label: 'Excel 表格', icon: 'Document', color: '#67C23A', category: 'excel' },
  'application/vnd.ms-powerpoint': { label: 'PPT 演示', icon: 'Document', color: '#F56C6C', category: 'ppt' },
  'application/vnd.openxmlformats-officedocument.presentationml.presentation': { label: 'PPT 演示', icon: 'Document', color: '#F56C6C', category: 'ppt' },
  
  // 文本
  'text/plain': { label: '文本文件', icon: 'Document', color: '#909399', category: 'text' },
  'text/markdown': { label: 'Markdown', icon: 'Document', color: '#909399', category: 'text' }
}

/**
 * 文件类型分类（用于筛选）
 */
export const FILE_CATEGORIES = {
  'image': { label: '图片', mimeTypes: ['image/jpeg', 'image/png', 'image/gif', 'image/webp'] },
  'pdf': { label: 'PDF 文档', mimeTypes: ['application/pdf'] },
  'word': { label: 'Word 文档', mimeTypes: ['application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'] },
  'excel': { label: 'Excel 表格', mimeTypes: ['application/vnd.ms-excel', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'] },
  'ppt': { label: 'PowerPoint', mimeTypes: ['application/vnd.ms-powerpoint', 'application/vnd.openxmlformats-officedocument.presentationml.presentation'] },
  'text': { label: '文本文件', mimeTypes: ['text/plain', 'text/markdown'] }
}

/**
 * 允许的 MIME 类型列表
 */
export const ALLOWED_MIME_TYPES = Object.keys(FILE_TYPES)

/**
 * 最大文件大小 (50MB)
 */
export const MAX_FILE_SIZE = 50 * 1024 * 1024

/**
 * 获取文档列表
 * @param {Object} options 查询参数
 * @param {number} options.page 页码
 * @param {number} options.pageSize 每页数量
 * @param {string} options.search 搜索关键词
 * @param {Array<string>} options.fileTypes 文件类型列表（MIME 类型数组）
 * @param {string} options.ordering 排序字段
 * @returns {Promise<Object>} 分页文档列表
 */
export async function getDocuments(options = {}) {
  const { page = 1, pageSize = 12, search, fileTypes, ordering = '-upload_time' } = options
  
  const params = {
    page,
    page_size: pageSize,
    ordering
  }
  
  if (search) {
    params.search = search
  }
  
  // 如果有多个文件类型，需要特殊处理
  if (fileTypes && fileTypes.length > 0) {
    // Django filter 支持 file_type__in 查询
    // 但由于 DRF 的 filterset_fields 限制，我们需要发送多个 file_type 参数
    // 或者在后端修改为支持 __in 查询
    // 这里先使用第一个类型作为筛选（临时方案）
    params.file_type = fileTypes[0]
  }
  
  const response = await apiClient.get('/documents/', { params })
  
  // 如果有多个文件类型，在前端进行二次过滤
  let result = parsePaginatedResponse(response)
  if (fileTypes && fileTypes.length > 1) {
    result.results = result.results.filter(doc => fileTypes.includes(doc.file_type))
    result.count = result.results.length
  }
  
  return result
}

/**
 * 获取文档详情
 * @param {number} id 文档 ID
 * @returns {Promise<Object>} 文档详情
 */
export async function getDocument(id) {
  const response = await apiClient.get(`/documents/${id}/`)
  return response.data
}


/**
 * 上传文档
 * @param {File} file 文件对象
 * @param {string} description 文件描述
 * @param {Function} onProgress 上传进度回调
 * @returns {Promise<Object>} 上传的文档信息
 */
export async function uploadDocument(file, description = '', onProgress = null) {
  const formData = new FormData()
  formData.append('file', file)
  const normalizedDescription = typeof description === 'string' ? description.trim() : ''
  formData.append('description', normalizedDescription)

  const config = {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  }

  if (onProgress) {
    config.onUploadProgress = (progressEvent) => {
      const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total)
      onProgress(percent)
    }
  }

  const response = await apiClient.post('/documents/', formData, config)
  return response.data
}

/**
 * 更新文档信息
 * @param {number} id 文档 ID
 * @param {Object} data 更新数据
 * @returns {Promise<Object>} 更新后的文档
 */
export async function updateDocument(id, data) {
  const response = await apiClient.patch(`/documents/${id}/`, data)
  return response.data
}

/**
 * 删除文档
 * @param {number} id 文档 ID
 * @returns {Promise<void>}
 */
export async function deleteDocument(id) {
  await apiClient.delete(`/documents/${id}/`)
}

/**
 * 获取文档下载链接
 * @param {number} id 文档 ID
 * @returns {string} 下载 URL
 */
export function getDownloadUrl(id) {
  const baseURL = process.env.VUE_APP_API_BASE || '/api'
  return `${baseURL}/documents/${id}/download/`
}

/**
 * 下载文档
 * @param {number} id 文档 ID
 * @param {string} filename 文件名
 */
export async function downloadDocument(id, filename) {
  const response = await apiClient.get(`/documents/${id}/download/`, {
    responseType: 'blob'
  })
  
  // 创建下载链接
  const url = window.URL.createObjectURL(new Blob([response.data]))
  const link = document.createElement('a')
  link.href = url
  link.setAttribute('download', filename || 'download')
  document.body.appendChild(link)
  link.click()
  link.remove()
  window.URL.revokeObjectURL(url)
}

/**
 * 验证文件类型
 * @param {File} file 文件对象
 * @returns {boolean} 是否为允许的类型
 */
export function validateFileType(file) {
  return ALLOWED_MIME_TYPES.includes(file.type)
}

/**
 * 验证文件大小
 * @param {File} file 文件对象
 * @returns {boolean} 是否在允许的大小范围内
 */
export function validateFileSize(file) {
  return file.size <= MAX_FILE_SIZE
}

/**
 * 获取文件类型信息
 * @param {string} mimeType MIME 类型
 * @returns {Object} 类型信息
 */
export function getFileTypeInfo(mimeType) {
  return FILE_TYPES[mimeType] || { 
    label: '文件', 
    icon: 'Document', 
    color: '#909399',
    category: 'other'
  }
}

/**
 * 格式化文件大小
 * @param {number} bytes 字节数
 * @returns {string} 格式化后的大小
 */
export function formatFileSize(bytes) {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

/**
 * 获取文件名（不含路径）
 * @param {string} filePath 文件路径
 * @returns {string} 文件名
 */
export function getFileName(filePath) {
  if (!filePath) return ''
  return filePath.split('/').pop()
}
