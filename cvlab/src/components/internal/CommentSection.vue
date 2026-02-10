<template>
  <div class="comment-section">
    <!-- 评论区标题 -->
    <div class="section-header">
      <h3 class="section-title">
        <el-icon><ChatDotRound /></el-icon>
        评论 <span v-if="totalCount > 0">({{ totalCount }})</span>
      </h3>
    </div>

    <!-- 评论编辑器 -->
    <div v-if="authStore.loggedIn" class="comment-editor-wrapper">
      <CommentEditor
        ref="editorRef"
        v-model="newCommentContent"
        :submitting="submitting"
        placeholder="写下你的评论..."
        submit-text="发表评论"
        @submit="handleSubmitComment"
        @images-change="handleImagesChange"
      />
    </div>
    <div v-else class="login-prompt">
      <el-alert
        title="请登录后发表评论"
        type="info"
        :closable="false"
        show-icon
      >
        <template #default>
          <router-link to="/login" class="login-link">立即登录</router-link>
        </template>
      </el-alert>
    </div>

    <!-- 评论列表 -->
    <div class="comment-list">
      <!-- 加载状态 -->
      <div v-if="loading" class="loading-state">
        <el-skeleton :rows="3" animated />
        <el-skeleton :rows="3" animated style="margin-top: 20px" />
      </div>

      <!-- 空状态 -->
      <div v-else-if="comments.length === 0" class="empty-state">
        <el-empty description="暂无评论，快来抢沙发吧~" />
      </div>

      <!-- 评论列表 -->
      <template v-else>
        <CommentItem
          v-for="comment in comments"
          :key="comment.id"
          :comment="comment"
          @reply="handleReply"
          @like="handleLike"
          @delete="handleDelete"
        />
      </template>
    </div>

    <!-- 分页 -->
    <div v-if="totalCount > pageSize" class="pagination-wrapper">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="totalCount"
        layout="prev, pager, next"
        @current-change="handlePageChange"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { ChatDotRound } from '@element-plus/icons-vue'
import { useAuthStore } from '@/store/auth'
import CommentEditor from './CommentEditor.vue'
import CommentItem from './CommentItem.vue'
import { 
  getComments, 
  createComment, 
  deleteComment, 
  likeComment 
} from '@/services/comments'

// Props
const props = defineProps({
  articleId: {
    type: [Number, String],
    required: true
  },
  pageSize: {
    type: Number,
    default: 10
  }
})

// Emits
const emit = defineEmits(['comment-added', 'comment-deleted', 'comments-loaded'])

// Store
const authStore = useAuthStore()

// Refs
const editorRef = ref(null)

// State
const comments = ref([])
const totalCount = ref(0)
const currentPage = ref(1)
const loading = ref(false)
const submitting = ref(false)
const newCommentContent = ref('')
const uploadedImages = ref([])

// 加载评论列表
const loadComments = async () => {
  loading.value = true
  try {
    const response = await getComments({
      article_id: props.articleId,
      page: currentPage.value,
      pageSize: props.pageSize
    })
    comments.value = (response.results || response.data || []).map(c => ({
      ...c,
      replies: c.replies || []
    }))
    totalCount.value = response.count || response.total || 0
    emit('comments-loaded', { count: totalCount.value })
  } catch (error) {
    ElMessage.error('加载评论失败')
  } finally {
    loading.value = false
  }
}


// 提交评论
const handleSubmitComment = async ({ content, images }) => {
  if (!content.trim() && images.length === 0) {
    ElMessage.warning('请输入评论内容')
    return
  }

  submitting.value = true
  try {
    const commentData = {
      article_id: Number(props.articleId),
      content: content.trim(),
      uploaded_images: images || []
    }

    
    const newComment = await createComment(commentData)
    
    // 添加到列表顶部
    comments.value.unshift({ ...newComment, replies: newComment.replies || [] })
    totalCount.value += 1
    
    // 清空编辑器
    newCommentContent.value = ''
    uploadedImages.value = []
    editorRef.value?.clear()
    
    ElMessage.success('评论发表成功')
    emit('comment-added', newComment)

  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '发表评论失败')
  } finally {
    submitting.value = false
  }
}

// 回复评论
const handleReply = async (parentComment, replyContent) => {
  if (!replyContent.trim()) {
    ElMessage.warning('请输入回复内容')
    return
  }

  try {
    // 不在内容中添加 @mention，因为前端会显示"回复 @xxx"标签
    const commentData = {
      article_id: Number(props.articleId),
      content: replyContent.trim(),
      parent_id: parentComment.id
    }

    const newReply = await createComment(commentData)
    
    // 将回复添加到父评论的 replies 数组
    if (!parentComment.replies) {
      parentComment.replies = []
    }
    parentComment.replies.push({ ...newReply, replies: newReply.replies || [] })
    totalCount.value += 1
    
    ElMessage.success('回复成功')
    emit('comment-added', newReply)
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '回复失败')
  }
}

// 点赞评论
const handleLike = async (comment) => {
  if (!authStore.loggedIn) {
    ElMessage.warning('请先登录')
    return
  }

  try {
    const response = await likeComment(comment.id)
    comment.is_liked = response.liked
    comment.like_count = response.like_count
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

// 删除评论
const handleDelete = async (comment) => {
  try {
    await deleteComment(comment.id)
    
    // 从列表中移除
    removeCommentFromList(comment.id)
    totalCount.value -= 1
    
    ElMessage.success('评论已删除')
    emit('comment-deleted', comment)
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '删除失败')
  }
}

// 从列表中移除评论（包括嵌套的回复）
const removeCommentFromList = (commentId) => {
  // 先检查顶级评论
  const index = comments.value.findIndex(c => c.id === commentId)
  if (index !== -1) {
    comments.value.splice(index, 1)
    return true
  }
  
  // 检查回复
  for (const comment of comments.value) {
    if (comment.replies) {
      const replyIndex = comment.replies.findIndex(r => r.id === commentId)
      if (replyIndex !== -1) {
        comment.replies.splice(replyIndex, 1)
        return true
      }
    }
  }
  return false
}

// 处理图片变化
const handleImagesChange = (images) => {
  uploadedImages.value = images
}

// 分页变化
const handlePageChange = (page) => {
  currentPage.value = page
  loadComments()
}

// 刷新评论列表
const refresh = () => {
  currentPage.value = 1
  loadComments()
}

// 监听文章 ID 变化
watch(() => props.articleId, () => {
  currentPage.value = 1
  loadComments()
})

// 初始化
onMounted(() => {
  loadComments()
})

// 暴露方法
defineExpose({
  refresh,
  loadComments
})
</script>

<style lang="scss" scoped>
.comment-section {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
}

.section-header {
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid #f0f0f0;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #333;
  
  .el-icon {
    color: var(--primary-color, #409eff);
  }
  
  span {
    font-weight: normal;
    color: #999;
  }
}

.comment-editor-wrapper {
  margin-bottom: 24px;
}

.login-prompt {
  margin-bottom: 24px;
  
  .login-link {
    color: var(--primary-color, #409eff);
    text-decoration: none;
    margin-left: 8px;
    
    &:hover {
      text-decoration: underline;
    }
  }
}

.comment-list {
  /* 顶层评论之间加入分隔线 */
  :deep(.comment-item) {
    padding: 16px 0;
  }

  :deep(.comment-item + .comment-item) {
    border-top: 1px solid #f0f0f0;
    margin-top: 0;
  }
}



.loading-state {
  padding: 20px 0;
}

.empty-state {
  padding: 40px 0;
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 24px;
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
}

@media (max-width: 768px) {
  .comment-section {
    padding: 16px;
    border-radius: 8px;
  }
  
  .section-title {
    font-size: 16px;
  }
}
</style>
