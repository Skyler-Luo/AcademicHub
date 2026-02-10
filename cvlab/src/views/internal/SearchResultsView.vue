<template>
  <div class="search-results-view">
    <header class="search-header">
      <div class="container">
        <h1>{{ t('search.results.title') }}</h1>
        <div class="search-bar">
          <el-input
            v-model="searchKeyword"
            :placeholder="t('search.placeholder')"
            size="large"
            clearable
            @keyup.enter="handleSearch"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
            <template #append>
              <el-button :icon="Search" @click="handleSearch" />
            </template>
          </el-input>
        </div>
        <div class="search-filters">
          <el-radio-group v-model="searchType" @change="handleSearch">
            <el-radio-button value="">{{ t('search.types.all') }}</el-radio-button>
            <el-radio-button value="article">{{ t('search.types.article') }}</el-radio-button>
            <el-radio-button value="document">{{ t('search.types.document') }}</el-radio-button>
          </el-radio-group>
        </div>
      </div>
    </header>

    <section class="search-content">
      <div class="container">
        <!-- 加载状态 - 骨架屏 -->
        <div v-if="loading" class="loading-state">
          <div class="skeleton-result-item" v-for="i in 5" :key="i">
            <div class="skeleton-icon shimmer"></div>
            <div class="skeleton-content">
              <div class="skeleton-title shimmer"></div>
              <div class="skeleton-text shimmer"></div>
              <div class="skeleton-meta">
                <div class="skeleton-tag shimmer"></div>
                <div class="skeleton-info shimmer"></div>
              </div>
            </div>
          </div>
        </div>

        <!-- 搜索结果 -->
        <template v-else-if="hasResults">
          <div class="results-summary">
            <span>{{ t('search.results.count', { count: totalCount }) }}</span>
          </div>

          <!-- 文章结果 -->
          <div v-if="results.articles && results.articles.length > 0" class="result-section">
            <h2 class="section-title">
              <el-icon><Document /></el-icon>
              {{ t('search.results.articles') }}
              <el-tag size="small">{{ results.articles.length }}</el-tag>
            </h2>
            <div class="result-list">
              <div 
                v-for="article in results.articles" 
                :key="article.id"
                class="result-item article-item"
                @click="goToArticle(article.id)"
              >
                <div class="item-content">
                  <h3 class="item-title" v-html="highlightKeyword(article.title)"></h3>
                  <p class="item-summary" v-html="highlightKeyword(article.summary || '')"></p>
                  <div class="item-meta">
                    <span class="meta-author">
                      <el-icon><User /></el-icon>
                      {{ article.author?.username || '未知作者' }}
                    </span>
                    <span class="meta-date">
                      <el-icon><Calendar /></el-icon>
                      {{ formatDate(article.created_at) }}
                    </span>
                    <span class="meta-views">
                      <el-icon><View /></el-icon>
                      {{ article.view_count || 0 }}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 资源结果 -->
          <div v-if="results.documents && results.documents.length > 0" class="result-section">
            <h2 class="section-title">
              <el-icon><Folder /></el-icon>
              {{ t('search.results.documents') }}
              <el-tag size="small" type="success">{{ results.documents.length }}</el-tag>
            </h2>
            <div class="result-list">
              <div 
                v-for="doc in results.documents" 
                :key="doc.id"
                class="result-item document-item"
                @click="goToResources"
              >
                <div class="item-icon">
                  <el-icon :size="24"><Document /></el-icon>
                </div>
                <div class="item-content">
                  <h3 class="item-title" v-html="highlightKeyword(doc.title)"></h3>
                  <p class="item-summary" v-html="highlightKeyword(doc.description || '')"></p>
                  <div class="item-meta">
                    <el-tag size="small">{{ doc.file_type || '文档' }}</el-tag>
                    <span class="meta-date">
                      <el-icon><Calendar /></el-icon>
                      {{ formatDate(doc.uploaded_at) }}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>

        </template>

        <!-- 无结果 -->
        <div v-else class="empty-state">
          <el-empty :description="t('search.noResults')">
            <template #image>
              <el-icon :size="80" color="#c0c4cc"><Search /></el-icon>
            </template>
          </el-empty>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { 
  Search, Document, Folder, 
  User, Calendar, View 
} from '@element-plus/icons-vue'
import { globalSearch } from '@/services/search'

const { t } = useI18n()
const route = useRoute()
const router = useRouter()

// 状态
const searchKeyword = ref('')
const searchType = ref('')
const results = ref({
  articles: [],
  documents: []
})
const loading = ref(false)

// 计算属性
const hasResults = computed(() => {
  return (results.value.articles?.length > 0) ||
         (results.value.documents?.length > 0)
})

const totalCount = computed(() => {
  return (results.value.articles?.length || 0) +
         (results.value.documents?.length || 0)
})

// 初始化
onMounted(() => {
  // 从 URL 参数获取搜索条件
  searchKeyword.value = route.query.q || ''
  searchType.value = route.query.type || ''
  
  if (searchKeyword.value) {
    performSearch()
  }
})

// 监听路由变化
watch(() => route.query, (newQuery) => {
  searchKeyword.value = newQuery.q || ''
  searchType.value = newQuery.type || ''
  if (searchKeyword.value) {
    performSearch()
  }
}, { deep: true })

// 执行搜索
const handleSearch = () => {
  if (!searchKeyword.value.trim()) return
  
  // 更新 URL
  router.push({
    path: '/community/search',
    query: {
      q: searchKeyword.value,
      type: searchType.value || undefined
    }
  })
}

// 实际搜索逻辑
const performSearch = async () => {
  loading.value = true
  
  try {
    const data = await globalSearch({
      q: searchKeyword.value,
      type: searchType.value || undefined,
      pageSize: 50
    })
    
    results.value = {
      articles: data.articles || [],
      documents: data.documents || []
    }
  } catch (error) {
    results.value = { articles: [], documents: [] }
  } finally {
    loading.value = false
  }
}

// 高亮关键词
const highlightKeyword = (text) => {
  if (!searchKeyword.value || !text) return text
  const regex = new RegExp(`(${escapeRegExp(searchKeyword.value)})`, 'gi')
  return text.replace(regex, '<mark>$1</mark>')
}

// 转义正则特殊字符
const escapeRegExp = (string) => {
  return string.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
}

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN')
}

// 获取状态类型
const getStatusType = (status) => {
  const typeMap = {
    planning: 'info',
    active: 'success',
    completed: '',
    paused: 'warning'
  }
  return typeMap[status] || 'info'
}

// 获取状态文本
const getStatusText = (status) => {
  const textMap = {
    planning: '规划中',
    active: '进行中',
    completed: '已完成',
    paused: '暂停'
  }
  return textMap[status] || status
}

// 导航方法
const goToArticle = (id) => {
  router.push(`/community/articles/${id}`)
}

const goToResources = () => {
  router.push('/community/resources')
}
</script>


<style lang="scss" scoped>
.search-results-view {
  width: 100%;
  min-height: 100vh;
  background-color: #f5f7fa;
}

.search-header {
  background: linear-gradient(120deg, var(--primary-color), var(--secondary-color));
  padding: 60px 0 40px;
  color: white;
  text-align: center;

  h1 {
    font-size: 2rem;
    margin-bottom: 24px;
    font-weight: 700;
  }

  .search-bar {
    max-width: 600px;
    margin: 0 auto 20px;
  }

  .search-filters {
    margin-top: 16px;
    
    :deep(.el-radio-button__inner) {
      background: rgba(255, 255, 255, 0.2);
      border-color: rgba(255, 255, 255, 0.3);
      color: white;
      
      &:hover {
        background: rgba(255, 255, 255, 0.3);
      }
    }
    
    :deep(.el-radio-button__original-radio:checked + .el-radio-button__inner) {
      background: white;
      color: var(--primary-color);
      border-color: white;
    }
  }
}

.search-content {
  padding: 40px 0;
}

.container {
  max-width: 900px;
  margin: 0 auto;
  padding: 0 20px;
}

.loading-state {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

// 骨架屏动画
@keyframes shimmer {
  0% { background-position: -200% 0; }
  100% { background-position: 200% 0; }
}

.shimmer {
  background: linear-gradient(90deg, #f0f0f0 25%, #e8e8e8 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: 4px;
}

.skeleton-result-item {
  display: flex;
  gap: 16px;
  padding: 20px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);

  .skeleton-icon {
    width: 48px;
    height: 48px;
    border-radius: 8px;
    flex-shrink: 0;
  }

  .skeleton-content {
    flex: 1;
    min-width: 0;
  }

  .skeleton-title {
    height: 20px;
    width: 60%;
    margin-bottom: 10px;
  }

  .skeleton-text {
    height: 14px;
    margin-bottom: 12px;
  }

  .skeleton-meta {
    display: flex;
    gap: 12px;
    align-items: center;
  }

  .skeleton-tag {
    height: 20px;
    width: 50px;
    border-radius: 10px;
  }

  .skeleton-info {
    height: 14px;
    width: 80px;
  }
}

.results-summary {
  margin-bottom: 24px;
  color: var(--text-color-secondary);
  font-size: 14px;
}

.result-section {
  margin-bottom: 32px;

  .section-title {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 18px;
    font-weight: 600;
    margin-bottom: 16px;
    color: var(--text-color);
    
    .el-icon {
      color: var(--primary-color);
    }
    
    .el-tag {
      margin-left: auto;
    }
  }
}

.result-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.result-item {
  background: white;
  border-radius: 12px;
  padding: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
  display: flex;
  gap: 16px;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  }

  .item-icon {
    flex-shrink: 0;
    width: 48px;
    height: 48px;
    border-radius: 8px;
    background: rgba(var(--primary-color-rgb), 0.1);
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--primary-color);
  }

  .item-content {
    flex: 1;
    min-width: 0;
  }

  .item-title {
    font-size: 16px;
    font-weight: 600;
    color: var(--text-color);
    margin: 0 0 8px;
    
    :deep(mark) {
      background-color: rgba(var(--primary-color-rgb), 0.2);
      color: var(--primary-color);
      padding: 0 2px;
      border-radius: 2px;
    }
  }

  .item-summary {
    font-size: 14px;
    color: var(--text-color-secondary);
    margin: 0 0 12px;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
    
    :deep(mark) {
      background-color: rgba(var(--primary-color-rgb), 0.2);
      color: var(--primary-color);
      padding: 0 2px;
      border-radius: 2px;
    }
  }

  .item-meta {
    display: flex;
    align-items: center;
    gap: 16px;
    font-size: 13px;
    color: var(--text-color-secondary);

    span {
      display: flex;
      align-items: center;
      gap: 4px;
    }

    .el-icon {
      font-size: 14px;
    }
  }
}

.empty-state {
  background: white;
  border-radius: 12px;
  padding: 60px 20px;
  text-align: center;
}

// 响应式
@media (max-width: 768px) {
  .search-header {
    padding: 40px 0 30px;

    h1 {
      font-size: 1.5rem;
    }
  }

  .search-content {
    padding: 20px 0;
  }

  .result-item {
    padding: 16px;
    
    .item-meta {
      flex-wrap: wrap;
      gap: 8px;
    }
  }
}
</style>
