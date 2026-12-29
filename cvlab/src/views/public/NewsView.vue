<template>
    <div class="news-page">
        <h1 class="page-title">{{ t('home.news.title') }}</h1>

        <div v-if="!currentNews" class="news-filters">
            <el-select v-model="categoryFilter" :placeholder="t('newsPage.category')" clearable @change="filterNews">
                <el-option v-for="category in categories" :key="category" :label="category" :value="category" />
            </el-select>

            <div v-if="useDateInputs" class="date-inputs">
                <label>
                    {{ t('newsPage.start') }}
                    <input type="date" :value="dateRange?.[0]" :max="dateRange?.[1]" @change="setDate(0, $event.target.value)" />
                </label>
                <label>
                    {{ t('newsPage.end') }}
                    <input type="date" :value="dateRange?.[1]" :min="dateRange?.[0]" @change="setDate(1, $event.target.value)" />
                </label>
            </div>
            <el-date-picker v-else v-model="dateRange" type="daterange" :range-separator="t('newsPage.to')" :start-placeholder="t('newsPage.start')"
                :end-placeholder="t('newsPage.end')" format="YYYY-MM-DD" value-format="YYYY-MM-DD" @change="filterNews" />

            <el-input v-model="searchKeyword" :placeholder="t('newsPage.keywords')" :prefix-icon="Search" clearable @input="filterNews" />
        </div>

        <div class="news-container">
            <div class="news-sidebar">
                <button type="button" class="news-sidebar-toggle" @click="toggleSidebar">
                    <span>{{ t('newsPage.sidebar') }}</span>
                    <span class="toggle-text">{{ isSidebarOpen ? t('newsPage.collapse') : t('newsPage.expand') }}</span>
                </button>
                <div v-show="!isMobile || isSidebarOpen" class="news-sidebar-content">
                    <h3>{{ t('newsPage.popular') }}</h3>
                    <ul class="hot-news-list">
                        <li v-for="item in hotNews" :key="item.id" @click="viewNews(item)">
                            <span class="hot-news-title">{{ item.title }}</span>
                            <span class="hot-news-date">{{ formatDate(item.date) }}</span>
                        </li>
                    </ul>

                    <h3 class="mt-4">{{ t('newsPage.archive') }}</h3>
                    <el-tree :data="archiveTree" :props="defaultProps" @node-click="handleArchiveClick" />
                </div>
            </div>

            <div class="news-content">
                <transition name="fade" mode="out-in">
                    <div v-if="!currentNews" class="news-list">
                        <p v-if="loading">{{ t('common.loading') }}</p>
                        <el-empty v-else-if="loadFailed" :description="t('newsPage.failed')">
                            <el-button @click="loadNews">{{ t('common.retry') }}</el-button>
                        </el-empty>
                        <el-empty v-else-if="filteredNews.length === 0" :description="t('newsPage.empty')" />
                        <el-card v-for="news in paginatedNews" :key="news.id" class="news-card" @click="viewNews(news)">
                            <div class="news-card-content">
                                <div v-if="news.coverImage" class="news-image">
                                    <img :src="news.coverImage" :alt="news.title">
                                </div>
                                <div class="news-info">
                                    <h3 class="news-title">{{ news.title }}</h3>
                                    <div class="news-meta">
                                        <el-tag v-if="news.category" size="small">{{ news.category }}</el-tag>
                                        <span class="news-date">{{ formatDate(news.date) }}</span>
                                        <span class="news-views"><el-icon>
                                                <View />
                                            </el-icon> {{ news.views }}</span>
                                    </div>
                                    <p class="news-summary">{{ news.summary }}</p>
                                </div>
                            </div>
                        </el-card>

                        <el-pagination :pager-count="5" v-if="filteredNews.length > pageSize" v-model:current-page="currentPage"
                            v-model:page-size="pageSize" :page-sizes="[5, 10, 20]" :total="filteredNews.length"
                            layout="total, sizes, prev, pager, next" class="pagination" />
                    </div>

                    <div v-else class="news-detail">
                        <div class="news-detail-header">
                            <el-button @click="backToList" text :icon="ArrowLeft">{{ t('newsPage.back') }}</el-button>
                            <div class="news-detail-title">
                                <h2>{{ currentNews.title }}</h2>
                                <div class="news-detail-meta">
                                    <span v-if="currentNews.category">{{ t('common.category') }} <el-tag size="small">{{ currentNews.category }}</el-tag></span>
                                    <span>{{ t('newsPage.date') }} {{ formatDate(currentNews.date) }}</span>
                                    <span><el-icon>
                                            <View />
                                        </el-icon> {{ currentNews.views }}</span>
                                </div>
                            </div>
                        </div>

                        <div class="news-detail-content">
                            <div v-if="currentNews.coverImage" class="news-detail-image">
                                <img :src="currentNews.coverImage" :alt="currentNews.title">
                            </div>
                            <div v-html="currentNews.content" class="news-detail-text"></div>
                        </div>

                        <div class="news-detail-actions">
                            <el-button type="primary" @click="shareNews">{{ t('common.share') }}</el-button>
                            <el-button @click="printNews">{{ t('newsPage.print') }}</el-button>
                        </div>

                        <div class="news-navigation">
                            <div v-if="prevNews" @click="viewNews(prevNews)" class="prev-news">
                                <el-icon>
                                    <ArrowLeft />
                                </el-icon>
                                <span>{{ t('newsPage.previous') }} {{ prevNews.title }}</span>
                            </div>
                            <div v-if="nextNews" @click="viewNews(nextNews)" class="next-news">
                                <span>{{ t('newsPage.next') }} {{ nextNews.title }}</span>
                                <el-icon>
                                    <ArrowRight />
                                </el-icon>
                            </div>
                        </div>

                        <div class="related-news">
                            <h3>{{ t('newsPage.related') }}</h3>
                            <ul>
                                <li v-for="news in relatedNews" :key="news.id" @click="viewNews(news)">
                                    {{ news.title }}
                                </li>
                            </ul>
                        </div>
                    </div>
                </transition>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useI18n } from 'vue-i18n';
import { Search, View, ArrowLeft, ArrowRight } from '@element-plus/icons-vue';
import { ElMessage } from 'element-plus';
import { getNewsList, getNewsItem, incrementNewsViews } from '@/services/publicContent.js';

const { t, locale } = useI18n();
const route = useRoute();
const router = useRouter();
const loading = ref(true);
const loadFailed = ref(false);

// 过滤条件
const categoryFilter = ref('');
const dateRange = ref([]);
const searchKeyword = ref('');
const isMobile = ref(false);
const isSidebarOpen = ref(true);

// 只有一个日期时保留独立输入框，旋转手机后仍能看到并清除筛选条件。
const useDateInputs = computed(() => isMobile.value || Boolean(dateRange.value?.[0]) !== Boolean(dateRange.value?.[1]));
const setDate = (index, value) => {
    const range = [...(dateRange.value || [])];
    range[index] = value;
    if (range[0] && range[1] && range[0] > range[1]) range[1 - index] = '';
    dateRange.value = range;
    filterNews();
};

// 分页
const currentPage = ref(1);
const pageSize = ref(10);

// 新闻数据
const allNews = ref([]);

// 所有新闻分类
const categories = computed(() => {
    const categorySet = new Set();
    allNews.value.forEach(news => { if (news.category) categorySet.add(news.category); });
    return Array.from(categorySet);
});

// 热门新闻（按浏览量排序）
const hotNews = computed(() => {
    return [...allNews.value].sort((a, b) => b.views - a.views).slice(0, 5);
});

// 新闻归档树
const archiveTree = computed(() => {
    const years = {};

    allNews.value.forEach(news => {
        const year = news.date.split('-')[0];
        const month = news.date.split('-')[1];

        if (!years[year]) {
            years[year] = {};
        }

        if (!years[year][month]) {
            years[year][month] = [];
        }

        years[year][month].push(news);
    });

    const result = [];
    for (const year in years) {
        const children = [];
        for (const month in years[year]) {
            const monthLabel = new Date(year, Number(month) - 1, 1).toLocaleDateString(locale.value, { month: 'long' });
            children.push({
                label: `${monthLabel} (${years[year][month].length})`,
                value: { year, month },
                children: years[year][month].map(news => ({
                    label: news.title,
                    value: news.id
                }))
            });
        }

        result.push({
            label: `${year}${locale.value === 'zh' ? '年' : ''} (${Object.values(years[year]).flat().length})`,
            value: { year },
            children
        });
    }

    return result.sort((a, b) => b.value.year - a.value.year);
});

const defaultProps = {
    children: 'children',
    label: 'label'
};

// 过滤后的新闻列表
const filteredNews = computed(() => {
    let result = [...allNews.value];

    // 分类过滤
    if (categoryFilter.value) {
        result = result.filter(news => news.category === categoryFilter.value);
    }

    // 接口和筛选器均使用 YYYY-MM-DD，起止日期都包含在结果中。
    const [start, end] = dateRange.value || [];
    if (start) result = result.filter(news => news.date >= start);
    if (end) result = result.filter(news => news.date <= end);

    // 关键词搜索
    if (searchKeyword.value) {
        const keyword = searchKeyword.value.toLowerCase();
        result = result.filter(news =>
            (news.title || '').toLowerCase().includes(keyword) ||
            (news.summary || '').toLowerCase().includes(keyword) ||
            (news.content || '').toLowerCase().includes(keyword)
        );
    }

    // 按日期降序排序
    return result.sort((a, b) => new Date(b.date) - new Date(a.date));
});

// 分页后的新闻列表
const paginatedNews = computed(() => {
    const start = (currentPage.value - 1) * pageSize.value;
    const end = start + pageSize.value;
    return filteredNews.value.slice(start, end);
});

// 当前查看的新闻
const currentNews = ref(null);

// 上一篇和下一篇新闻
const prevNews = computed(() => {
    if (!currentNews.value) return null;

    const currentIndex = allNews.value.findIndex(news => news.id === currentNews.value.id);
    if (currentIndex > 0) {
        return allNews.value[currentIndex - 1];
    }
    return null;
});

const nextNews = computed(() => {
    if (!currentNews.value) return null;

    const currentIndex = allNews.value.findIndex(news => news.id === currentNews.value.id);
    if (currentIndex >= 0 && currentIndex < allNews.value.length - 1) {
        return allNews.value[currentIndex + 1];
    }
    return null;
});

// 相关新闻（同分类的其他新闻）
const relatedNews = computed(() => {
    if (!currentNews.value) return [];

    return allNews.value
        .filter(news =>
            news.category === currentNews.value.category &&
            news.id !== currentNews.value.id
        )
        .sort(() => Math.random() - 0.5) // 随机排序
        .slice(0, 3); // 取前3个
});

// 格式化日期
const formatDate = (dateString) => {
    const date = new Date(dateString + 'T00:00:00');
    return date.toLocaleDateString(locale.value, {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
};

// 处理新闻归档点击
const handleArchiveClick = (data) => {
    if (data.value && typeof data.value === 'object') {
        // 点击的是年份或月份
        const { year, month } = data.value;

        // 重置过滤条件
        categoryFilter.value = '';
        searchKeyword.value = '';

        // 设置日期范围
        if (month) {
            // 如果点击的是月份，设置为当月范围
            const daysInMonth = new Date(year, month, 0).getDate();
            dateRange.value = [
                `${year}-${month.padStart(2, '0')}-01`,
                `${year}-${month.padStart(2, '0')}-${daysInMonth}`
            ];
        } else {
            // 如果点击的是年份，设置为全年范围
            dateRange.value = [
                `${year}-01-01`,
                `${year}-12-31`
            ];
        }

        // 应用过滤并返回列表视图
        filterNews();
        backToList();
    } else if (typeof data.value === 'number') {
        // 点击的是具体新闻
        const newsId = data.value;
        const newsItem = allNews.value.find(news => news.id === newsId);
        if (newsItem) {
            viewNews(newsItem);
        }
    }
};

// 过滤新闻
const filterNews = () => {
    // 重置分页
    currentPage.value = 1;
};

// 以地址栏中的新闻编号为准，刷新、后退和分享都能恢复详情。
const viewNews = news => router.push(news.link);
const backToList = () => router.push({ name: 'news' });
let detailRequest = 0;
watch([() => route.query.id, loading], async ([id, pending]) => {
    const request = ++detailRequest;
    currentNews.value = null;
    if (pending || !id || route.name !== 'news') return;
    try {
        if (typeof id !== 'string' || !/^[1-9]\d{0,18}$/.test(id)) throw new Error();
        const news = allNews.value.find(item => String(item.id) === id) || await getNewsItem(id);
        if (request !== detailRequest) return;
        currentNews.value = news;
        window.scrollTo({ top: 0, behavior: 'smooth' });
        const data = await incrementNewsViews({ id: news.id, locale: news.locale });
        if (data?.id === news.id && data.views != null) news.views = Number(data.views);
    } catch {
        if (request === detailRequest) {
            ElMessage.warning(t('newsPage.missing'));
            router.replace({ name: 'news' });
        }
    }
});

const shareNews = async () => {
    const url = new URL(router.resolve(currentNews.value.link).href, window.location.href).href;
    try {
        await navigator.clipboard.writeText(url);
        ElMessage.success(t('newsPage.copied'));
    } catch {
        window.prompt(t('newsPage.copy'), url);
    }
};

// 打印新闻
const printNews = () => {
    window.print();
};

const updateIsMobile = () => {
    const nextIsMobile = window.innerWidth <= 768;
    if (nextIsMobile !== isMobile.value) {
        isMobile.value = nextIsMobile;
        if (!nextIsMobile) {
            isSidebarOpen.value = true;
        } else if (isSidebarOpen.value) {
            isSidebarOpen.value = false;
        }
    }
};

const toggleSidebar = () => {
    if (isMobile.value) {
        isSidebarOpen.value = !isSidebarOpen.value;
    }
};

async function loadNews() {
    loading.value = true;
    loadFailed.value = false;
    try {
        allNews.value = await getNewsList({ allPages: true, pageSize: 100 });
    } catch {
        loadFailed.value = true;
    } finally {
        loading.value = false;
    }
}

onMounted(() => {
    loadNews();
    updateIsMobile();
    window.addEventListener('resize', updateIsMobile);
});

onBeforeUnmount(() => {
    ++detailRequest;
    window.removeEventListener('resize', updateIsMobile);
});
</script>

<style lang="scss" scoped>
.news-page {
    padding: 20px;
    max-width: 1200px;
    margin: 0 auto;

    .page-title {
        text-align: center;
        margin-bottom: 30px;
        font-size: 28px;
        font-weight: bold;
    }

    .news-filters {
        display: flex;
        gap: 15px;
        margin-bottom: 20px;
        flex-wrap: wrap;

        .date-inputs {
            display: flex;
            gap: 10px;
            min-width: 0;

            label {
                flex: 1;
                min-width: 0;
                font-size: 13px;
                color: var(--el-text-color-regular);
            }

            input {
                display: block;
                box-sizing: border-box;
                width: 100%;
                min-width: 0;
                margin-top: 4px;
                padding: 5px 3px;
                height: 36px;
                border: 1px solid var(--el-border-color);
                border-radius: var(--el-border-radius-base);
                background: var(--el-fill-color-blank);
                color: inherit;
                font: inherit;
            }
        }

        .el-input,
        .el-select,
        .el-date-picker {
            max-width: 250px;
        }

        @media (max-width: 768px) {
            flex-direction: column;

            .el-input,
            .el-select {
                min-width: 0;
                width: 100%;
                max-width: 100%;
            }
        }
    }

    .news-container {
        display: flex;
        gap: 30px;

        .news-sidebar {
            width: 280px;
            flex-shrink: 0;

            .news-sidebar-toggle {
                display: none;
                width: 100%;
                align-items: center;
                justify-content: space-between;
                padding: 12px 14px;
                border: 1px solid #e5e7eb;
                border-radius: 10px;
                background: #fff;
                font-size: 14px;
                font-weight: 600;
                color: #333;
                cursor: pointer;
            }

            .toggle-text {
                font-weight: 500;
                color: var(--el-color-primary);
            }

            h3 {
                margin-top: 0;
                margin-bottom: 15px;
                font-size: 18px;
                font-weight: bold;
                border-bottom: 2px solid #eee;
                padding-bottom: 10px;
            }

            .mt-4 {
                margin-top: 25px;
            }

            .hot-news-list {
                list-style: none;
                padding: 0;
                margin: 0;

                li {
                    display: flex;
                    flex-direction: column;
                    padding: 10px 0;
                    border-bottom: 1px dashed #eee;
                    cursor: pointer;

                    &:hover {
                        color: var(--el-color-primary);
                    }

                    .hot-news-title {
                        font-size: 14px;
                        margin-bottom: 5px;
                        overflow: hidden;
                        text-overflow: ellipsis;
                        white-space: nowrap;
                    }

                    .hot-news-date {
                        font-size: 12px;
                        color: #999;
                    }
                }
            }
        }

        .news-content {
            flex: 1;
            min-width: 0; // 防止溢出

            .news-list {
                .news-card {
                    margin-bottom: 20px;
                    cursor: pointer;
                    transition: all 0.3s;

                    &:hover {
                        transform: translateY(-5px);
                        box-shadow: 0 10px 15px rgba(0, 0, 0, 0.1);
                    }

                    .news-card-content {
                        display: flex;
                        flex-direction: row-reverse;
                        gap: 20px;

                        .news-image {
                            width: 200px;
                            height: 120px;
                            flex-shrink: 0;
                            overflow: hidden;

                            img {
                                width: 100%;
                                height: 100%;
                                object-fit: cover;
                                transition: transform 0.3s;

                                &:hover {
                                    transform: scale(1.1);
                                }
                            }
                        }

                        .news-info {
                            flex: 1;
                            display: flex;
                            flex-direction: column;

                            .news-title {
                                margin-top: 0;
                                margin-bottom: 10px;
                                font-size: 18px;
                                font-weight: bold;
                            }

                            .news-meta {
                                display: flex;
                                align-items: center;
                                gap: 15px;
                                margin-bottom: 10px;

                                .news-date {
                                    color: #999;
                                    font-size: 14px;
                                }

                                .news-views {
                                    display: flex;
                                    align-items: center;
                                    gap: 5px;
                                    color: #999;
                                    font-size: 14px;
                                }
                            }

                            .news-summary {
                                color: #666;
                                margin-bottom: 10px;
                                overflow: hidden;
                                text-overflow: ellipsis;
                                display: -webkit-box;
                                -webkit-box-orient: vertical;
                                -webkit-line-clamp: 2;
                                line-clamp: 2;
                                line-height: 1.5;
                            }

                            .news-footer {
                                display: flex;
                                justify-content: space-between;
                                color: #999;
                                font-size: 14px;
                                margin-top: auto;

                                .news-views {
                                    display: flex;
                                    align-items: center;
                                    gap: 5px;
                                }
                            }
                        }
                    }
                }
            }

            .pagination {
                display: flex;
                justify-content: center;
                margin-top: 20px;
            }

            .news-detail {
                .news-detail-header {
                    margin-bottom: 20px;

                    .news-detail-title {
                        margin-top: 20px;
                        text-align: center;

                        h2 {
                            font-size: 24px;
                            font-weight: bold;
                            margin-bottom: 15px;
                        }

                        .news-detail-meta {
                            display: flex;
                            justify-content: center;
                            flex-wrap: wrap;
                            gap: 20px;
                            color: #666;
                            font-size: 14px;

                            span {
                                display: flex;
                                align-items: center;
                                gap: 5px;
                            }
                        }
                    }
                }

                .news-detail-content {
                    margin-bottom: 30px;

                    .news-detail-image {
                        margin-bottom: 20px;
                        text-align: center;

                        img {
                            max-width: 100%;
                            border-radius: 8px;
                        }
                    }

                    .news-detail-text {
                        line-height: 1.8;
                        color: #333;

                        p {
                            margin-bottom: 15px;
                        }
                    }
                }

                .news-detail-actions {
                    display: flex;
                    justify-content: center;
                    gap: 20px;
                    margin-bottom: 30px;
                }

                .news-navigation {
                    display: flex;
                    justify-content: space-between;
                    margin-bottom: 30px;
                    padding: 15px 0;
                    border-top: 1px solid #eee;
                    border-bottom: 1px solid #eee;

                    .prev-news,
                    .next-news {
                        display: flex;
                        align-items: center;
                        gap: 10px;
                        cursor: pointer;
                        color: #666;
                        max-width: 45%;

                        span {
                            overflow: hidden;
                            text-overflow: ellipsis;
                            white-space: nowrap;
                        }

                        &:hover {
                            color: var(--el-color-primary);
                        }
                    }
                }

                .related-news {
                    h3 {
                        font-size: 18px;
                        font-weight: bold;
                        margin-bottom: 15px;
                    }

                    ul {
                        list-style: none;
                        padding: 0;
                        margin: 0;
                        display: grid;
                        grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
                        gap: 15px;

                        li {
                            padding: 10px 15px;
                            background-color: #f5f5f5;
                            border-radius: 4px;
                            cursor: pointer;
                            overflow: hidden;
                            text-overflow: ellipsis;
                            white-space: nowrap;

                            &:hover {
                                background-color: #e0f2ff;
                                color: var(--el-color-primary);
                            }
                        }
                    }
                }
            }
        }

        @media (max-width: 992px) {
            flex-direction: column;

            .news-sidebar {
                width: 100%;
                margin-bottom: 12px;
            }
        }
    }
}

// 新闻卡片在移动端的样式调整
@media (max-width: 768px) {
    .news-page .news-container {
        gap: 12px;
    }

    .news-page .news-container .news-content .news-list .news-card .news-card-content {
        flex-direction: column;

        .news-image {
            display: none;
        }
    }

    .news-page .news-container .news-sidebar {
        margin-bottom: 10px;

        .news-sidebar-toggle {
            display: flex;
            margin-bottom: 12px;
        }

        .news-sidebar-content {
            padding: 8px 0 0;
        }
    }
}

// 动画效果
.fade-enter-active,
.fade-leave-active {
    transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
    opacity: 0;
}

// 打印样式
@media print {

    .news-filters,
    .news-sidebar,
    .news-detail-actions,
    .news-navigation,
    .related-news {
        display: none;
    }
}
</style>
