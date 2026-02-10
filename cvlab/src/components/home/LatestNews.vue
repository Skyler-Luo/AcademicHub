<template>
    <section class="latest-news section">
        <div class="container">
            <h2 class="section-title animate-on-scroll">{{ t('home.news.title') }}</h2>
            <div class="news-container">
                <el-row :gutter="24">
                    <el-col v-for="(news, index) in labNews" :key="news.id" :xs="24" :sm="12" :md="6">
                        <router-link :to="news.link" class="news-card-link animate-on-scroll"
                            :class="`delay-${index * 100}`">
                            <el-card class="news-card" :body-style="{ padding: '0px' }">
                                <img :src="news.cover" class="news-image" loading="lazy" />
                                <div class="news-content">
                                    <span class="news-category">{{ news.categoryKey ? t(news.categoryKey, {}) :
                                        news.category }}</span>
                                    <h3 class="news-title">{{ news.titleKey ? t(news.titleKey, {}) : news.title }}</h3>
                                    <p class="news-date">{{ news.date }}</p>
                                    <p class="news-summary">{{ news.summaryKey ? t(news.summaryKey, {}) : news.summary
                                    }}</p>
                                </div>
                            </el-card>
                        </router-link>
                    </el-col>
                </el-row>
                <div class="view-more-container">
                    <router-link to="/news" class="el-button el-button--text">
                        {{ t('home.news.viewMore') }} <el-icon>
                            <ArrowRight />
                        </el-icon>
                    </router-link>
                </div>
            </div>
        </div>
    </section>
</template>

<script>
import { useI18n } from 'vue-i18n'
import { ArrowRight } from '@element-plus/icons-vue'

export default {
    components: {
        ArrowRight
    },
    props: {
        labNews: {
            type: Array,
            required: true
        }
    },
    setup() {
        // 获取i18n实例
        const { t } = useI18n()

        return {
            t
        }
    }
}
</script>

<style lang="scss" scoped>
.news-container {
    margin-bottom: 20px;
}

.news-card {
    height: 100%;
    display: flex;
    flex-direction: column;
    transition: all 0.4s cubic-bezier(0.22, 1, 0.36, 1);
    overflow: hidden;
    border: none;
    border-radius: var(--border-radius);
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.05);
    position: relative;
    transform: perspective(1000px);
    transform-style: preserve-3d;
    will-change: transform;

    &::after {
        content: '';
        position: absolute;
        bottom: 0;
        left: 0;
        width: 100%;
        height: 5px;
        background: var(--gradient-blue);
        transform: scaleX(0);
        transform-origin: left;
        transition: transform 0.4s cubic-bezier(0.22, 1, 0.36, 1);
    }

    // 添加叠加卡片效果
    &::before {
        content: '';
        position: absolute;
        bottom: -5px;
        left: 5px;
        right: 5px;
        height: 10px;
        background: rgba(0, 0, 0, 0.05);
        border-radius: 50%;
        filter: blur(3px);
        z-index: -1;
        opacity: 0;
        transition: opacity 0.4s ease;
    }

    &:hover {
        transform: perspective(1000px) rotateX(2deg) rotateY(2deg) translateY(-10px);

        .news-image {
            transform: scale(1.05);
        }

        &::after {
            transform: scaleX(1);
        }

        &::before {
            opacity: 1;
        }

        .news-title {
            color: var(--primary-color);
        }
    }
}

.news-card-link {
    display: block;
    margin-bottom: 0;
    text-decoration: none;
    color: inherit;
    height: 100%;
}

.news-image {
    width: 100%;
    height: 200px;
    object-fit: cover;
    transition: transform 0.5s ease;
}

.news-content {
    padding: 20px;
    display: flex;
    flex-direction: column;
    flex: 1;
}

.news-category {
    display: inline-block;
    padding: 5px 12px;
    background: linear-gradient(45deg, var(--primary-color), var(--secondary-color));
    color: white;
    border-radius: 20px;
    font-size: 12px;
    margin-bottom: 15px;
    font-weight: 500;
    position: relative;
    overflow: hidden;

    // 添加闪烁效果
    &::after {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 50%;
        height: 100%;
        background: linear-gradient(90deg,
                rgba(255, 255, 255, 0) 0%,
                rgba(255, 255, 255, 0.3) 50%,
                rgba(255, 255, 255, 0) 100%);
        transform: skewX(-25deg);
        animation: shimmer 3s infinite;
    }
}

@keyframes shimmer {
    0% {
        left: -100%;
    }

    100% {
        left: 200%;
    }
}

.news-title {
    font-size: 18px;
    font-weight: 600;
    margin-bottom: 12px;
    line-height: 1.4;
    max-height: 2.8em;
    overflow: hidden;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    line-clamp: 2;
    -webkit-box-orient: vertical;
    color: var(--text-color);
}

.news-date {
    font-size: 14px;
    color: var(--info-color);
    margin-bottom: 15px;
    display: flex;
    align-items: center;

    &:before {
        content: '';
        display: inline-block;
        width: 4px;
        height: 4px;
        background-color: var(--accent-color);
        border-radius: 50%;
        margin-right: 8px;
    }
}

.news-summary {
    font-size: 14px;
    line-height: 1.7;
    color: var(--text-color);
    max-height: 5.1em;
    overflow: hidden;
    display: -webkit-box;
    -webkit-line-clamp: 3;
    line-clamp: 3;
    -webkit-box-orient: vertical;
    flex: 1;
}

.view-more-container {
    display: flex;
    justify-content: center;
    margin-top: 10px;

    .el-button {
        font-weight: 600;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;

        &::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg,
                    rgba(255, 255, 255, 0) 0%,
                    rgba(255, 255, 255, 0.2) 50%,
                    rgba(255, 255, 255, 0) 100%);
            transition: all 0.5s ease;
        }

        &:hover::before {
            left: 100%;
        }
    }
}


@media (max-width: 992px) {
    .news-summary {
        -webkit-line-clamp: 2;
        line-clamp: 2;
        height: 42px;
    }
}

@media (max-width: 480px) {
    .news-image {
        height: 150px;
    }
}

@media (max-width: 768px) {
    .news-card:hover {
        transform: none;
    }

    :deep(.el-row) {
        row-gap: 16px;
    }
}
</style>
