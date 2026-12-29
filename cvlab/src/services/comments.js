/**
 * 评论 API 服务
 * 提供评论的 CRUD 操作、点赞、图片上传等功能
 */
import { apiClient, parsePaginatedResponse, buildQueryParams } from './api'

/**
 * 获取文章评论列表
 * @param {Object} options 查询参数
 * @param {number} options.article_id 文章 ID（推荐）
 * @param {number} options.article 文章 ID（兼容旧字段）
 * @param {number} options.page 页码
 * @param {number} options.pageSize 每页数量
 * @returns {Promise<Object>} 分页评论列表
 */
export async function getComments(options = {}) {
  const { article_id, article, page = 1, pageSize = 20, focus } = options
  const params = buildQueryParams({
    article_id: article_id ?? article,
    page: focus ? undefined : page,
    focus,
    page_size: pageSize
  })
  const response = await apiClient.get('/comments/', { params })
  return { ...parsePaginatedResponse(response), page: response.data.page || page }
}


/**
 * 创建评论
 * @param {Object} data 评论数据
 * @param {number} data.article 文章 ID
 * @param {string} data.content 评论内容 (Markdown)
 * @param {number} data.parent 父评论 ID (回复时)
 * @returns {Promise<Object>} 创建的评论
 */
export async function createComment(data) {
  const response = await apiClient.post('/comments/', data)
  return response.data
}

/**
 * 删除评论
 * @param {number} id 评论 ID
 * @returns {Promise<void>}
 */
export async function deleteComment(id) {
  await apiClient.delete(`/comments/${id}/`)
}

/**
 * 点赞/取消点赞评论
 * @param {number} id 评论 ID
 * @returns {Promise<Object>} 包含 liked 状态和 like_count
 */
export async function likeComment(id) {
  const response = await apiClient.post(`/comments/${id}/like/`)
  return response.data
}

// 点赞接口会切换状态，同一条评论的上次请求完成前不再次切换。
export async function toggleCommentLike(comment) {
  if (comment.likePending) return
  comment.likePending = true
  try {
    const result = await likeComment(comment.id)
    comment.is_liked = result.liked
    comment.like_count = result.like_count
  } finally {
    comment.likePending = false
  }
}

/**
 * 上传评论图片
 * @param {File} file 图片文件
 * @returns {Promise<Object>} 包含图片 URL 和 ID
 */
export async function uploadCommentImage(file) {
  const formData = new FormData()
  formData.append('image', file)
  const response = await apiClient.post('/comments/images/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
  return response.data
}

/**
 * 获取评论详情
 * @param {number} id 评论 ID
 * @returns {Promise<Object>} 评论详情
 */
export async function getComment(id) {
  const response = await apiClient.get(`/comments/${id}/`)
  return response.data
}
