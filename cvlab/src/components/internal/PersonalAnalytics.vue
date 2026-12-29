<template>
    <el-card class="personal-analytics">
        <template #header>
            <div class="analytics-header">
                <span>{{ t('profile.analytics.title') }}</span>
                <el-radio-group v-model="timeRange" @change="loadData" size="small">
                    <el-radio-button value="7d">{{ t('analytics.timeRange.week') }}</el-radio-button>
                    <el-radio-button value="30d">{{ t('analytics.timeRange.month') }}</el-radio-button>
                    <el-radio-button value="90d">{{ t('analytics.timeRange.quarter') }}</el-radio-button>
                </el-radio-group>
            </div>
        </template>

        <!-- 统计卡片 -->
        <div class="stats-grid">
            <div class="stat-item" v-for="stat in stats" :key="stat.key">
                <div class="stat-icon" :style="{ background: stat.bgColor, color: stat.iconColor }">
                    <el-icon><component :is="stat.icon" /></el-icon>
                </div>
                <div class="stat-content">
                    <div class="stat-value" :style="{ color: stat.iconColor }">{{ stat.value }}</div>
                    <div class="stat-label">{{ stat.label }}</div>
                </div>
            </div>
        </div>

        <!-- 图表 -->
        <div class="charts-container">
            <div class="chart-box">
                <h4>{{ t('profile.analytics.articleTrend') }}</h4>
                <div ref="articleChart" class="chart"></div>
            </div>
            <div class="chart-box">
                <h4>{{ t('profile.analytics.categoryDist') }}</h4>
                <div ref="categoryChart" class="chart"></div>
            </div>
        </div>
    </el-card>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import { useI18n } from 'vue-i18n'
import * as echarts from '@/plugins/charts'
import { Document, ChatDotRound, View } from '@element-plus/icons-vue'
import { HandThumbUpIcon } from '@heroicons/vue/24/outline'
import { getAnalyticsData } from '@/services/analytics'
import { useAuthStore } from '@/store/auth'

const { t } = useI18n()
const authStore = useAuthStore()

const timeRange = ref('30d')
const stats = ref([])
const articleChart = ref(null)
const categoryChart = ref(null)

let charts = []
let requestId = 0

onMounted(() => {
    loadData()
    window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
    ++requestId
    charts.forEach(chart => chart?.dispose())
    window.removeEventListener('resize', handleResize)
})

const loadData = async () => {
    const request = ++requestId
    try {
        const data = await getAnalyticsData(timeRange.value, authStore.user.id)
        if (request !== requestId) return
        
        // 更新统计数据
        stats.value = [
            {
                key: 'articles',
                icon: Document,
                label: t('analytics.stats.articles'),
                value: data.stats.article_count || 0,
                bgColor: 'rgba(64, 158, 255, 0.1)',
                iconColor: '#409eff'
            },
            {
                key: 'comments',
                icon: ChatDotRound,
                label: t('analytics.stats.comments'),
                value: data.stats.comment_count || 0,
                bgColor: 'rgba(245, 108, 108, 0.1)',
                iconColor: '#f56c6c'
            },
            {
                key: 'views',
                icon: View,
                label: t('analytics.stats.views'),
                value: data.stats.view_count || 0,
                bgColor: 'rgba(230, 162, 60, 0.1)',
                iconColor: '#e6a23c'
            },
            {
                key: 'likes',
                icon: HandThumbUpIcon,
                label: t('analytics.stats.likes'),
                value: data.stats.like_count || 0,
                bgColor: 'rgba(103, 194, 58, 0.1)',
                iconColor: '#67c23a'
            },
            {
                key: 'words',
                icon: Document,
                label: t('profile.analytics.wordCount'),
                value: data.stats.word_count || 0,
                bgColor: 'rgba(255, 153, 0, 0.1)',
                iconColor: '#ff9900'
            },
            {
                key: 'favorites',
                icon: View,
                label: t('profile.analytics.favoriteCount'),
                value: data.stats.favorite_count || 0,
                bgColor: 'rgba(230, 0, 122, 0.1)',
                iconColor: '#e6007a'
            }
        ]
        
        await nextTick()
        if (request === requestId) initCharts(data)
    } catch (error) {
    }
}

const initCharts = (data) => {
    charts.forEach(chart => chart?.dispose())
    charts = []
    
    // 文章趋势图
    if (articleChart.value) {
        const chart = echarts.init(articleChart.value)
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
    
    // 分类分布图
    if (categoryChart.value) {
        const chart = echarts.init(categoryChart.value)
        chart.setOption({
            tooltip: { trigger: 'item' },
            series: [{
                type: 'pie',
                radius: '70%',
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
}

const handleResize = () => {
    charts.forEach(chart => chart?.resize())
}
</script>

<style lang="scss" scoped>
.personal-analytics {
    margin-bottom: 20px;
}

.analytics-header {
    display: flex;
    justify-content: space-between;
    align-items: center;

    span {
        font-size: 1.1rem;
        font-weight: 600;
    }
}

.stats-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    margin-bottom: 24px;
}

.stat-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 16px;
    background: #f8f9fa;
    border-radius: 10px;

    .stat-icon {
        width: 48px;
        height: 48px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 20px;

        svg {
            width: 20px;
            height: 20px;
            stroke-width: 2;
        }
    }

    .stat-content {
        flex: 1;
        min-width: 0;

        .stat-value {
            font-size: 24px;
            font-weight: 700;
            margin-bottom: 4px;
        }

        .stat-label {
            font-size: 13px;
            color: var(--text-color-secondary);
            word-break: break-word;
        }
    }
}

.charts-container {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 20px;
}

.chart-box {
    h4 {
        font-size: 14px;
        font-weight: 600;
        margin: 0 0 12px;
        color: var(--text-color);
    }

    .chart {
        width: 100%;
        height: 200px;
    }
}

@media (max-width: 992px) {
    .stats-grid {
        grid-template-columns: repeat(2, 1fr);
    }

    .charts-container {
        grid-template-columns: 1fr;
    }
}

@media (max-width: 768px) {
    .analytics-header {
        flex-direction: column;
        align-items: flex-start;
        gap: 12px;
    }

    .personal-analytics {
        padding: 16px;
    }
}

@media (max-width: 576px) {
    .stats-grid {
        grid-template-columns: 1fr;
    }

    .stat-item {
        padding: 12px;
        gap: 10px;

        .stat-icon {
            width: 40px;
            height: 40px;
            font-size: 18px;

            svg {
                width: 18px;
                height: 18px;
            }
        }

        .stat-content .stat-value {
            font-size: 20px;
        }
    }
}
</style>
