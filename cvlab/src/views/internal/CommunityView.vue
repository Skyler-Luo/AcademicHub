<template>
    <div class="community-view">
        <header class="community-header">
            <div class="container">
                <h1>{{ t('community.title') }}</h1>
                <p>{{ t('community.description') }}</p>
            </div>
        </header>

        <section class="dashboard-content">
            <div class="container">
                <!-- 统计卡片 -->
                <DashboardStats :stats="stats" :loading="statsLoading" />

                <div class="dashboard-grid">
                    <!-- 左侧：快捷入口 + 热门文章 -->
                    <div class="dashboard-main">
                        <!-- 快捷入口 -->
                        <div class="quick-links-section">
                            <h2 class="section-title"><span class="title-text">{{ t('dashboard.quickLinks.title')
                                    }}</span></h2>
                            <div class="quick-links-grid">
                                <router-link to="/community/articles" class="quick-link-card">
                                    <div class="card-icon articles">
                                        <el-icon>
                                            <Document />
                                        </el-icon>
                                    </div>
                                    <div class="card-content">
                                        <h3>{{ t('community.sections.articles.title') }}</h3>
                                        <p>{{ t('community.sections.articles.description') }}</p>
                                    </div>
                                </router-link>

                                <router-link to="/community/resources" class="quick-link-card">
                                    <div class="card-icon resources">
                                        <el-icon>
                                            <Folder />
                                        </el-icon>
                                    </div>
                                    <div class="card-content">
                                        <h3>{{ t('community.sections.resources.title') }}</h3>
                                        <p>{{ t('community.sections.resources.description') }}</p>
                                    </div>
                                </router-link>

                                <router-link to="/community/calendar" class="quick-link-card">
                                    <div class="card-icon calendar">
                                        <el-icon>
                                            <Calendar />
                                        </el-icon>
                                    </div>
                                    <div class="card-content">
                                        <h3>{{ t('community.sections.calendar.title') }}</h3>
                                        <p>{{ t('community.sections.calendar.description') }}</p>
                                    </div>
                                </router-link>

                                <router-link to="/community/analytics" class="quick-link-card">
                                    <div class="card-icon analytics">
                                        <el-icon>
                                            <TrendCharts />
                                        </el-icon>
                                    </div>
                                    <div class="card-content">
                                        <h3>{{ t('analytics.title') }}</h3>
                                        <p>{{ t('analytics.description') }}</p>
                                    </div>
                                </router-link>

                                <router-link to="/community/profile" class="quick-link-card">
                                    <div class="card-icon profile">
                                        <el-icon>
                                            <User />
                                        </el-icon>
                                    </div>
                                    <div class="card-content">
                                        <h3>{{ t('profile.title') }}</h3>
                                        <p>{{ t('profile.description') }}</p>
                                    </div>
                                </router-link>
                            </div>
                        </div>

                        <!-- 热门文章 -->
                        <div class="hot-articles-section">
                            <h2 class="section-title">
                                <el-icon>
                                    <TrendCharts />
                                </el-icon>
                                <span class="title-text">{{ t('dashboard.hotArticles.title') }}</span>
                            </h2>
                            <div v-if="hotArticlesLoading" class="loading-skeleton">
                                <div class="skeleton-hot-item" v-for="i in 5" :key="i">
                                    <div class="skeleton-rank shimmer"></div>
                                    <div class="skeleton-content">
                                        <div class="skeleton-title shimmer"></div>
                                        <div class="skeleton-meta shimmer"></div>
                                    </div>
                                </div>
                            </div>
                            <div v-else-if="hotArticles.length > 0" class="hot-articles-list">
                                <div v-for="(article, index) in hotArticles" :key="article.id" class="hot-article-item"
                                    @click="goToArticle(article.id)">
                                    <span class="rank" :class="{ top: index < 3 }">{{ index + 1 }}</span>
                                    <div class="article-info">
                                        <h4 class="article-title">{{ article.title }}</h4>
                                        <div class="article-meta">
                                            <span>
                                                <el-icon>
                                                    <View />
                                                </el-icon>
                                                {{ article.view_count || 0 }} {{ t('dashboard.hotArticles.views') }}
                                            </span>
                                            <span>
                                                <HandThumbUpIcon class="hero-icon" />
                                                {{ article.like_count || 0 }} {{ t('dashboard.hotArticles.likes') }}
                                            </span>
                                        </div>
                                    </div>
                                </div>
                            </div>
                            <el-empty v-else description="暂无热门文章" :image-size="60" />
                        </div>
                    </div>

                    <!-- 右侧：活跃成员 + 最新动态 -->
                    <div class="dashboard-sidebar">
                        <!-- 活跃成员 -->
                        <div class="active-users-section">
                            <h2 class="section-title">
                                <el-icon>
                                    <UserFilled />
                                </el-icon>
                                <span class="title-text">{{ t('dashboard.activeUsers.title') }}</span>
                            </h2>
                            <div v-if="activeUsersLoading" class="loading-skeleton">
                                <div class="skeleton-user-item" v-for="i in 5" :key="i">
                                    <div class="skeleton-avatar shimmer"></div>
                                    <div class="skeleton-user-info">
                                        <div class="skeleton-name shimmer"></div>
                                        <div class="skeleton-stats shimmer"></div>
                                    </div>
                                </div>
                            </div>
                            <div v-else-if="activeUsers.length > 0" class="active-users-list">
                                <div v-for="user in activeUsers" :key="user.id" class="active-user-item">
                                    <el-avatar :size="40" :src="user.avatar">
                                        {{ user.username?.charAt(0).toUpperCase() }}
                                    </el-avatar>
                                    <div class="user-info">
                                        <span class="username">{{ user.username }}</span>
                                        <span class="user-stats">
                                            近 30 天 {{ Number(user.article_count ?? 0) }} 篇 | 总计 {{
                                                Number(user.total_article_count ?? user.article_count ?? 0) }} 篇
                                        </span>
                                    </div>
                                </div>
                            </div>
                            <el-empty v-else description="暂无活跃成员" :image-size="60" />
                        </div>

                        <!-- 最新动态 -->
                        <div class="recent-activities-section">
                            <h2 class="section-title">
                                <el-icon>
                                    <Bell />
                                </el-icon>
                                <span class="title-text">{{ t('dashboard.recentActivities.title') }}</span>
                            </h2>
                            <div v-if="activitiesLoading" class="loading-skeleton">
                                <div class="skeleton-activity-item" v-for="i in 5" :key="i">
                                    <div class="skeleton-avatar small shimmer"></div>
                                    <div class="skeleton-activity-content">
                                        <div class="skeleton-text shimmer"></div>
                                        <div class="skeleton-time shimmer"></div>
                                    </div>
                                </div>
                            </div>
                            <div v-else-if="recentActivities.length > 0" class="activities-list">
                                <div v-for="activity in recentActivities" :key="activity.id" class="activity-item">
                                    <el-avatar :size="32" :src="activity.user?.avatar">
                                        {{ activity.user?.username?.charAt(0).toUpperCase() }}
                                    </el-avatar>
                                    <div class="activity-content">
                                        <p>
                                            <strong>{{ activity.user?.username }}</strong>
                                            {{ getActivityText(activity.type) }}
                                            <span class="activity-target">{{ activity.target_title }}</span>
                                        </p>
                                        <span class="activity-time">{{ formatTime(activity.created_at) }}</span>
                                    </div>
                                </div>
                            </div>
                            <el-empty v-else description="暂无最新动态" :image-size="60" />
                        </div>
                    </div>
                </div>
            </div>
        </section>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import {
    Document, Folder, Reading, Calendar, User,
    TrendCharts, View, UserFilled, Bell
} from '@element-plus/icons-vue'
import { HandThumbUpIcon } from '@heroicons/vue/24/outline'
import DashboardStats from '@/components/internal/DashboardStats.vue'
import { getDashboardStats, getHotArticles, getActiveUsers, getRecentActivities } from '@/services/search'

const { t } = useI18n()
const router = useRouter()

// 状态
const stats = ref({
    articles: 0,
    comments: 0,
    users: 0,
    resources: 0
})
const hotArticles = ref([])
const activeUsers = ref([])
const recentActivities = ref([])

// 加载状态
const statsLoading = ref(true)
const hotArticlesLoading = ref(true)
const activeUsersLoading = ref(true)
const activitiesLoading = ref(true)

// 加载数据
onMounted(async () => {
    await Promise.all([
        loadStats(),
        loadHotArticles(),
        loadActiveUsers(),
        loadRecentActivities()
    ])
})

const loadStats = async () => {
    try {
        const data = await getDashboardStats()
        stats.value = {
            articles: data.article_count || 0,
            comments: data.comment_count || 0,
            users: data.user_count || 0,
            resources: data.document_count || 0
        }
    } catch (error) {
    } finally {
        statsLoading.value = false
    }
}

const loadHotArticles = async () => {
    try {
        const data = await getHotArticles(10)
        hotArticles.value = data || []
    } catch (error) {
    } finally {
        hotArticlesLoading.value = false
    }
}

const loadActiveUsers = async () => {
    try {
        const data = await getActiveUsers(5)
        activeUsers.value = data || []
    } catch (error) {
    } finally {
        activeUsersLoading.value = false
    }
}

const loadRecentActivities = async () => {
    try {
        const data = await getRecentActivities(10)
        recentActivities.value = data || []
    } catch (error) {
    } finally {
        activitiesLoading.value = false
    }
}

// 获取活动文本
const getActivityText = (type) => {
    const textMap = {
        article: t('dashboard.recentActivities.published'),
        comment: t('dashboard.recentActivities.commented'),
        document: t('dashboard.recentActivities.uploaded')
    }
    return textMap[type] || ''
}

// 格式化时间
const formatTime = (dateStr) => {
    if (!dateStr) return ''
    const date = new Date(dateStr)
    const now = new Date()
    const diff = now - date

    const minutes = Math.floor(diff / 60000)
    const hours = Math.floor(diff / 3600000)
    const days = Math.floor(diff / 86400000)

    if (minutes < 1) return '刚刚'
    if (minutes < 60) return `${minutes}分钟前`
    if (hours < 24) return `${hours}小时前`
    if (days < 7) return `${days}天前`
    return date.toLocaleDateString('zh-CN')
}

// 导航
const goToArticle = (id) => {
    router.push(`/community/articles/${id}`)
}
</script>


<style lang="scss" scoped>
.community-view {
    width: 100%;
}

.community-header {
    background: linear-gradient(120deg, var(--primary-color), var(--secondary-color));
    padding: 60px 0 40px;
    color: white;
    text-align: center;

    h1 {
        font-size: 2.5rem;
        margin-bottom: 1rem;
        font-weight: 700;
    }

    p {
        font-size: 1.2rem;
        max-width: 800px;
        margin: 0 auto;
        opacity: 0.9;
    }
}

.dashboard-content {
    padding: 40px 0;
    background-color: #f5f7fa;
}

.container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 20px;
}

.dashboard-grid {
    display: grid;
    grid-template-columns: 1fr 360px;
    gap: 24px;
    margin-top: 24px;
}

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

    .title-text {
        position: relative;
        display: inline-flex;
        align-items: center;
    }

    &::after {
        content: none;
    }

    .title-text::after {
        content: '';
        position: absolute;
        left: 0;
        bottom: -12px;
        width: 80px;
        height: 4px;
        background: var(--gradient-mixed);
        border-radius: 4px;
    }
}

// 快捷入口
.quick-links-section {
    background: white;
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
    margin-bottom: 24px;
}

.quick-links-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
}

.quick-link-card {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    padding: 16px;
    border-radius: 10px;
    background: #f8f9fa;
    text-decoration: none;
    color: inherit;
    transition: all 0.3s ease;
    min-height: 80px;

    &:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);

        .card-icon {
            transform: scale(1.1);
        }
    }

    .card-icon {
        width: 44px;
        height: 44px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 20px;
        transition: transform 0.3s ease;
        flex-shrink: 0;

        &.articles {
            background: rgba(64, 158, 255, 0.1);
            color: #409eff;
        }

        &.resources {
            background: rgba(103, 194, 58, 0.1);
            color: #67c23a;
        }

        &.learning {
            background: rgba(144, 147, 153, 0.1);
            color: #909399;
        }

        &.calendar {
            background: rgba(245, 108, 108, 0.1);
            color: #f56c6c;
        }

        &.analytics {
            background: rgba(230, 162, 60, 0.1);
            color: #e6a23c;
        }

        &.profile {
            background: rgba(155, 89, 182, 0.1);
            color: #9b59b6;
        }
    }

    .card-content {
        flex: 1;
        min-width: 0;

        h3 {
            font-size: 14px;
            font-weight: 600;
            margin: 0 0 4px;
            line-height: 1.4;
            word-break: break-word;
            overflow-wrap: break-word;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
        }

        p {
            font-size: 12px;
            color: var(--text-color-secondary);
            margin: 0;
            line-height: 1.4;
            word-break: break-word;
            overflow-wrap: break-word;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
        }
    }
}

// 热门文章
.hot-articles-section {
    background: white;
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

.hot-articles-list {
    .hot-article-item {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 12px 0;
        border-bottom: 1px solid #f0f0f0;
        cursor: pointer;
        transition: background-color 0.2s;

        &:last-child {
            border-bottom: none;
        }

        &:hover {
            background-color: #f8f9fa;
            margin: 0 -12px;
            padding: 12px;
            border-radius: 8px;
        }

        .rank {
            width: 24px;
            height: 24px;
            border-radius: 6px;
            background: #f0f0f0;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 12px;
            font-weight: 600;
            color: var(--text-color-secondary);
            flex-shrink: 0;

            &.top {
                background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
                color: white;
            }
        }

        .article-info {
            flex: 1;
            min-width: 0;

            .article-title {
                font-size: 14px;
                font-weight: 500;
                margin: 0 0 4px;
                white-space: nowrap;
                overflow: hidden;
                text-overflow: ellipsis;
            }

            .article-meta {
                display: flex;
                gap: 12px;
                font-size: 12px;
                color: var(--text-color-secondary);

                span {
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
    }
}

// 侧边栏
.dashboard-sidebar {
    display: flex;
    flex-direction: column;
    gap: 24px;
}

// 活跃成员
.active-users-section {
    background: white;
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

.active-users-list {
    .active-user-item {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 10px 0;
        border-bottom: 1px solid #f0f0f0;

        &:last-child {
            border-bottom: none;
        }

        .user-info {
            flex: 1;
            min-width: 0;

            .username {
                display: block;
                font-size: 14px;
                font-weight: 500;
            }

            .user-stats {
                font-size: 12px;
                color: var(--text-color-secondary);
            }
        }
    }
}

// 最新动态
.recent-activities-section {
    background: white;
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

.activities-list {
    .activity-item {
        display: flex;
        gap: 12px;
        padding: 10px 0;
        border-bottom: 1px solid #f0f0f0;

        &:last-child {
            border-bottom: none;
        }

        .activity-content {
            flex: 1;
            min-width: 0;

            p {
                font-size: 13px;
                margin: 0 0 4px;
                line-height: 1.4;

                strong {
                    color: var(--primary-color);
                }

                .activity-target {
                    color: var(--text-color);
                    font-weight: 500;
                }
            }

            .activity-time {
                font-size: 12px;
                color: var(--text-color-secondary);
            }
        }
    }
}

.loading-skeleton {
    padding: 10px 0;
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

// 热门文章骨架屏
.skeleton-hot-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px 0;
    border-bottom: 1px solid #f0f0f0;

    &:last-child {
        border-bottom: none;
    }

    .skeleton-rank {
        width: 24px;
        height: 24px;
        border-radius: 6px;
    }

    .skeleton-content {
        flex: 1;
    }

    .skeleton-title {
        height: 16px;
        width: 80%;
        margin-bottom: 6px;
    }

    .skeleton-meta {
        height: 12px;
        width: 40%;
    }
}

// 活跃用户骨架屏
.skeleton-user-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 0;
    border-bottom: 1px solid #f0f0f0;

    &:last-child {
        border-bottom: none;
    }

    .skeleton-avatar {
        width: 40px;
        height: 40px;
        border-radius: 50%;
    }

    .skeleton-user-info {
        flex: 1;
    }

    .skeleton-name {
        height: 14px;
        width: 60%;
        margin-bottom: 6px;
    }

    .skeleton-stats {
        height: 12px;
        width: 40%;
    }
}

// 最新动态骨架屏
.skeleton-activity-item {
    display: flex;
    gap: 12px;
    padding: 10px 0;
    border-bottom: 1px solid #f0f0f0;

    &:last-child {
        border-bottom: none;
    }

    .skeleton-avatar {
        width: 32px;
        height: 32px;
        border-radius: 50%;

        &.small {
            width: 32px;
            height: 32px;
        }
    }

    .skeleton-activity-content {
        flex: 1;
    }

    .skeleton-text {
        height: 14px;
        margin-bottom: 6px;
    }

    .skeleton-time {
        height: 12px;
        width: 50px;
    }
}

// 响应式
@media (max-width: 1200px) {
    .dashboard-grid {
        grid-template-columns: 1fr;
    }

    .dashboard-sidebar {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 24px;
    }

    .quick-links-grid {
        grid-template-columns: repeat(2, 1fr);
    }
}

@media (max-width: 992px) {
    .dashboard-sidebar {
        grid-template-columns: 1fr;
    }

    .hot-article-item {
        flex-direction: column;
        align-items: flex-start;
        gap: 8px;
        padding: 16px 0;

        &:hover {
            margin: 0 -16px;
            padding: 16px;
        }
    }

    .article-info {
        width: 100%;
    }

    .active-user-item {
        flex-direction: column;
        align-items: flex-start;
        gap: 8px;
        padding: 12px 0;
    }

    .activity-item {
        flex-direction: column;
        align-items: flex-start;
        gap: 8px;
        padding: 12px 0;
    }
}

@media (max-width: 768px) {
    .community-header {
        padding: 40px 0 30px;

        h1 {
            font-size: 2rem;
        }

        p {
            font-size: 1rem;
        }
    }

    .dashboard-content {
        padding: 20px 0;
    }

    .quick-links-grid {
        grid-template-columns: 1fr;
        gap: 12px;
    }

    .quick-link-card {
        min-height: auto;

        .card-content {
            h3 {
                font-size: 13px;
                -webkit-line-clamp: 1;
            }

            p {
                font-size: 11px;
                -webkit-line-clamp: 2;
                line-clamp: 2;
            }
        }
    }

    .section-title {
        font-size: 16px;
    }

    .hot-articles-section,
    .active-users-section,
    .recent-activities-section,
    .quick-links-section {
        padding: 16px;
    }

    .hot-article-item {
        .article-title {
            font-size: 13px;
        }
    }

    .article-meta {
        flex-direction: column;
        gap: 4px;
    }

    .activity-content p {
        font-size: 12px;
    }
}

@media (max-width: 480px) {
    .container {
        padding: 0 12px;
    }

    .community-header h1 {
        font-size: 1.5rem;
    }

    .community-header p {
        font-size: 0.9rem;
    }

    .section-title {
        font-size: 14px;
    }

    .hot-article-item {
        padding: 12px 0;
        flex-direction: row;
        align-items: center;
        gap: 10px;

        &:hover {
            margin: 0 -12px;
            padding: 12px;
        }
    }

    .rank {
        width: 20px;
        height: 20px;
        font-size: 10px;
    }

    .article-meta {
        flex-direction: row;
        gap: 10px;
    }

    .active-user-item {
        flex-direction: row;
        align-items: center;
        gap: 10px;
        padding: 12px 0;

        .el-avatar {
            --el-avatar-size: 32px;
            margin-left: 6px;
        }

        .user-info {
            flex: 0 1 180px;
            max-width: 180px;

            .username {
                font-size: 13px;
            }

            .user-stats {
                font-size: 11px;
                line-height: 1.4;
                white-space: normal;
            }
        }
    }

    .activity-item {
        flex-direction: row;
        align-items: center;
        gap: 10px;
        padding: 12px 0;
    }

    .quick-link-card {
        padding: 12px;

        .card-icon {
            width: 36px;
            height: 36px;
            font-size: 18px;
        }

        .card-content h3 {
            font-size: 13px;
        }

        .card-content p {
            font-size: 11px;
        }
    }
}
</style>
