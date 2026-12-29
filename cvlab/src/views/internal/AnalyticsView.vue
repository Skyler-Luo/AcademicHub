<template>
    <div class="analytics-view">
        <header class="analytics-header">
            <div class="container">
                <h1>{{ t('analytics.title') }}</h1>
                <p>{{ t('analytics.description') }}</p>
            </div>
        </header>

        <section class="analytics-content">
            <div class="container">
                <!-- 时间范围选择器 -->
                <div class="time-range-selector" :class="{ 'is-english': locale === 'en' }">
                    <el-radio-group v-model="timeRange" @change="loadAllData">
                        <el-radio-button value="7d">{{ t('analytics.timeRange.week') }}</el-radio-button>
                        <el-radio-button value="30d">{{ t('analytics.timeRange.month') }}</el-radio-button>
                        <el-radio-button value="90d">{{ t('analytics.timeRange.quarter') }}</el-radio-button>
                        <el-radio-button value="365d">{{ t('analytics.timeRange.year') }}</el-radio-button>
                    </el-radio-group>
                </div>

                <!-- 统计卡片 -->
                <div class="stats-cards">
                    <div class="stat-card" v-for="stat in statsCards" :key="stat.key">
                        <div class="stat-icon" :style="{ background: stat.bgColor, color: stat.iconColor }">
                            <el-icon><component :is="stat.icon" /></el-icon>
                        </div>
                        <div class="stat-content">
                            <div class="stat-value" :style="{ color: stat.iconColor }">{{ stat.value }}</div>
                            <div class="stat-label">{{ stat.label }}</div>
                        </div>
                    </div>
                </div>

                <!-- 图表区域 -->
                <div class="charts-grid">
                    <!-- 文章发布趋势 -->
                    <div class="chart-card">
                        <div class="chart-header">
                            <h3>{{ t('analytics.charts.articleTrend') }}</h3>
                        </div>
                        <div ref="articleTrendChart" class="chart-container"></div>
                    </div>

                    <!-- 分类分布 -->
                    <div class="chart-card">
                        <div class="chart-header">
                            <h3>{{ t('analytics.charts.categoryDistribution') }}</h3>
                        </div>
                        <div ref="categoryChart" class="chart-container"></div>
                    </div>

                    <!-- 标签词云 -->
                    <div class="chart-card full-width">
                        <div class="chart-header">
                            <h3>{{ t('analytics.charts.tagCloud') }}</h3>
                        </div>
                        <div ref="tagCloudChart" class="chart-container"></div>
                    </div>

                    <!-- 用户活跃度 -->
                    <div class="chart-card full-width">
                        <div class="chart-header">
                            <h3>{{ t('analytics.charts.userActivity') }}</h3>
                        </div>
                        <div ref="userActivityChart" class="chart-container"></div>
                    </div>

                    <!-- 热门文章排行 -->
                    <div class="chart-card">
                        <div class="chart-header">
                            <h3>{{ t('analytics.charts.topArticles') }}</h3>
                        </div>
                        <div ref="topArticlesChart" class="chart-container"></div>
                    </div>

                    <!-- 评论互动统计 -->
                    <div class="chart-card">
                        <div class="chart-header">
                            <h3>{{ t('analytics.charts.commentStats') }}</h3>
                        </div>
                        <div ref="commentStatsChart" class="chart-container"></div>
                    </div>

                    <!-- 用户贡献对比 -->
                    <div class="chart-card full-width">
                        <div class="chart-header">
                            <h3>{{ t('analytics.charts.userComparison') }}</h3>
                        </div>
                        <div ref="userComparisonChart" class="chart-container"></div>
                    </div>
                </div>
            </div>
        </section>
    </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick, computed, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import * as echarts from '@/plugins/charts'
import 'echarts-wordcloud'
import { 
    Document, User, ChatDotRound, View
} from '@element-plus/icons-vue'
import { HandThumbUpIcon } from '@heroicons/vue/24/outline'
import { getAnalyticsData } from '@/services/analytics'
import { useAuthStore } from '@/store/auth'

const { t, locale } = useI18n()
const authStore = useAuthStore()

// 状态
const timeRange = ref('30d')
const analyticsData = ref(null)

// 响应式统计卡片
const statsCards = computed(() => {
    if (!analyticsData.value) return []
    
    const stats = analyticsData.value.stats
    const isUserAnalytics = analyticsData.value.is_user_analytics
    
    if (isUserAnalytics) {
        return [
            { 
                key: 'articles', 
                icon: Document, 
                label: t('analytics.stats.articles'), 
                value: stats.article_count || 0,
                bgColor: 'rgba(64, 158, 255, 0.1)',
                iconColor: '#409eff'
            },
            { 
                key: 'comments', 
                icon: ChatDotRound, 
                label: t('analytics.stats.comments'), 
                value: stats.comment_count || 0,
                bgColor: 'rgba(245, 108, 108, 0.1)',
                iconColor: '#f56c6c'
            },
            { 
                key: 'views', 
                icon: View, 
                label: t('analytics.stats.views'), 
                value: stats.view_count || 0,
                bgColor: 'rgba(230, 162, 60, 0.1)',
                iconColor: '#e6a23c'
            },
            { 
                key: 'likes', 
                icon: HandThumbUpIcon, 
                label: t('analytics.stats.likes'), 
                value: stats.like_count || 0,
                bgColor: 'rgba(103, 194, 58, 0.1)',
                iconColor: '#67c23a'
            }
        ]
    } else {
        return [
            { 
                key: 'articles', 
                icon: Document, 
                label: t('analytics.stats.articles'), 
                value: stats.article_count || 0,
                bgColor: 'rgba(64, 158, 255, 0.1)',
                iconColor: '#409eff'
            },
            { 
                key: 'users', 
                icon: User, 
                label: t('analytics.stats.users'), 
                value: stats.user_count || 0,
                bgColor: 'rgba(103, 194, 58, 0.1)',
                iconColor: '#67c23a'
            },
            { 
                key: 'comments', 
                icon: ChatDotRound, 
                label: t('analytics.stats.comments'), 
                value: stats.comment_count || 0,
                bgColor: 'rgba(245, 108, 108, 0.1)',
                iconColor: '#f56c6c'
            },
            { 
                key: 'views', 
                icon: View, 
                label: t('analytics.stats.views'), 
                value: stats.view_count || 0,
                bgColor: 'rgba(230, 162, 60, 0.1)',
                iconColor: '#e6a23c'
            }
        ]
    }
})

// 图表实例
const articleTrendChart = ref(null)
const categoryChart = ref(null)
const userActivityChart = ref(null)
const topArticlesChart = ref(null)
const commentStatsChart = ref(null)
const userComparisonChart = ref(null)
const tagCloudChart = ref(null)

let charts = []
let requestId = 0

// 加载数据
onMounted(() => {
    loadAllData()
    window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
    ++requestId
    charts.forEach(chart => chart?.dispose())
    window.removeEventListener('resize', handleResize)
})

// 监听语言变化，重新渲染图表
watch(locale, () => {
    if (analyticsData.value) {
        nextTick(() => {
            initCharts(analyticsData.value)
        })
    }
})

const loadAllData = async () => {
    const request = ++requestId
    try {
        const data = await getAnalyticsData(timeRange.value)
        if (request !== requestId) return
        analyticsData.value = data
        
        // 等待 DOM 更新后初始化图表
        await nextTick()
        if (request === requestId) initCharts(data)
    } catch (error) {
    }
}

const initCharts = (data) => {
    // 销毁旧图表
    charts.forEach(chart => chart?.dispose())
    charts = []
    const isSmallScreen = window.innerWidth <= 768
    const isNarrowScreen = window.innerWidth <= 480
    const legendTextStyle = { fontSize: isNarrowScreen ? 10 : 12, lineHeight: isNarrowScreen ? 12 : 14 }
    const legendItemSize = isNarrowScreen ? 8 : 10
    const legendCommon = {
        type: 'plain',
        orient: 'horizontal',
        left: 'center',
        top: isSmallScreen ? 6 : 0,
        itemWidth: legendItemSize,
        itemHeight: legendItemSize,
        itemGap: 8,
        textStyle: legendTextStyle
    }

    // 文章发布趋势
    if (articleTrendChart.value) {
        const chart = echarts.init(articleTrendChart.value)
        chart.setOption({
            tooltip: { trigger: 'axis' },
            xAxis: { type: 'category', data: data.article_trend?.dates || [] },
            yAxis: { type: 'value' },
            series: [{
                data: data.article_trend?.counts || [],
                type: 'line',
                smooth: true,
                areaStyle: { color: 'rgba(64, 158, 255, 0.1)' },
                itemStyle: { color: '#409eff' }
            }]
        })
        charts.push(chart)
    }

    // 分类分布
    if (categoryChart.value) {
        const chart = echarts.init(categoryChart.value)
        chart.setOption({
            tooltip: { trigger: 'item' },
            series: [{
                type: 'pie',
                radius: ['40%', '70%'],
                data: data.category_distribution || [],
                emphasis: {
                    itemStyle: {
                        shadowBlur: 10,
                        shadowOffsetX: 0,
                        shadowColor: 'rgba(0, 0, 0, 0.5)'
                    }
                }
            }]
        })
        charts.push(chart)
    }

    // 用户活跃度
    if (userActivityChart.value) {
        const chart = echarts.init(userActivityChart.value)
        chart.setOption({
            tooltip: { trigger: 'axis' },
            legend: { 
                ...legendCommon,
                data: [t('analytics.charts.articles'), t('analytics.charts.comments')]
            },
            grid: {
                left: '3%',
                right: '4%',
                bottom: isSmallScreen ? '10%' : '6%',
                top: isSmallScreen ? 34 : '12%',
                containLabel: true
            },
            xAxis: { type: 'category', data: data.user_activity?.dates || [] },
            yAxis: { type: 'value' },
            series: [
                {
                    name: t('analytics.charts.articles'),
                    type: 'bar',
                    data: data.user_activity?.articles || [],
                    itemStyle: { color: '#409eff' }
                },
                {
                    name: t('analytics.charts.comments'),
                    type: 'bar',
                    data: data.user_activity?.comments || [],
                    itemStyle: { color: '#67c23a' }
                }
            ]
        })
        charts.push(chart)
    }

    // 热门文章排行
    if (topArticlesChart.value) {
        const chart = echarts.init(topArticlesChart.value)
        chart.setOption({
            tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
            xAxis: { type: 'value' },
            yAxis: { 
                type: 'category', 
                data: data.top_articles?.titles || [],
                axisLabel: { 
                    formatter: (value) => value.length > 15 ? value.substring(0, 15) + '...' : value 
                }
            },
            series: [{
                type: 'bar',
                data: data.top_articles?.views || [],
                itemStyle: { 
                    color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
                        { offset: 0, color: '#409eff' },
                        { offset: 1, color: '#67c23a' }
                    ])
                }
            }]
        })
        charts.push(chart)
    }

    // 评论互动统计
    if (commentStatsChart.value) {
        const chart = echarts.init(commentStatsChart.value)
        chart.setOption({
            tooltip: { trigger: 'axis' },
            xAxis: { type: 'category', data: data.comment_stats?.dates || [] },
            yAxis: { type: 'value' },
            series: [{
                data: data.comment_stats?.counts || [],
                type: 'line',
                smooth: true,
                areaStyle: { color: 'rgba(103, 194, 58, 0.1)' },
                itemStyle: { color: '#67c23a' }
            }]
        })
        charts.push(chart)
    }

    // 用户贡献对比
    if (userComparisonChart.value && data.user_comparison) {
        const chart = echarts.init(userComparisonChart.value)
        chart.setOption({
            tooltip: {
                trigger: 'axis',
                axisPointer: { type: 'shadow' }
            },
            legend: {
                ...legendCommon,
                data: [t('analytics.charts.articles'), t('analytics.charts.wordCount')]
            },
            grid: {
                left: '3%',
                right: '4%',
                bottom: '3%',
                top: isSmallScreen ? 34 : '15%',
                containLabel: true
            },
            xAxis: {
                type: 'category',
                data: data.user_comparison.usernames || [],
                axisLabel: {
                    interval: 0,
                    rotate: 30,
                    fontSize: isSmallScreen ? 10 : 12,
                    formatter: (value) => value.length > 8 ? value.substring(0, 8) + '...' : value
                }
            },
            yAxis: [
                { 
                    type: 'value',
                    name: t('analytics.charts.articles'),
                    position: 'left',
                    nameTextStyle: { fontSize: isSmallScreen ? 10 : 12 },
                    nameGap: isSmallScreen ? 6 : 10
                },
                {
                    type: 'value',
                    name: t('analytics.charts.wordCount'),
                    position: 'right',
                    nameTextStyle: { fontSize: isSmallScreen ? 10 : 12 },
                    nameGap: isSmallScreen ? 6 : 10
                }
            ],
            series: [
                {
                    name: t('analytics.charts.articles'),
                    type: 'bar',
                    data: data.user_comparison.article_counts || [],
                    itemStyle: { 
                        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                            { offset: 0, color: '#409eff' },
                            { offset: 1, color: '#67c23a' }
                        ])
                    },
                    label: {
                        show: true,
                        position: 'top',
                        formatter: '{c}'
                    }
                },
                {
                    name: t('analytics.charts.wordCount'),
                    type: 'bar',
                    yAxisIndex: 1,
                    data: data.user_comparison.word_counts || [],
                    itemStyle: { 
                        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                            { offset: 0, color: '#ff9900' },
                            { offset: 1, color: '#ff6a00' }
                        ])
                    },
                    label: {
                        show: true,
                        position: 'top',
                        formatter: '{c}'
                    }
                }
            ]
        })
        charts.push(chart)
    }

    // 标签词云
    if (tagCloudChart.value && data.tag_cloud) {
        const chart = echarts.init(tagCloudChart.value)
        const tooltipText = locale.value === 'zh' ? '篇文章' : 'articles'
        chart.setOption({
            tooltip: {
                show: true,
                formatter: (params) => {
                    return `${params.name}: ${params.value} ${tooltipText}`
                }
            },
            series: [{
                type: 'wordCloud',
                shape: 'circle',
                left: 'center',
                top: 'center',
                width: '90%',
                height: '90%',
                right: null,
                bottom: null,
                sizeRange: [14, 60],
                rotationRange: [-45, 45],
                rotationStep: 45,
                gridSize: 8,
                drawOutOfBound: false,
                layoutAnimation: true,
                textStyle: {
                    fontFamily: 'sans-serif',
                    fontWeight: 'bold',
                    color: function () {
                        const colors = [
                            '#409eff', '#67c23a', '#e6a23c', '#f56c6c', 
                            '#909399', '#1a56db', '#4f46e5', '#ff9900'
                        ]
                        return colors[Math.floor(Math.random() * colors.length)]
                    }
                },
                emphasis: {
                    focus: 'self',
                    textStyle: {
                        textShadowBlur: 10,
                        textShadowColor: '#333'
                    }
                },
                data: data.tag_cloud || []
            }]
        })
        charts.push(chart)
    }
}

const handleResize = () => {
    charts.forEach(chart => chart?.resize())
}
</script>

<style lang="scss" scoped>
.analytics-view {
    width: 100%;
}

.analytics-header {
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

.analytics-content {
    padding: 40px 0;
    background-color: #f5f7fa;
}

.container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 20px;
}

.time-range-selector {
    background: white;
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 24px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
    display: flex;
    justify-content: center;
    align-items: center;
    overflow: hidden;
}

.time-range-selector.is-english {
    :deep(.el-radio-button__inner) {
        font-size: 11px;
        padding: 6px 8px;
    }
}

.stats-cards {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 20px;
    margin-bottom: 24px;
}

.stat-card {
    background: white;
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
    display: flex;
    align-items: center;
    gap: 16px;
    transition: transform 0.3s ease;

    &:hover {
        transform: translateY(-4px);
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
    }

    .stat-icon {
        width: 56px;
        height: 56px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;

        svg {
            width: 24px;
            height: 24px;
            stroke-width: 2;
        }
    }

    .stat-content {
        flex: 1;

        .stat-value {
            font-size: 28px;
            font-weight: 700;
            margin-bottom: 4px;
        }

        .stat-label {
            font-size: 14px;
            color: var(--text-color-secondary);
        }
    }
}

.charts-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 24px;
}

.chart-card {
    background: white;
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);

    &.full-width {
        grid-column: 1 / -1;
    }

    .chart-header {
        margin-bottom: 20px;

        h3 {
            font-size: 18px;
            font-weight: 600;
            color: var(--text-color);
            margin: 0;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }
    }

    .chart-container {
        width: 100%;
        height: 300px;
    }
}

// 响应式
@media (max-width: 1200px) {
    .stats-cards {
        grid-template-columns: repeat(2, 1fr);
    }
}

@media (max-width: 768px) {
    .analytics-header {
        padding: 40px 0 30px;

        h1 {
            font-size: 2rem;
        }

        p {
            font-size: 1rem;
        }
    }

    .analytics-content {
        padding: 20px 0;
    }

    .stats-cards {
        grid-template-columns: 1fr;
        gap: 16px;
    }

    .charts-grid {
        grid-template-columns: 1fr;
        gap: 16px;
    }

    .chart-card {
        padding: 16px;
        overflow: hidden;

        .chart-container {
            height: 220px;
        }

        .chart-header h3 {
            font-size: 16px;
        }
    }

    .time-range-selector {
        overflow-x: auto;

        :deep(.el-radio-group) {
            display: flex;
            flex-wrap: nowrap;
            justify-content: flex-start;
            width: max-content;
            scrollbar-width: none;
        }

        :deep(.el-radio-button + .el-radio-button) {
            margin-left: 0;
        }

        :deep(.el-radio-button__inner) {
            padding: 6px 10px;
            font-size: 12px;
            white-space: nowrap;
        }

        :deep(.el-radio-group::-webkit-scrollbar) {
            height: 0;
        }
    }
}

@media (max-width: 480px) {
    .container {
        padding: 0 12px;
    }

    .analytics-header h1 {
        font-size: 1.5rem;
    }

    .analytics-header p {
        font-size: 0.9rem;
    }

    .time-range-selector {
        padding: 16px;
    }

    .stat-card {
        padding: 16px;

        .stat-icon {
            width: 48px;
            height: 48px;
            font-size: 20px;
        }

        .stat-content .stat-value {
            font-size: 24px;
        }
    }

    .chart-card {
        padding: 12px;

        .chart-container {
            height: 200px;
        }
    }
}
</style>
