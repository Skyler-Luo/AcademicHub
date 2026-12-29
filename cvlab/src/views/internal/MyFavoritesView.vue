<template>
  <div class="my-favorites-view">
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
        <h1>{{ t('myFavorites.title') }}</h1>
        <p>{{ t('myFavorites.description') }}</p>
      </div>
    </header>

    <section class="favorites-content">
      <div class="container">
        <!-- 加载状态 - 骨架屏 -->
        <div v-if="loading" class="loading-container">
          <div class="skeleton-favorite" v-for="i in 4" :key="i">
            <div class="skeleton-cover shimmer"></div>
            <div class="skeleton-content">
              <div class="skeleton-title shimmer"></div>
              <div class="skeleton-text shimmer"></div>
              <div class="skeleton-meta">
                <div class="skeleton-avatar shimmer"></div>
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
              <Star />
            </el-icon>
          </div>
          <h3>{{ t('myFavorites.emptyState.title') }}</h3>
          <p>{{ t('myFavorites.emptyState.description') }}</p>
          <el-button type="primary" @click="goToArticles">
            {{ t('myFavorites.emptyState.action') }}
          </el-button>
        </div>

        <!-- 收藏列表 -->
        <div v-else class="favorites-list">
          <div v-for="article in articles" :key="article.id" class="favorite-item">
            <div class="article-cover" v-if="article.cover_image && article.cover_image.image">
              <img :src="article.cover_image.image" :alt="article.title" />
            </div>
            <div class="article-info">
              <h3 @click="viewArticle(article)">{{ article.title }}</h3>
              <p class="article-summary">{{ article.summary || '暂无摘要' }}</p>
              <div class="article-meta">
                <span class="meta-item author">
                  <el-avatar :size="20" :src="article.author?.avatar">
                    {{ getAuthorInitial(article.author) }}
                  </el-avatar>
                  {{ article.author?.username || '未知作者' }}
                </span>
                <span class="meta-item">
                  <el-icon>
                    <Calendar />
                  </el-icon>
                  {{ formatDate(article.created_at) }}
                </span>
                <span class="meta-item">
                  <el-icon>
                    <View />
                  </el-icon>
                  {{ article.view_count || 0 }}
                </span>
                <span class="meta-item">
                  <HandThumbUpIcon class="hero-icon" />
                  {{ article.like_count || 0 }}
                </span>
                <span class="meta-item">
                  <el-icon>
                    <Star />
                  </el-icon>
                  {{ article.favorite_count || 0 }}
                </span>
              </div>
            </div>
            <div class="article-actions">
              <el-button text type="warning" :loading="removingId === article.id" :disabled="removingId !== null" @click="unfavorite(article)">
                <el-icon>
                  <StarFilled />
                </el-icon>
                {{ t('myFavorites.unfavorite') }}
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
import { ElMessage } from 'element-plus'
import { ArrowLeft, Star, StarFilled, Calendar, View, ChatDotRound, Promotion } from '@element-plus/icons-vue'
import { HandThumbUpIcon } from '@heroicons/vue/24/outline'
import { getFavorites, removeFavorite } from '@/services/articles'

const { t } = useI18n()
const router = useRouter()

const getAuthorInitial = (author) => {
  const name = author?.username || author?.name || ''
  return (name.charAt(0) || 'U').toUpperCase()
}

// 状态
const loading = ref(false)
const articles = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const totalArticles = ref(0)

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN', { year: 'numeric', month: 'short', day: 'numeric' })
}

// 获取收藏列表
let listRequest = 0
const fetchFavorites = async () => {
  const request = ++listRequest
  loading.value = true
  try {
    const response = await getFavorites({
      page: currentPage.value,
      pageSize: pageSize.value
    })
    if (request !== listRequest) return
    articles.value = response.results
    totalArticles.value = response.count
  } catch (error) {
    if (request !== listRequest) return
    if (error.response?.status === 404 && currentPage.value > 1) {
      currentPage.value = 1
      return fetchFavorites()
    }
    ElMessage.error('获取收藏列表失败')
  } finally {
    if (request === listRequest) loading.value = false
  }
}

// 分页变化
const handlePageChange = (page) => {
  currentPage.value = page
  fetchFavorites()
}

// 取消后重取当前页，补齐下一页的条目；末页清空时回到上一页。
const removingId = ref(null)
const unfavorite = async (article) => {
  if (removingId.value !== null) return
  removingId.value = article.id
  try {
    const result = await removeFavorite(article.id)
    if (!result.favorited) {
      ElMessage.success(t('myFavorites.unfavoriteSuccess'))
      if (articles.value.length === 1 && currentPage.value > 1) currentPage.value--
    }
    await fetchFavorites()
  } catch {
    // 请求失败保留原列表，供重试。
  } finally {
    removingId.value = null
  }
}

// 导航
const goBack = () => router.push('/community/profile')
const goToArticles = () => router.push('/community/articles')
const viewArticle = (article) => router.push(`/community/articles/${article.id}`)

// 初始化
onMounted(() => {
  fetchFavorites()
})
</script>

<style lang="scss" scoped>
.my-favorites-view {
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

.favorites-content {
  padding: 40px 0;
  background-color: var(--internal-bg-color);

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

  .skeleton-favorite {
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

    .skeleton-title {
      height: 22px;
      width: 70%;
      margin-bottom: 10px;
    }

    .skeleton-text {
      height: 14px;
      margin-bottom: 12px;
    }

    .skeleton-meta {
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .skeleton-avatar {
      width: 24px;
      height: 24px;
      border-radius: 50%;
    }

    .skeleton-info {
      height: 14px;
      width: 70px;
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

  .favorites-list {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .favorite-item {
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

      h3 {
        font-size: 1.1rem;
        margin: 0 0 8px;
        cursor: pointer;
        color: #333;

        &:hover {
          color: var(--primary-color);
        }
      }

      .article-summary {
        color: #666;
        font-size: 14px;
        line-height: 1.5;
        margin-bottom: 10px;
        display: -webkit-box;
        -webkit-line-clamp: 2;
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

          &.author {
            gap: 8px;
            color: #666;
          }
        }
      }
    }

    .article-actions {
      flex-shrink: 0;
      display: flex;
      align-items: center;
    }
  }

  .pagination-container {
    margin-top: 30px;
    display: flex;
    justify-content: center;
  }
}

@media (max-width: 768px) {
  .section-header h1 {
    font-size: 1.6rem;
  }

  .favorites-list .favorite-item {
    flex-direction: column;

    .article-cover {
      width: 100%;
      height: 150px;
    }

    .article-info .article-meta {
      flex-wrap: wrap;
      gap: 10px;
    }
  }
}
</style>
