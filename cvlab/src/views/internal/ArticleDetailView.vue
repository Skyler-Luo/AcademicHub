<template>
    <div class="article-detail-view">
        <!-- 加载状态 - 骨架屏 -->
        <div v-if="loading" class="loading-container">
            <div class="skeleton-header shimmer"></div>
            <div class="container">
                <div class="skeleton-detail-content">
                    <div class="skeleton-title shimmer"></div>
                    <div class="skeleton-meta">
                        <div class="skeleton-avatar shimmer"></div>
                        <div class="skeleton-info shimmer"></div>
                        <div class="skeleton-tag shimmer"></div>
                    </div>
                    <div class="skeleton-body">
                        <div class="skeleton-text shimmer" v-for="i in 12" :key="i"></div>
                    </div>
                </div>
            </div>
        </div>

        <!-- 文章不存在 -->
        <div v-else-if="!article" class="not-found">
            <div class="container">
                <el-empty description="文章不存在或已被删除">
                    <el-button type="primary" @click="goBack">返回文章列表</el-button>
                </el-empty>
            </div>
        </div>

        <!-- 文章内容 -->
        <template v-else>
            <header class="article-header">
                <div class="container">
                    <!-- 返回按钮 -->
                    <div class="back-navigation">
                        <el-button 
                            text 
                            @click="goBackToList"
                            class="back-btn"
                        >
                            <el-icon><ArrowLeft /></el-icon>
                            {{ t('articleDetail.backToList') }}
                        </el-button>
                    </div>

                    <div class="article-meta">
                        <h1 class="article-title">{{ article.title }}</h1>

                        <div class="article-info">
                            <div class="author-info">
                                <el-avatar :size="avatarSize" :src="authorAvatar" class="author-avatar" @error="handleAvatarError">
                                    {{ authorInitial }}
                                </el-avatar>
                                <span class="author-name">{{ authorName }}</span>
                            </div>

                            <div class="article-meta-info">
                                <span class="meta-item">
                                    <el-icon><Calendar /></el-icon>
                                    {{ formatDate(article.published_at || article.created_at) }}
                                </span>
                                <span class="meta-item">
                                    <el-icon><View /></el-icon>
                                    {{ article.view_count || 0 }} 阅读
                                </span>
                                <span class="meta-item">
                                    <el-icon><ChatDotRound /></el-icon>
                                    {{ article.comment_count || 0 }} 评论
                                </span>
                                <span class="meta-item" v-if="article.word_count">
                                    <el-icon><Document /></el-icon>
                                    {{ article.word_count }} 字
                                </span>
                            </div>
                        </div>
                    </div>
                </div>
            </header>

            <section class="article-content">
                <div class="container">
                    <div class="content-wrapper">
                        <!-- 分类和标签 -->
                        <div class="article-meta-tags">
                            <!-- 分类 -->
                            <div class="meta-group" v-if="article.category">
                                <span class="meta-label">分类:</span>
                                <el-tag type="primary" effect="plain">{{ article.category.title }}</el-tag>
                            </div>

                            <!-- 标签 -->
                            <div class="meta-group" v-if="article.tags && article.tags.length">
                                <span class="meta-label">标签:</span>
                                <el-tag 
                                    v-for="tag in article.tags" 
                                    :key="tag" 
                                    size="small" 
                                    effect="plain"
                                    class="article-tag"
                                >
                                    {{ tag }}
                                </el-tag>
                            </div>
                        </div>

                        <!-- Markdown 渲染内容 -->
                        <div class="markdown-content">
                            <!-- 使用前端 MarkdownPreview 组件渲染，支持代码高亮和数学公式 -->
                            <MarkdownPreview :content="article.body || ''" />
                        </div>

                        <!-- 操作按钮 -->
                        <div class="article-actions">
                            <el-button 
                                :type="article.is_liked ? 'primary' : 'default'" 
                                :plain="!article.is_liked"
                                @click="handleLike"
                                :loading="likeLoading"
                            >
                                <HandThumbUpIcon class="hero-icon" style="margin-right: 4px;" />
                                {{ article.is_liked ? '已点赞' : '点赞' }}
                                ({{ article.like_count || 0 }})
                            </el-button>

                            <el-button 
                                :type="article.is_favorited ? 'warning' : 'default'"
                                :plain="!article.is_favorited"
                                @click="handleFavorite"
                                :loading="favoriteLoading"
                            >
                                <el-icon><Star /></el-icon>
                                {{ article.is_favorited ? '已收藏' : '收藏' }}
                            </el-button>

                            <el-button 
                                plain 
                                class="share-btn"
                                @click="shareArticle"
                            >
                                <el-icon><Share /></el-icon>
                                分享
                            </el-button>


                            <el-button 
                                v-if="canManageArticle"
                                type="warning" 
                                plain 
                                @click="editArticle"
                            >
                                <el-icon><Edit /></el-icon>
                                编辑
                            </el-button>

                            <el-popconfirm
                                v-if="canManageArticle"
                                title="确定要删除这篇文章吗？"
                                confirm-button-text="确定"
                                cancel-button-text="取消"
                                @confirm="handleDelete"
                            >
                                <template #reference>
                                    <el-button type="danger" plain :loading="deleteLoading">
                                        <el-icon><Delete /></el-icon>
                                        删除
                                    </el-button>
                                </template>
                            </el-popconfirm>
                        </div>
                    </div>
                </div>
            </section>

            <!-- 评论区 -->
            <section class="comments-section">
                <div class="container">
                    <h3 class="section-title">评论 ({{ article.comment_count || 0 }})</h3>
                    
                    <!-- 评论编辑器 -->
                    <div class="comment-form">
                        <CommentEditor
                            ref="commentEditorRef"
                            v-model="newComment"
                            placeholder="写下你的评论..."
                            @submit="submitComment"
                            :submitting="commentLoading"
                        />
                    </div>

                    <!-- 评论列表 -->
                    <div v-if="commentsLoading" class="comments-loading">
                        <el-skeleton :rows="3" animated />
                    </div>
                    <div v-else-if="comments.length === 0" class="no-comments">
                        <p>暂无评论，来发表第一条评论吧！</p>
                    </div>
                    <div v-else class="comments-list">
                        <CommentItem
                            v-for="comment in comments"
                            :key="comment.id"
                            :comment="comment"
                            @reply="handleReply"
                            @like="handleCommentLike"
                            @delete="handleCommentDelete"
                        />
                    </div>
                    <el-pagination :pager-count="5"
                        v-if="rootCount > pageSize"
                        :current-page="commentPage"
                        :page-size="pageSize"
                        :total="rootCount"
                        layout="prev, pager, next"
                        @current-change="changeCommentPage"
                    />
                </div>
            </section>
        </template>
    </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import { 
    Calendar, View, ChatDotRound, Star, 
    Share, Edit, Delete, Document, ArrowLeft
} from '@element-plus/icons-vue'
import { HandThumbUpIcon } from '@heroicons/vue/24/outline'
import { useAuthStore } from '@/store/auth'
import MarkdownPreview from '@/components/internal/MarkdownPreview.vue'
import CommentEditor from '@/components/internal/CommentEditor.vue'
import CommentItem from '@/components/internal/CommentItem.vue'
import { canEditArticle, getArticle, likeArticle, favoriteArticle, deleteArticle } from '@/services/articles'
import { getComments, createComment, toggleCommentLike, deleteComment } from '@/services/comments'

const route = useRoute()
const router = useRouter()
const { t } = useI18n()
const authStore = useAuthStore()
const articleId = route.params.id
const commentEditorRef = ref(null)

// 状态
const loading = ref(true)
const article = ref(null)
const comments = ref([])
const commentPage = ref(1)
const pageSize = 20
const rootCount = ref(0)
let commentRequest = 0
const commentsLoading = ref(false)
const newComment = ref('')
const commentLoading = ref(false)
const likeLoading = ref(false)
const favoriteLoading = ref(false)
const deleteLoading = ref(false)

const avatarLoadError = ref(false)
const avatarSize = 40

// 作者头像
const authorAvatar = computed(() => {
    if (avatarLoadError.value) return ''
    return article.value?.author?.avatar || ''
})

// 作者名称
const authorName = computed(() => {
    return article.value?.author?.username || article.value?.author?.name || '匿名用户'
})

const authorInitial = computed(() => {
    return (authorName.value || '').charAt(0).toUpperCase()
})

const canManageArticle = computed(() => canEditArticle(article.value, authStore.user))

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

// 获取文章详情
const fetchArticle = async () => {
    loading.value = true
    try {
        article.value = await getArticle(articleId)
    } catch (error) {
        article.value = null
    } finally {
        loading.value = false
    }
}

// 分页以顶级评论计数，标题保留包含回复的总数。
const fetchComments = async (page = 1, focus) => {
    const request = ++commentRequest
    commentsLoading.value = true
    try {
        const response = await getComments({ article: articleId, page, pageSize, focus })
        if (request !== commentRequest) return false
        comments.value = response.results
        commentPage.value = response.page
        rootCount.value = response.count
        return true
    } catch (error) {
        if (request === commentRequest && page > 1 && error.response?.status === 404) {
            return fetchComments(1)
        }
        return false
    } finally {
        if (request === commentRequest) commentsLoading.value = false
    }
}

const changeCommentPage = async page => {
    if (await fetchComments(page)) {
        await nextTick()
        document.querySelector('.comments-section')?.scrollIntoView({ block: 'start' })
    }
}

// 点赞文章
const handleLike = async () => {
    likeLoading.value = true
    try {
        const result = await likeArticle(articleId)
        article.value.is_liked = result.liked
        article.value.like_count = result.like_count
        ElMessage.success(result.liked ? '点赞成功' : '已取消点赞')
    } catch (error) {
    } finally {
        likeLoading.value = false
    }
}

// 收藏文章
const handleFavorite = async () => {
    favoriteLoading.value = true
    try {
        const result = await favoriteArticle(articleId)
        article.value.is_favorited = result.favorited
        ElMessage.success(result.favorited ? '收藏成功' : '已取消收藏')
    } catch (error) {
    } finally {
        favoriteLoading.value = false
    }
}

// 分享文章
const shareArticle = async () => {
    const url = window.location.href
    try {
        await navigator.clipboard.writeText(url)
        ElMessage.success('链接已复制到剪贴板')
    } catch {
        window.prompt('请复制文章链接', url)
    }
}

// 编辑文章
const editArticle = () => {
    router.push(`/community/articles/edit/${articleId}`)
}

// 删除文章
const handleDelete = async () => {
    deleteLoading.value = true
    try {
        await deleteArticle(articleId)
        ElMessage.success('文章已删除')
        router.push('/community/articles')
    } catch (error) {
    } finally {
        deleteLoading.value = false
    }
}

// 提交评论
const submitComment = async (commentData) => {
    if (commentLoading.value) return
    if (!commentData.content?.trim() && !commentData.images?.length) {
        ElMessage.warning('请输入评论内容')
        return
    }
    
    commentLoading.value = true
    try {
        const payload = {
            article_id: Number(articleId),
            content: commentData.content
        }
        
        // 如果有图片，添加到请求中
        if (commentData.images && commentData.images.length > 0) {
            payload.uploaded_images = commentData.images
        }
        
        await createComment(payload)

        newComment.value = ''
        // 清空编辑器（包括图片）
        if (commentEditorRef.value) {
            commentEditorRef.value.clear()
        }
        
        ElMessage.success('评论发表成功')
        // 刷新评论列表和文章评论数
        await fetchComments()
        article.value.comment_count = (article.value.comment_count || 0) + 1
    } catch (error) {
        ElMessage.error('发表评论失败')
    } finally {
        commentLoading.value = false
    }
}

// 回复评论
const handleReply = async (parentComment, content, done) => {
    if (!content || !content.trim()) {
        ElMessage.warning('请输入回复内容')
        done?.(false)
        return
    }
    try {
        const newReply = await createComment({
            article_id: Number(articleId),
            content: content.trim(),
            parent_id: parentComment.id
        })
        done?.(true)
        ElMessage.success('回复成功')
        await fetchComments(commentPage.value, newReply.id)
        article.value.comment_count = (article.value.comment_count || 0) + 1
    } catch (error) {
        done?.(false)
        const errorMsg = error.response?.data?.content?.[0] 
            || error.response?.data?.detail 
            || '回复失败'
        ElMessage.error(errorMsg)
    }
}

// 点赞评论
const handleCommentLike = async (comment) => {
    try {
        await toggleCommentLike(comment)
    } catch (error) {
        if (error.response?.status === 404) ElMessage.warning('该评论已不存在')
    }
}

// 删除评论
const handleCommentDelete = async (comment) => {
    try {
        await deleteComment(comment.id)
        ElMessage.success('评论已删除')
        await fetchComments(commentPage.value)
        article.value.comment_count = Math.max(0, (article.value.comment_count || 0) - 1)
    } catch (error) {
    }
}

// 返回文章列表
const goBackToList = () => {
    router.push('/community/articles')
}

// 返回列表（保持兼容性）
const goBack = () => {
    router.push('/community/articles')
}

// 同一篇文章中点击另一条通知时，路由只改变 hash。
const loadCommentTarget = async hash => {
    const focus = /^#comment-(\d+)$/.exec(hash)?.[1]
    if (!await fetchComments(1, focus) || !focus) return
    await nextTick()
    const target = document.getElementById('comment-' + focus)
    if (target) {
        target.scrollIntoView({ behavior: 'smooth', block: 'center' })
        target.classList.add('highlight-comment')
        setTimeout(() => target.classList.remove('highlight-comment'), 2000)
    } else {
        ElMessage.info('对应评论已不存在')
    }
}

watch(() => route.hash, hash => {
    if (article.value && route.params.id === articleId) loadCommentTarget(hash)
})

onMounted(async () => {
    await fetchArticle()
    if (article.value && route.params.id === articleId) await loadCommentTarget(route.hash)
})
</script>

<style lang="scss" scoped>
.article-detail-view {
    padding-bottom: 60px;
    background-color: var(--internal-bg-color);
}

.loading-container {
    padding-bottom: 60px;
}

.not-found {
    padding: 60px 0;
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

.skeleton-header {
    height: 280px;
    background: linear-gradient(90deg, #e0e0e0 25%, #d8d8d8 50%, #e0e0e0 75%);
    background-size: 200% 100%;
    animation: shimmer 1.5s infinite;
}

.skeleton-detail-content {
    max-width: 800px;
    margin: -60px auto 0;
    padding: 0 20px;
    position: relative;
    z-index: 1;

    .skeleton-title {
        height: 40px;
        width: 80%;
        margin-bottom: 24px;
    }

    .skeleton-meta {
        display: flex;
        align-items: center;
        gap: 16px;
        margin-bottom: 30px;
    }

    .skeleton-avatar {
        width: 44px;
        height: 44px;
        border-radius: 50%;
    }

    .skeleton-info {
        height: 18px;
        width: 120px;
    }

    .skeleton-tag {
        height: 24px;
        width: 70px;
        border-radius: 12px;
    }

    .skeleton-body {
        background: white;
        border-radius: 12px;
        padding: 40px;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
    }

    .skeleton-text {
        height: 18px;
        margin-bottom: 18px;

        &:nth-child(odd) {
            width: 100%;
        }

        &:nth-child(even) {
            width: 85%;
        }

        &:last-child {
            width: 60%;
            margin-bottom: 0;
        }
    }
}

.article-header {
    background: linear-gradient(120deg, var(--primary-color), var(--secondary-color));
    padding: 50px 0 40px;
    color: white;

    .back-navigation {
        max-width: 800px;
        margin: 0 auto 20px;
        
        .back-btn {
            color: rgba(255, 255, 255, 0.8);
            padding: 0;
            background: none;
            border: none;
            transition: all 0.3s ease;
            
            &:hover {
                color: white;
                background: none;
                border: none;
                transform: translateX(-2px);
            }
            
            .el-icon {
                margin-right: 6px;
            }
        }
    }

    .article-meta {
        max-width: 800px;
        margin: 0 auto;

        .category-tag {
            margin-bottom: 16px;
        }

        .article-title {
            font-size: 2.5rem;
            margin-bottom: 20px;
            line-height: 1.3;
            font-weight: 700;
        }

        .article-info {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 20px;
        }

        .author-info {
            display: flex;
            align-items: center;

            .author-avatar {
                width: 40px;
                height: 40px;
                border-radius: 50%;
                object-fit: cover;
                margin-right: 12px;
                background-color: var(--el-avatar-bg-color);
                color: var(--el-avatar-text-color);
            }

            .author-name {
                font-weight: 500;
                font-size: 1.1rem;
            }
        }

        .article-meta-info {
            display: flex;
            gap: 20px;

            .meta-item {
                display: flex;
                align-items: center;
                gap: 5px;
                opacity: 0.9;

                .el-icon {
                    font-size: 1.1rem;
                }
            }
        }
    }
}

.article-content {
    margin-top: 40px;

    .content-wrapper {
        max-width: 800px;
        margin: 0 auto;
        background: white;
        padding: 40px;
        border-radius: 8px;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
    }

    .article-meta-tags {
        display: flex;
        flex-wrap: wrap;
        gap: 20px;
        margin-bottom: 30px;

        .meta-group {
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 10px;
        }

        .meta-label {
            color: #666;
            font-size: 0.95rem;
            font-weight: 500;
        }

        .article-tag {
            margin: 0;
        }
    }

    .markdown-content {
        margin-bottom: 40px;
    }

    .article-actions {
        display: flex;
        flex-wrap: wrap;
        gap: 15px;
        padding-top: 20px;
        border-top: 1px solid #eee;

        .hero-icon {
            width: 1em;
            height: 1em;
            stroke-width: 2;
        }

        .share-btn {
            --share-green: #67c23a;
            color: var(--share-green);
            border-color: rgba(103, 194, 58, 0.35);
            background: rgba(103, 194, 58, 0.08);
            font-weight: 500;
            &:hover {
                color: white;
                background: var(--share-green);
                border-color: var(--share-green);
            }
        }
    }
}


.comments-section {
    scroll-margin-top: 90px;

    .el-pagination {
        justify-content: center;
        margin-top: 24px;
    }
    max-width: 800px;
    margin: 40px auto 0;
    padding: 0 20px;

    .section-title {
        font-size: 1.5rem;
        margin-bottom: 20px;
        font-weight: 600;
    }

    .comment-form {
        margin-bottom: 30px;
    }

    .comments-loading {
        padding: 20px;
        background: white;
        border-radius: 8px;
    }

    .no-comments {
        text-align: center;
        padding: 40px 20px;
        background: white;
        border-radius: 8px;
        color: #666;
    }

    .comments-list {
        display: flex;
        flex-direction: column;
        gap: 0;

        /* 顶层评论之间的分隔线 */
        :deep(.comment-item) {
            padding: 16px 0;
        }

        :deep(.comment-item + .comment-item) {
            border-top: 1.5px solid #dcdfe6;
            margin-top: 4px;
        }
    }
}



@media (max-width: 768px) {
    .article-header {
        padding: 40px 0 30px;

        .back-navigation {
            margin-bottom: 15px;
            
            .back-btn {
                font-size: 14px;
                padding: 8px 16px;
            }
        }

        .article-meta {
            .article-title {
                font-size: 1.8rem;
            }

            .article-info {
                flex-direction: column;
                align-items: flex-start;
                gap: 15px;
            }

            .article-meta-info {
                flex-wrap: wrap;
                gap: 12px;
                max-width: 100%;

                .meta-item {
                    font-size: 12px;
                    line-height: 1.2;
                    flex: 0 0 auto;
                    white-space: nowrap;
                }

                .el-icon {
                    font-size: 1rem;
                }
            }
        }
    }

    .article-content {
        .content-wrapper {
            padding: 20px;
        }

        .article-actions {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 10px;
            justify-items: stretch;

            .el-button {
                width: 100%;
                margin: 0;
            }

            .el-button + .el-button {
                margin-left: 0;
            }
        }
    }
}

@media (max-width: 480px) {
    .article-header {
        .article-meta {
            .article-meta-info {
                gap: 10px;

                .meta-item {
                    flex: 0 0 auto;
                    white-space: nowrap;
                }
            }
        }
    }

    .article-content {
        .article-actions {
            grid-template-columns: 1fr;
            gap: 8px;
            justify-items: stretch;
        }
    }
}

// 评论高亮动画
@keyframes highlight-fade {
  0% {
    background-color: rgba(255, 235, 59, 0.3);
  }
  100% {
    background-color: transparent;
  }
}

:deep(.highlight-comment) {
  animation: highlight-fade 2s ease-out;
}
</style>
