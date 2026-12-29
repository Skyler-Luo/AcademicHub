<template>
    <div class="comment-item" :id="`comment-${comment.id}`">
        <div class="comment-main">
            <div class="comment-avatar">
                <el-avatar :size="avatarSize" :src="authorAvatar" class="comment-avatar__img"
                    @error="handleAvatarError">
                    {{ authorInitial }}
                </el-avatar>
            </div>
            <div class="comment-content">
                <div class="comment-header">
                    <span class="author-name">{{ authorName }}</span>
                    <span class="comment-time">{{ formatTime(comment.created_at || comment.created) }}</span>
                </div>

                <!-- 回复引用 -->
                <div v-if="comment.parent_id || comment.parent_author" class="reply-to">
                    回复 <span class="reply-author">@{{ parentAuthorName }}</span>
                </div>


                <!-- 评论内容 -->
                <div class="comment-body">
                    <MarkdownPreview :content="comment.content" />
                </div>

                <!-- 评论图片 -->
                <div v-if="comment.images && comment.images.length" class="comment-images">
                    <el-image v-for="(img, index) in comment.images" :key="index" :src="img.url || img"
                        :preview-src-list="comment.images.map(i => i.url || i)" :initial-index="index" fit="cover"
                        class="comment-image" />
                </div>

                <!-- 操作栏 -->
                <div class="comment-actions">
                    <button type="button" class="action-item" :class="{ 'is-liked': comment.is_liked }"
                        :aria-label="comment.is_liked ? '取消点赞' : '点赞'" :aria-pressed="!!comment.is_liked"
                        :disabled="comment.likePending" @click="handleLike">
                        <HandThumbUpIcon class="hero-icon" />
                        {{ comment.like_count || 0 }}
                    </button>
                    <span class="action-item" @click="toggleReply">
                        <el-icon>
                            <ChatDotRound />
                        </el-icon>
                        回复
                    </span>
                    <span v-if="canDelete" class="action-item delete" @click="handleDelete">
                        <el-icon>
                            <Delete />
                        </el-icon>
                        删除
                    </span>
                </div>

                <!-- 回复输入框 -->
                <div v-if="showReplyInput" class="reply-input">
                    <CommentEditor v-model="replyContent" :rows="3" :max-images="0" :show-cancel="true" submit-text="回复"
                        :submitting="replyLoading" :placeholder="`回复 @${replyTargetName}...`" @submit="submitReply"
                        @cancel="cancelReply" />
                </div>

            </div>
        </div>

        <!-- 子评论 -->
        <div v-if="comment.replies && comment.replies.length" class="comment-replies">
            <CommentItem v-for="reply in comment.replies" :key="reply.id" :comment="reply" @reply="handleChildReply"
                @like="$emit('like', $event)" @delete="$emit('delete', $event)" />
        </div>
    </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import 'element-plus/es/components/message-box/style/css'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ChatDotRound, Delete } from '@element-plus/icons-vue'
import { HandThumbUpIcon } from '@heroicons/vue/24/outline'
import { useAuthStore } from '@/store/auth'
import MarkdownPreview from './MarkdownPreview.vue'
import CommentEditor from './CommentEditor.vue'


const props = defineProps({
    comment: {
        type: Object,
        required: true
    }
})

const emit = defineEmits(['reply', 'like', 'delete'])

const authStore = useAuthStore()

// 状态
const showReplyInput = ref(false)
const replyContent = ref('')
const replyLoading = ref(false)

const avatarLoadError = ref(false)
const avatarSize = computed(() => {
    if (props.comment.parent_id || props.comment.parent) {
        return 32
    }
    return 40
})

// 作者头像
const authorAvatar = computed(() => {
    if (avatarLoadError.value) return ''
    return props.comment.author?.avatar || ''
})

// 作者名称
const authorName = computed(() => {
    return props.comment.author?.username || props.comment.author?.name || '匿名用户'
})

const authorInitial = computed(() => {
    return (authorName.value || '').charAt(0).toUpperCase()
})

const parentAuthorName = computed(() => {
    // 优先使用后端直接返回的 parent_author 字段
    if (props.comment.parent_author) {
        return props.comment.parent_author
    }
    // 降级方案：从嵌套的 parent 对象获取
    if (props.comment.parent?.author?.username) {
        return props.comment.parent.author.username
    }
    if (props.comment.parent?.author?.name) {
        return props.comment.parent.author.name
    }
    // 默认值
    return '用户'
})

const replyTargetName = computed(() => {
    return props.comment.author?.username || props.comment.author?.name || '用户'
})

// 是否可以删除
const canDelete = computed(() => {


    if (!authStore.user) return false
    // 作者或管理员可以删除
    return authStore.user.id === props.comment.author?.id || authStore.user.role === 'admin'
})

// 格式化时间
const formatTime = (dateString) => {
    if (!dateString) return ''
    const date = new Date(dateString)
    const now = new Date()
    const diff = now - date

    // 小于1分钟
    if (diff < 60000) return '刚刚'
    // 小于1小时
    if (diff < 3600000) return `${Math.floor(diff / 60000)} 分钟前`
    // 小于24小时
    if (diff < 86400000) return `${Math.floor(diff / 3600000)} 小时前`
    // 小于7天
    if (diff < 604800000) return `${Math.floor(diff / 86400000)} 天前`

    return date.toLocaleDateString('zh-CN', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    })
}

const handleAvatarError = () => {
    avatarLoadError.value = true
}


// 点赞
const handleLike = () => {
    emit('like', props.comment)
}

// 切换回复输入框
const toggleReply = () => {
    if (replyLoading.value) return
    showReplyInput.value = !showReplyInput.value
    if (!showReplyInput.value) {
        replyContent.value = ''
    }
}

// 取消回复
const cancelReply = () => {
    showReplyInput.value = false
    replyContent.value = ''
}

// 提交回复
const submitReply = () => {
    if (replyLoading.value || !replyContent.value.trim()) return
    replyLoading.value = true
    emit('reply', props.comment, replyContent.value.trim(), success => {
        replyLoading.value = false
        if (success) cancelReply()
    })
}

// 删除评论
const handleDelete = async () => {
    try {
        await ElMessageBox.confirm('确定要删除这条评论吗？', '提示', {
            confirmButtonText: '确定',
            cancelButtonText: '取消',
            type: 'warning'
        })
        emit('delete', props.comment)
    } catch {
        // 用户取消
    }
}

// 处理子评论的回复事件
const handleChildReply = (...args) => emit('reply', ...args)
</script>

<style lang="scss" scoped>
.comment-item {
    background: white;
    border-radius: 8px;
    padding: 16px;
}

.comment-main {
    display: flex;
    gap: 12px;
}

.comment-avatar {
    flex-shrink: 0;

    .comment-avatar__img {
        background-color: var(--el-avatar-bg-color);
        color: var(--el-avatar-text-color);
    }
}

.comment-content {
    flex: 1;
    min-width: 0;
}

.comment-header {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 8px;

    .author-name {
        font-weight: 500;
        color: #333;
    }

    .comment-time {
        font-size: 0.85rem;
        color: #999;
    }
}

.reply-to {
    font-size: 0.9rem;
    color: #666;
    margin-bottom: 8px;

    .reply-author {
        color: var(--primary-color);
    }
}

.comment-body {
    margin-bottom: 12px;
    line-height: 1.6;
    color: #333;

    :deep(.markdown-preview) {
        font-size: 0.95rem;

        p {
            margin-bottom: 8px;
        }
    }
}

.comment-images {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 12px;

    .comment-image {
        max-width: 100%;
        width: auto;
        max-height: 300px;
        border-radius: 4px;
        cursor: pointer;
        object-fit: contain;

        // 如果只有一张图片，可以显示更大
        &:only-child {
            max-width: 400px;
        }
    }
}

.comment-actions {
    display: flex;
    gap: 20px;

    button.action-item {
        border: 0;
        padding: 0;
        background: none;
        font: inherit;

        &:disabled { cursor: progress; }
    }

    .action-item {
        display: flex;
        align-items: center;
        gap: 4px;
        font-size: 0.9rem;
        color: #666;
        cursor: pointer;
        transition: color 0.2s;

        .hero-icon {
            width: 1em;
            height: 1em;
            stroke-width: 2;
        }

        &:hover {
            color: var(--primary-color);
        }

        &.is-liked {
            color: var(--primary-color);
        }

        &.delete:hover {
            color: #f56c6c;
        }
    }
}

.reply-input {
    margin-top: 12px;
}


.comment-replies {
    margin-top: 16px;
    margin-left: 52px;
    padding-left: 16px;
    border-left: 2px solid #f0f0f0;

    .comment-item {
        padding: 12px;
        background: #fafafa;

        &:not(:last-child) {
            margin-bottom: 12px;
        }
    }

    .comment-avatar__img {
        background-color: var(--el-avatar-bg-color);
        color: var(--el-avatar-text-color);
    }
}

@media (max-width: 600px) {
    .comment-avatar__img {
        background-color: #f0f0f0;
    }

    .comment-replies {
        margin-left: 20px;
        padding-left: 12px;
    }
}
</style>

// 高亮评论动画
.comment-item.highlight-comment {
animation: highlight-pulse 2s ease-in-out;
background: linear-gradient(135deg, rgba(26, 86, 219, 0.08), rgba(79, 70, 229, 0.08));
}

@keyframes highlight-pulse {
0%, 100% {
background: white;
box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}
50% {
background: linear-gradient(135deg, rgba(26, 86, 219, 0.12), rgba(79, 70, 229, 0.12));
box-shadow: 0 4px 16px rgba(26, 86, 219, 0.2);
}
}
