/**
 * 文章 API 服务
 * 提供文章的 CRUD 操作、点赞、收藏等功能
 */
import { apiClient, parsePaginatedResponse, buildQueryParams } from './api'

// 与文章接口的作者或超级用户编辑权限保持一致。
export function canEditArticle(article, user) {
  return !!(article && user && (user.is_superuser || (user.id != null && user.id === article.author?.id)))
}

/**
 * 获取文章列表
 * @param {Object} options 查询参数
 * @param {number} options.page 页码
 * @param {number} options.pageSize 每页数量
 * @param {string} options.search 搜索关键词
 * @param {number} options.category 分类 ID
 * @param {string} options.tags 标签 ID 列表（逗号分隔）
 * @param {string} options.status 状态 (draft/published)
 * @param {string} options.ordering 排序字段
 * @returns {Promise<Object>} 分页文章列表
 */
export async function getArticles(options = {}) {
  const { page = 1, pageSize = 8, search, category, tags, status, ordering } = options
  const params = buildQueryParams({
    page,
    page_size: pageSize,
    search,
    category,
    tags,
    status,
    ordering
  })
  const response = await apiClient.get('/articles/', { params })
  return parsePaginatedResponse(response)
}

/**
 * 获取文章详情
 * @param {number|string} id 文章 ID 或 slug
 * @returns {Promise<Object>} 文章详情
 */
export async function getArticle(id, { countView = true } = {}) {
  const url = `/articles/${id}/`
  const response = await apiClient.get(countView ? url : url + 'info/', {
    params: { include_comments: false }
  })
  return response.data
}

/**
 * 创建文章
 * @param {Object} data 文章数据
 * @param {string} data.title 标题
 * @param {string} data.body Markdown 正文
 * @param {string} data.summary 摘要
 * @param {number} data.category 分类 ID
 * @param {string} data.status 状态 (draft/published)
 * @returns {Promise<Object>} 创建的文章
 */
export async function createArticle(data) {
  const response = await apiClient.post('/articles/', data)
  return response.data
}

/**
 * 更新文章
 * @param {number} id 文章 ID
 * @param {Object} data 更新数据
 * @returns {Promise<Object>} 更新后的文章
 */
export async function updateArticle(id, data) {
  const response = await apiClient.patch(`/articles/${id}/`, data)
  return response.data
}

/**
 * 删除文章
 * @param {number} id 文章 ID
 * @returns {Promise<void>}
 */
export async function deleteArticle(id) {
  await apiClient.delete(`/articles/${id}/`)
}

/**
 * 点赞/取消点赞文章
 * @param {number} id 文章 ID
 * @returns {Promise<Object>} 包含 liked 状态和 like_count
 */
export async function likeArticle(id) {
  const response = await apiClient.post(`/articles/${id}/like/`)
  return response.data
}

export async function removeFavorite(id) {
  const response = await apiClient.delete(`/articles/${id}/favorite/`)
  return response.data
}

/**
 * 收藏/取消收藏文章
 * @param {number} id 文章 ID
 * @returns {Promise<Object>} 包含 favorited 状态和 favorite_count
 */
export async function favoriteArticle(id) {
  const response = await apiClient.post(`/articles/${id}/favorite/`)
  return response.data
}

/**
 * 获取当前用户的文章列表
 * @param {Object} options 查询参数
 * @param {number} options.page 页码
 * @param {number} options.pageSize 每页数量
 * @param {string} options.status 状态筛选 (draft/published)
 * @returns {Promise<Object>} 分页文章列表
 */
export async function getMyArticles(options = {}) {
  const { page = 1, pageSize = 8, status } = options
  const params = buildQueryParams({
    page,
    page_size: pageSize,
    status
  })
  const response = await apiClient.get('/articles/my/', { params })
  return parsePaginatedResponse(response)
}

/**
 * 获取收藏的文章列表
 * @param {Object} options 查询参数
 * @param {number} options.page 页码
 * @param {number} options.pageSize 每页数量
 * @returns {Promise<Object>} 分页文章列表
 */
export async function getFavorites(options = {}) {
  const { page = 1, pageSize = 8 } = options
  const params = buildQueryParams({
    page,
    page_size: pageSize
  })
  const response = await apiClient.get('/articles/favorites/', { params })
  return parsePaginatedResponse(response)
}

/**
 * 获取文章分类列表
 * @returns {Promise<Array>} 分类列表
 */
export async function getCategories() {
  const response = await apiClient.get('/articles/categories/')
  return response.data
}

/**
 * 创建文章分类
 * @param {{ title: string }} payload 分类数据
 * @returns {Promise<Object>} 新建分类
 */
export async function createCategory(payload) {
  const response = await apiClient.post('/articles/categories/', payload)
  return response.data
}

export async function uploadArticleCover(file) {
  const data = new FormData()
  data.append('file', file)
  const response = await apiClient.post('/articles/cover-images/', data, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
  return response.data
}

/**
 * 上传文章图片
 * @param {File} file 图片文件
 * @returns {Promise<Object>} 包含图片 URL
 */
export async function uploadArticleImage(file) {

  const formData = new FormData()
  formData.append('image', file)
  const response = await apiClient.post('/articles/upload-image/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
  return response.data
}

/**
 * 获取标签列表
 * @param {Object} options 查询参数
 * @param {number} options.page 页码
 * @param {number} options.pageSize 每页数量
 * @returns {Promise<Array>} 标签列表
 */
export async function getTags(options = {}) {
  const { page, pageSize } = options
  const params = buildQueryParams({
    page,
    page_size: pageSize
  })
  try {
    const response = await apiClient.get('/articles/tags/', { params })
    
    // TagViewSet 设置了 pagination_class = None，所以直接返回数组
    const tags = response.data
    
    // 确保返回的是数组格式
    if (Array.isArray(tags)) {
      // 标签格式：{ id: number, text: string }
      return tags.map(tag => ({
        id: tag.id,
        text: tag.text,
        name: tag.text  // 兼容字段
      }))
    }
    
    return []
  } catch (error) {
    // 如果获取失败，返回空数组，避免页面崩溃
    return []
  }
}
