<template>
    <div class="articles-view">
        <header class="section-header">
            <div class="container">
                <h1>{{ t('community.sections.articles.title') }}</h1>
                <p>{{ t('community.sections.articles.longDescription') }}</p>
                <div class="header-actions">
                    <el-button type="primary" @click="createNewArticle">
                        <el-icon>
                            <Plus />
                        </el-icon>
                        {{ t('community.sections.articles.actions.create') }}
                    </el-button>
                </div>
            </div>
        </header>

        <section class="articles-content">
            <div class="container">
                <div class="articles-filters">
                    <el-input v-model="searchQuery" :placeholder="t('community.sections.articles.filters.search')"
                        clearable class="search-input" @keyup.enter="handleSearch" @clear="handleSearch">
                        <template #prefix>
                            <el-icon>
                                <Search />
                            </el-icon>
                        </template>
                    </el-input>
                    <el-select v-model="categoryFilter" :placeholder="t('community.sections.articles.filters.category')"
                        clearable @change="handleFilterChange">
                        <el-option v-for="category in categories" :key="category.id" :label="category.title"
                            :value="category.id" />
                    </el-select>
                    <el-select v-model="tagFilter"
                        :placeholder="t('community.sections.articles.filters.tags') || '选择标签'" multiple collapse-tags
                        collapse-tags-tooltip clearable @change="handleFilterChange" class="tag-select">
                        <el-option v-for="tag in tags" :key="tag.id" :label="tag.text" :value="tag.id" />
                    </el-select>
                    <el-select v-model="sortBy" :placeholder="t('community.sections.articles.filters.sort')"
                        @change="handleFilterChange">
                        <el-option v-for="option in sortOptions" :key="option.value" :label="option.label"
                            :value="option.value" />
                    </el-select>
                </div>

                <!-- 加载状态 - 骨架屏 -->
                <div v-if="loading" class="loading-container">
                    <div class="skeleton-list-item" v-for="i in 4" :key="i">
                        <div class="skeleton-cover shimmer"></div>
                        <div class="skeleton-content">
                            <div class="skeleton-title shimmer"></div>
                            <div class="skeleton-text shimmer"></div>
                            <div class="skeleton-text short shimmer"></div>
                            <div class="skeleton-meta">
                                <div class="skeleton-avatar shimmer"></div>
                                <div class="skeleton-info shimmer"></div>
                                <div class="skeleton-tag shimmer"></div>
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
                    <h3>{{ t('community.sections.articles.emptyState.title') }}</h3>
                    <p>{{ t('community.sections.articles.emptyState.description') }}</p>
                    <el-button type="primary" @click="createNewArticle">
                        {{ t('community.sections.articles.emptyState.action') }}
                    </el-button>
                </div>

                <!-- 文章列表 -->
                <div v-else class="articles-list">
                    <article-card v-for="article in articles" :key="article.id" :article="article"
                        @click="viewArticle(article)" />

                    <div class="pagination-container">
                        <el-pagination :pager-count="5" background layout="prev, pager, next, total" :total="totalArticles"
                            :page-size="pageSize" :current-page="currentPage" @current-change="handlePageChange" />
                    </div>
                </div>
            </div>
        </section>
    </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Plus, Search, Document } from '@element-plus/icons-vue'
import ArticleCard from '@/components/internal/ArticleCard.vue'
import { getArticles, getCategories, getTags } from '@/services/articles'

const { t } = useI18n()
const router = useRouter()

// 状态
const loading = ref(false)
const articles = ref([])
const categories = ref([])
const tags = ref([])
const searchQuery = ref('')
const categoryFilter = ref('')
const tagFilter = ref([])
const sortBy = ref('-created_at')
const currentPage = ref(1)
const pageSize = ref(8)
const totalArticles = ref(0)

// 排序选项
const sortOptions = computed(() => [
    { value: '-created_at', label: t('community.sections.articles.sortOptions.latest') },
    { value: '-like_count', label: t('community.sections.articles.sortOptions.popular') },
    { value: '-view_count', label: t('community.sections.articles.sortOptions.mostViewed') || '最多浏览' },
])

// 获取文章列表
let listRequest = 0
const fetchArticles = async () => {
    const request = ++listRequest
    loading.value = true
    try {
        const response = await getArticles({
            page: currentPage.value,
            pageSize: pageSize.value,
            search: searchQuery.value || undefined,
            category: categoryFilter.value || undefined,
            tags: tagFilter.value.length > 0 ? tagFilter.value.join(',') : undefined,
            ordering: sortBy.value,
            status: 'published'  // 只显示已发布的文章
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
        ElMessage.error('获取文章列表失败，请稍后重试')
    } finally {
        if (request === listRequest) loading.value = false
    }
}

// 获取分类列表
const fetchCategories = async () => {
    try {
        const response = await getCategories()
        categories.value = response
    } catch (error) {
    }
}

// 获取标签列表
const fetchTags = async () => {
    try {
        const response = await getTags()
        tags.value = response
    } catch (error) {
    }
}

// 搜索处理
const handleSearch = () => {
    currentPage.value = 1
    fetchArticles()
}

// 筛选变化处理
const handleFilterChange = () => {
    currentPage.value = 1
    fetchArticles()
}

// 分页处理
const handlePageChange = (page) => {
    currentPage.value = page
    fetchArticles()
    window.scrollTo({ top: 0, behavior: 'smooth' })
}

// 创建新文章
const createNewArticle = () => {
    router.push('/community/articles/create')
}

// 查看文章详情
const viewArticle = (article) => {
    router.push(`/community/articles/${article.id}`)
}

// 初始化
onMounted(() => {
    fetchArticles()
    fetchCategories()
    fetchTags()
})
</script>

<style lang="scss" scoped>
.articles-view {
    width: 100%;
}

.section-header {
    background: linear-gradient(120deg, var(--primary-color), var(--secondary-color));
    padding: 50px 0 40px;
    color: white;

    .container {
        text-align: center;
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
        margin: 0 auto 1.5rem;
        opacity: 0.9;
        text-align: center;
    }

    .header-actions {
        display: flex;
        justify-content: center;
        margin-top: 20px;
    }
}

.articles-content {
    padding: 40px 0;
    background-color: var(--internal-bg-color);

    .articles-filters {
        display: flex;
        gap: 15px;
        margin-bottom: 30px;
        flex-wrap: wrap;

        .search-input {
            flex: 1;
            min-width: 200px;
        }

        .el-select {
            width: 180px;
        }

        .tag-select {
            width: 220px;
        }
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

    .skeleton-list-item {
        display: flex;
        gap: 20px;
        padding: 20px;
        background: white;
        border-radius: 12px;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);

        .skeleton-cover {
            width: 180px;
            height: 120px;
            border-radius: 8px;
            flex-shrink: 0;
        }

        .skeleton-content {
            flex: 1;
            min-width: 0;
        }

        .skeleton-title {
            height: 24px;
            width: 70%;
            margin-bottom: 12px;
        }

        .skeleton-text {
            height: 16px;
            margin-bottom: 10px;

            &.short {
                width: 50%;
            }
        }

        .skeleton-meta {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-top: 16px;
        }

        .skeleton-avatar {
            width: 32px;
            height: 32px;
            border-radius: 50%;
        }

        .skeleton-info {
            height: 14px;
            width: 100px;
        }

        .skeleton-tag {
            height: 20px;
            width: 60px;
            border-radius: 10px;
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
            max-width: 500px;
            margin-left: auto;
            margin-right: auto;
        }
    }

    .articles-list {
        display: flex;
        flex-direction: column;
        gap: 20px;
    }

    .pagination-container {
        margin-top: 40px;
        display: flex;
        justify-content: center;
    }
}

@media (max-width: 768px) {
    .section-header {
        padding: 40px 0 30px;
        text-align: center;

        h1 {
            font-size: 1.8rem;
        }

        p {
            font-size: 1rem;
            margin-left: auto;
            margin-right: auto;
        }
    }

    .articles-content {
        padding: 30px 0;
    }

    .articles-filters {
        flex-direction: column;

        .el-select,
        .tag-select {
            width: 100% !important;
        }
    }
}
</style>
