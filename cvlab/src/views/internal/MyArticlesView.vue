<template>
  <div class="my-articles-view">
    <header class="section-header">
      <div class="container">
        <div class="header-top">
          <el-button text @click="goBack" class="back-btn">
            <el-icon>
              <ArrowLeft />
            </el-icon>
            {{ t('profile.title') }}
          </el-button>
        </div>
        <div class="header-main">
          <div class="header-text">
            <h1>{{ t('myArticles.title') }}</h1>
            <p>{{ t('myArticles.description') }}</p>
          </div>
          <div class="header-actions">
            <el-button type="primary" @click="createNewArticle">
              <el-icon>
                <Plus />
              </el-icon>
              {{ t('community.sections.articles.actions.create') }}
            </el-button>
          </div>
        </div>
      </div>
    </header>

    <section class="articles-content">
      <div class="container">
        <!-- 筛选标签 -->
        <div class="filter-tabs">
          <el-radio-group v-model="statusFilter" @change="handleFilterChange">
            <el-radio-button value="">{{ t('myArticles.filters.all') }}</el-radio-button>
            <el-radio-button value="published">{{ t('myArticles.filters.published') }}</el-radio-button>
            <el-radio-button value="draft">{{ t('myArticles.filters.draft') }}</el-radio-button>
          </el-radio-group>
        </div>

        <!-- 加载状态 - 骨架屏 -->
        <div v-if="loading" class="loading-container">
          <div class="skeleton-article" v-for="i in 4" :key="i">
            <div class="skeleton-cover shimmer"></div>
            <div class="skeleton-content">
              <div class="skeleton-header">
                <div class="skeleton-title shimmer"></div>
                <div class="skeleton-tag shimmer"></div>
              </div>
              <div class="skeleton-text shimmer"></div>
              <div class="skeleton-meta">
                <div class="skeleton-info shimmer"></div>
                <div class="skeleton-info shimmer"></div>
              </div>
            </div>
          </div>
        </div>

        <!-- 空状态 -->
        <div v-else-if="articles.length === 0" class="empty-state">
          <div class="empty-icon">
            <el-icon :size="60">
              <Document />
            </el-icon>
          </div>
          <h3>{{ t('myArticles.emptyState.title') }}</h3>
          <p>{{ t('myArticles.emptyState.description') }}</p>
          <el-button type="primary" @click="createNewArticle">
            {{ t('myArticles.emptyState.action') }}
          </el-button>
        </div>

        <!-- 文章列表 -->
        <div v-else class="articles-list">
          <div v-for="article in articles" :key="article.id" class="article-item">
            <div class="article-cover" v-if="article.cover_image && article.cover_image.image">
              <img :src="article.cover_image.image" :alt="article.title" />
            </div>
            <div class="article-info">
              <div class="article-header">
                <h3 @click="viewArticle(article)">{{ article.title }}</h3>
                <el-tag :type="article.status === 'published' ? 'success' : 'info'" size="small">
                  {{ article.status === 'published' ? t('myArticles.filters.published') : t('myArticles.filters.draft')
                  }}
                </el-tag>
              </div>
              <p class="article-summary">{{ article.summary || '暂无摘要' }}</p>
              <div class="article-meta">
                <span class="meta-item">
                  <el-icon>
                    <Calendar />
                  </el-icon>
                  {{ formatDate(article.created_at) }}
                </span>
                <span class="meta-item meta-view" v-if="article.status === 'published'">
                  <el-icon>
                    <View />
                  </el-icon>
                  {{ article.view_count || 0 }}
                </span>
                <span class="meta-item meta-like" v-if="article.status === 'published'">
                  <HandThumbUpIcon class="hero-icon" />
                  {{ article.like_count || 0 }}
                </span>
                <span class="meta-item" v-if="article.status === 'published'">
                  <el-icon>
                    <Star />
                  </el-icon>
                  {{ article.favorite_count || 0 }}
                </span>
              </div>
            </div>
            <div class="article-actions">
              <el-button text type="primary" @click="editArticle(article)">
                <el-icon>
                  <Edit />
                </el-icon>
                {{ t('myArticles.actions.edit') }}
              </el-button>
              <el-button v-if="article.status === 'draft'" text type="success" @click="publishArticle(article)">
                <el-icon>
                  <Promotion />
                </el-icon>
                {{ t('myArticles.actions.publish') }}
              </el-button>
              <el-button text type="danger" @click="confirmDelete(article)">
                <el-icon>
                  <Delete />
                </el-icon>
                {{ t('myArticles.actions.delete') }}
              </el-button>
            </div>
          </div>

          <!-- 分页 -->
          <div class="pagination-container">
            <el-pagination :pager-count="5" background layout="prev, pager, next, total" :total="totalArticles" :page-size="pageSize"
              :current-page="currentPage" @current-change="handlePageChange" />
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import 'element-plus/es/components/message-box/style/css'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft, Plus, Document, Calendar, View, Star, Edit, Delete, Promotion } from '@element-plus/icons-vue'
import { HandThumbUpIcon } from '@heroicons/vue/24/outline'
import { getMyArticles, updateArticle, deleteArticle } from '@/services/articles'

const { t } = useI18n()
const router = useRouter()

// 状态
const loading = ref(false)
const articles = ref([])
const statusFilter = ref('')
const currentPage = ref(1)
const pageSize = ref(10)
const totalArticles = ref(0)

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  if (Number.isNaN(date.getTime())) return '-'
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

// 获取文章列表
let listRequest = 0
const fetchArticles = async () => {
  const request = ++listRequest
  loading.value = true
  try {
    const response = await getMyArticles({
      page: currentPage.value,
      pageSize: pageSize.value,
      status: statusFilter.value || undefined
    })
    if (request !== listRequest) return
    articles.value = response.results
    totalArticles.value = response.count
  } catch (error) {
    if (request !== listRequest) return
    if (error.response?.status === 404 && currentPage.value > 1) {
      currentPage.value = 1
      return fetchArticles()
    }
    ElMessage.error('获取文章列表失败')
  } finally {
    if (request === listRequest) loading.value = false
  }
}

// 筛选变化
const handleFilterChange = () => {
  currentPage.value = 1
  fetchArticles()
}

// 分页变化
const handlePageChange = (page) => {
  currentPage.value = page
  fetchArticles()
}

// 返回个人中心
const goBack = () => router.push('/community/profile')

// 创建新文章
const createNewArticle = () => router.push('/community/articles/create')

// 查看文章
const viewArticle = (article) => router.push(`/community/articles/${article.id}`)

// 编辑文章
const editArticle = (article) => router.push(`/community/articles/edit/${article.id}`)

// 发布文章
const publishArticle = async (article) => {
  try {
    await updateArticle(article.id, { status: 'published' })
    ElMessage.success(t('myArticles.publishSuccess'))
    if (statusFilter.value === 'draft' && articles.value.length === 1 && currentPage.value > 1) currentPage.value--
    await fetchArticles()
  } catch (error) {
  }
}

// 确认删除
const confirmDelete = (article) => {
  ElMessageBox.confirm(
    t('myArticles.deleteConfirm.message'),
    t('myArticles.deleteConfirm.title'),
    {
      confirmButtonText: t('common.delete'),
      cancelButtonText: t('common.cancel'),
      type: 'warning'
    }
  ).then(async () => {
    try {
      await deleteArticle(article.id)
      ElMessage.success(t('myArticles.deleteConfirm.success'))
      if (articles.value.length === 1 && currentPage.value > 1) currentPage.value--
      await fetchArticles()
    } catch (error) {
    }
  }).catch(() => { })
}

// 初始化
onMounted(() => {
  fetchArticles()
})
</script>

<style lang="scss" scoped>
.my-articles-view {
  width: 100%;
}

.section-header {
  background: linear-gradient(120deg, var(--primary-color), var(--secondary-color));
  padding: 50px 0 40px;
  color: white;

  .container {
    text-align: center;
  }

  .header-top {
    margin-bottom: 15px;
    text-align: left;
  }

  .back-btn {
    color: rgba(255, 255, 255, 0.8);
    padding: 0;

    &:hover {
      color: white;
    }
  }

  .header-main {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 16px;
  }

  .header-text {
    text-align: center;

    h1 {
      font-size: 2.2rem;
      margin-bottom: 1rem;
      font-weight: 700;
      text-align: center;
    }

    p {
      font-size: 1.1rem;
      max-width: 800px;
      margin: 0 auto;
      opacity: 0.9;
      text-align: center;
    }
  }

  .header-actions {
    display: flex;
    justify-content: center;
  }
}

.articles-content {
  padding: 40px 0;

  .filter-tabs {
    margin-bottom: 30px;
  }

  .loading-container {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  // 骨架屏动画
  @keyframes shimmer {
    0% {
      background-position: -200% 0;
    }

    100% {
      background-position: 200% 0;
    }
  }

  .shimmer {
    background: linear-gradient(90deg, #f0f0f0 25%, #e8e8e8 50%, #f0f0f0 75%);
    background-size: 200% 100%;
    animation: shimmer 1.5s infinite;
    border-radius: 4px;
  }

  .skeleton-article {
    display: flex;
    gap: 20px;
    padding: 20px;
    background: white;
    border-radius: 12px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);

    .skeleton-cover {
      width: 160px;
      height: 100px;
      border-radius: 8px;
      flex-shrink: 0;
    }

    .skeleton-content {
      flex: 1;
      min-width: 0;
    }

    .skeleton-header {
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 10px;
    }

    .skeleton-title {
      height: 22px;
      width: 60%;
    }

    .skeleton-tag {
      height: 20px;
      width: 50px;
      border-radius: 10px;
    }

    .skeleton-text {
      height: 14px;
      margin-bottom: 12px;
    }

    .skeleton-meta {
      display: flex;
      gap: 16px;
    }

    .skeleton-info {
      height: 14px;
      width: 80px;
    }
  }

  .empty-state {
    text-align: center;
    padding: 60px 20px;
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);

    .empty-icon {
      color: #ccc;
      margin-bottom: 20px;
    }

    h3 {
      font-size: 1.5rem;
      margin-bottom: 10px;
      color: #333;
    }

    p {
      color: #666;
      margin-bottom: 25px;
    }
  }

  .articles-list {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .article-item {
    display: flex;
    gap: 20px;
    padding: 20px;
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
    transition: box-shadow 0.3s;

    &:hover {
      box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
    }

    .article-cover {
      flex-shrink: 0;
      width: 160px;
      height: 100px;
      border-radius: 6px;
      overflow: hidden;

      img {
        width: 100%;
        height: 100%;
        object-fit: cover;
      }
    }

    .article-info {
      flex: 1;
      min-width: 0;

      .article-header {
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 8px;

        h3 {
          font-size: 1.1rem;
          margin: 0;
          cursor: pointer;
          color: #333;

          &:hover {
            color: var(--primary-color);
          }
        }
      }

      .article-summary {
        color: #666;
        font-size: 14px;
        line-height: 1.5;
        margin-bottom: 10px;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
      }

      .article-meta {
        display: flex;
        gap: 20px;
        color: #999;
        font-size: 13px;

        .meta-item {
          display: flex;
          align-items: center;
          gap: 4px;

          .hero-icon {
            width: 1em;
            height: 1em;
            stroke-width: 2;
          }
        }
      }
    }

    .article-actions {
      display: flex;
      flex-direction: column;
      gap: 8px;
      flex-shrink: 0;
      width: 80px;

      .el-button {
        justify-content: flex-start;
        width: 100%;
        margin: 0;
      }
    }
  }

  .pagination-container {
    margin-top: 30px;
    display: flex;
    justify-content: center;
  }
}

@media (max-width: 768px) {
  .section-header {
    padding: 40px 0 30px;
    text-align: center;

    .header-top {
      display: flex;
      justify-content: flex-start;
      margin-bottom: 12px;
    }

    .header-main {
      flex-direction: column;
      align-items: center;
      gap: 16px;
    }

    .header-text {
      text-align: center;
    }

    .header-actions {
      width: 100%;
      display: flex;
      justify-content: center;

      .el-button {
        width: 100%;
        max-width: 280px;
      }
    }

    h1 {
      font-size: 1.6rem;
    }

    p {
      font-size: 1rem;
      margin-left: auto;
      margin-right: auto;
    }
  }

  .article-item {
    flex-direction: row;
    align-items: flex-start;
    gap: 12px;
    padding: 16px;

    .article-cover {
      width: 140px;
      height: 92px;
      display: none;
    }

    .article-info {
      flex: 1;
      min-width: 0;

      .article-header {
        flex-wrap: wrap;
        align-items: flex-start;
      }

      .article-meta {
        flex-wrap: wrap;
        gap: 8px 12px;

        .meta-item {
          min-width: 0;
          white-space: nowrap;
        }
      }
    }

    .article-actions {
      flex-direction: column;
      flex-wrap: nowrap;
      width: 88px;
      gap: 8px;
      justify-content: flex-start;
      align-self: stretch;

      .el-button {
        width: 100%;
        justify-content: center;
      }
    }
  }
}
</style>
