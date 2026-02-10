<template>
    <div class="article-card" @click="$emit('click')">
        <!-- 左侧：文章信息 -->
        <div class="article-content">
            <div class="article-meta">
                <div class="article-author">
                    <el-avatar :size="avatarSize" :src="authorAvatar" class="author-avatar" @error="handleAvatarError">
                        {{ authorInitial }}
                    </el-avatar>
                    <span class="author-name">{{ authorName }}</span>
                </div>
            </div>

            <div class="article-header">
                <h3 class="article-title">{{ article.title }}</h3>
                <div class="article-tags">
                    <!-- 分类标签 -->
                    <el-tag v-if="article.category" type="primary" size="small" effect="dark" class="category-tag">
                        {{ article.category.title }}
                    </el-tag>
                    <!-- 普通标签 -->
                    <el-tag v-for="tag in displayTags" :key="tag" size="small" effect="plain" class="article-tag">
                        {{ tag }}
                    </el-tag>
                </div>
            </div>

            <div v-if="article.cover_image" class="article-cover mobile-cover">
                <img v-if="article.cover_image" :src="article.cover_image.image" :alt="article.title"
                    @error="handleCoverError" />
            </div>

            <p class="article-summary">{{ article.summary }}</p>

            <div class="mobile-meta-row">
                <span class="article-date">{{ formatDate(article.published_at || article.created_at) }}</span>
                <div class="article-stats">
                    <span class="stat-item">
                        <el-icon>
                            <View />
                        </el-icon>
                        {{ article.view_count || 0 }}
                    </span>
                    <span class="stat-item">
                        <el-icon>
                            <ChatDotRound />
                        </el-icon>
                        {{ article.comment_count || 0 }}
                    </span>
                    <span class="stat-item" :class="{ 'is-liked': article.is_liked }">
                        <HandThumbUpIcon class="hero-icon" />
                        {{ article.like_count || 0 }}
                    </span>
                </div>
            </div>

            <div class="article-footer">
                <span class="article-date">{{ formatDate(article.published_at || article.created_at) }}</span>
                <div v-if="!article.cover_image" class="article-stats no-cover-stats">
                    <span class="stat-item">
                        <el-icon>
                            <View />
                        </el-icon>
                        {{ article.view_count || 0 }}
                    </span>
                    <span class="stat-item">
                        <el-icon>
                            <ChatDotRound />
                        </el-icon>
                        {{ article.comment_count || 0 }}
                    </span>
                    <span class="stat-item" :class="{ 'is-liked': article.is_liked }">
                        <HandThumbUpIcon class="hero-icon" />
                        {{ article.like_count || 0 }}
                    </span>
                </div>
            </div>
        </div>

        <!-- 右侧：封面图和统计信息 -->
        <div v-if="article.cover_image" class="article-right">
            <!-- 封面图 -->
            <div v-if="article.cover_image" class="article-cover desktop-cover">
                <img v-if="article.cover_image" :src="article.cover_image.image" :alt="article.title"
                    @error="handleCoverError" />
            </div>

            <!-- 统计信息 -->
            <div class="article-stats">
                <span class="stat-item">
                    <el-icon>
                        <View />
                    </el-icon>
                    {{ article.view_count || 0 }}
                </span>
                <span class="stat-item">
                    <el-icon>
                        <ChatDotRound />
                    </el-icon>
                    {{ article.comment_count || 0 }}
                </span>
                <span class="stat-item" :class="{ 'is-liked': article.is_liked }">
                    <HandThumbUpIcon class="hero-icon" />
                    {{ article.like_count || 0 }}
                </span>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { View, ChatDotRound } from '@element-plus/icons-vue'
import { HandThumbUpIcon } from '@heroicons/vue/24/outline'

const props = defineProps({
    article: {
        type: Object,
        required: true
    }
})

defineEmits(['click'])

const avatarLoadError = ref(false)
const avatarSize = 30

// 作者头像
const authorAvatar = computed(() => {
    if (avatarLoadError.value) return ''
    return props.article.author?.avatar || ''
})

// 作者名称
const authorName = computed(() => {
    return props.article.author?.username || props.article.author?.name || '匿名用户'
})

const authorInitial = computed(() => {
    return (authorName.value || '').charAt(0).toUpperCase()
})

// 显示的标签（最多显示3个）
const displayTags = computed(() => {
    const tags = props.article.tags || []
    return tags.slice(0, 3)
})

// 格式化日期
const formatDate = (dateString) => {
    if (!dateString) return ''
    const date = new Date(dateString)
    return date.toLocaleDateString('zh-CN', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    })
}

// 头像加载失败处理
const handleAvatarError = () => {
    avatarLoadError.value = true
}

// 封面图加载失败处理
const handleCoverError = (e) => {
    e.target.style.display = 'none'
}
</script>

<style lang="scss" scoped>
.article-card {
    display: flex;
    gap: 20px;
    background-color: white;
    border-radius: 8px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
    padding: 25px;
    transition: all 0.3s ease;
    cursor: pointer;

    &:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);
    }
}

.article-content {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
}

.article-meta {
    display: flex;
    align-items: center;
    margin-bottom: 15px;
}

.article-author {
    display: flex;
    align-items: center;

    .author-avatar {
        width: 30px;
        height: 30px;
        border-radius: 50%;
        object-fit: cover;
        margin-right: 10px;
        background-color: var(--el-avatar-bg-color);
        color: var(--el-avatar-text-color);
    }

    .author-name {
        font-weight: 500;
        color: #333;
    }
}

.article-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 10px;
    flex-wrap: wrap;
}

.article-title {
    margin: 0;
    font-size: 1.3rem;
    line-height: 1.4;
    color: #333;

    &:hover {
        color: var(--primary-color);
    }
}

.article-date {
    color: #999;
    font-size: 0.85rem;
}

.article-summary {
    color: #555;
    margin-bottom: 20px;
    line-height: 1.6;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
}

.article-footer {
    margin-top: auto;
    display: flex;
    align-items: center;
    gap: 12px;

    .article-stats {
        margin-left: auto;
        justify-content: center;
        width: 200px;
    }
}

.mobile-meta-row {
    display: none;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    margin-top: auto;

    .article-date {
        font-size: 0.8rem;
    }

    .article-stats {
        justify-content: flex-end;
        margin-left: auto;
        flex: 0 0 auto;
    }
}

.article-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;

    .category-tag {
        margin: 0;
        font-weight: 600;
    }

    .article-tag {
        margin: 0;
    }
}

// 右侧区域
.article-right {
    display: flex;
    flex-direction: column;
    gap: 12px;
    width: 200px;
    flex-shrink: 0;
}

.article-cover {
    width: 100%;
    height: 130px;
    border-radius: 8px;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;

    img {
        width: 100%;
        height: 100%;
        object-fit: cover;
        transition: transform 0.3s ease;
    }

    &:hover img {
        transform: scale(1.05);
    }
}

.mobile-cover {
    display: none;
    margin-bottom: 12px;
}

.desktop-cover {
    display: flex;
}

.article-stats {
    display: flex;
    justify-content: center;
    gap: 12px;

    .stat-item {
        display: flex;
        align-items: center;
        gap: 4px;
        color: #666;
        font-size: 0.85rem;

        .el-icon {
            font-size: 1rem;
        }

        .hero-icon {
            width: 1em;
            height: 1em;
            stroke-width: 2;
        }

        svg {
            width: 1em;
            height: 1em;
            font-size: 0.95rem;
        }

        &.is-liked {
            color: var(--primary-color);
        }
    }
}

@media (max-width: 768px) {
    .article-card {
        flex-direction: column;
        padding: 20px;
    }

    .mobile-meta-row {
        display: flex;
    }

    .article-footer {
        display: none;
    }

    .article-right .article-stats {
        display: none;
    }

    .article-stats {
        gap: 6px;
    }

    .article-stats .stat-item {
        gap: 3px;
        font-size: 0.78rem;
    }

    .article-stats .stat-item .el-icon {
        font-size: 0.85rem;
    }

    .article-stats .stat-item .hero-icon,
    .article-stats .stat-item svg {
        width: 0.9em;
        height: 0.9em;
    }

    .article-right {
        width: 100%;
        flex-direction: row;
        gap: 15px;
    }

    .article-cover {
        width: 120px;
        height: 90px;
    }

    .mobile-cover {
        display: flex;
        width: 100%;
        height: 160px;
    }

    .desktop-cover {
        display: none;
    }

    .article-stats {
        flex: 1;
        flex-direction: row;
        justify-content: space-around;
        align-items: center;
    }

    .mobile-meta-row .article-stats {
        flex: 0 0 auto;
        justify-content: flex-end;
    }

    .article-right.no-cover {
        flex-direction: column;
    }

    .article-right.no-cover .article-stats {
        justify-content: flex-start;
        gap: 16px;
    }
}

@media (max-width: 600px) {
    .article-header {
        flex-direction: row;
        align-items: center;
        gap: 8px;
    }

    .article-title {
        font-size: 1.2rem;
    }

    .article-date {
        font-size: 0.8rem;
    }

    .article-right {
        flex-direction: column;
    }

    .article-cover {
        width: 100%;
        height: 150px;
    }

    .mobile-cover {
        height: 170px;
    }

    .article-stats {
        flex-direction: row;
        justify-content: space-around;
    }

    .article-right.no-cover .article-stats {
        justify-content: flex-start;
        gap: 16px;
    }
}
</style>
