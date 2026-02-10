<template>
  <div class="resource-card">
    <!-- 文件预览区域 -->
    <div class="card-preview" :style="{ background: previewBackground }">
      <el-icon class="file-icon" :style="{ color: fileTypeInfo.color }">
        <component :is="iconComponent" />
      </el-icon>
      <div class="file-extension">{{ fileExtension }}</div>
    </div>

    <!-- 文件信息区域 -->
    <div class="card-content">
      <!-- 文件类型标签 -->
      <el-tag size="small" :type="tagType" effect="plain" class="type-tag">
        {{ fileTypeInfo.label }}
      </el-tag>

      <!-- 文件名 -->
      <h3 class="file-name" :title="fileName">{{ fileName }}</h3>

      <!-- 文件描述 -->
      <p v-if="document.description" class="file-description">
        {{ document.description }}
      </p>
      <p v-else class="file-description empty">暂无描述</p>

      <!-- 文件元信息 -->
      <div class="file-meta">
        <div class="meta-item">
          <el-icon><User /></el-icon>
          <span>{{ document.author_name || '未知' }}</span>
        </div>
        <div class="meta-item">
          <el-icon><Clock /></el-icon>
          <span>{{ formatDate(document.upload_time) }}</span>
        </div>
        <div class="meta-item" v-if="fileSize">
          <el-icon><Document /></el-icon>
          <span>{{ fileSize }}</span>
        </div>
      </div>
    </div>

    <!-- 操作按钮区域 -->
    <div class="card-actions" :class="{ 'has-delete': canDelete }">
      <el-button type="primary" size="small" @click="handleDownload" class="action-btn download-btn">
        <el-icon><Download /></el-icon>
        <span>{{ t('resources.download') }}</span>
      </el-button>
      <el-button
        v-if="canDelete"
        type="danger"
        size="small"
        plain
        @click="handleDelete"
        class="action-btn delete-btn"
      >
        <el-icon><Delete /></el-icon>
        <span>{{ t('common.delete') }}</span>
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { Clock, Download, Delete, Document, Picture, User } from '@element-plus/icons-vue'
import { getFileTypeInfo, getFileName } from '@/services/documents'
import { useAuthStore } from '@/store/auth'

const { t } = useI18n()
const authStore = useAuthStore()

const props = defineProps({
  document: {
    type: Object,
    required: true
  }
})

const emit = defineEmits(['download', 'delete'])

// 当前用户
const currentUser = computed(() => authStore.user || {})

// 文件类型信息
const fileTypeInfo = computed(() => {
  return getFileTypeInfo(props.document.file_type)
})

// 图标组件
const iconComponent = computed(() => {
  const iconName = fileTypeInfo.value.icon
  switch (iconName) {
    case 'Picture':
      return Picture
    default:
      return Document
  }
})

// 文件名
const fileName = computed(() => {
  return getFileName(props.document.file) || props.document.file
})

// 文件扩展名
const fileExtension = computed(() => {
  const name = fileName.value
  const lastDot = name.lastIndexOf('.')
  if (lastDot === -1) return ''
  return name.substring(lastDot + 1).toUpperCase()
})

// 文件大小（如果后端提供）
const fileSize = computed(() => {
  // 这里假设后端可能会提供文件大小，如果没有则不显示
  if (props.document.file_size) {
    return formatFileSize(props.document.file_size)
  }
  return null
})

// 预览背景色（使用更明显的渐变）
const previewBackground = computed(() => {
  const color = fileTypeInfo.value.color
  return `linear-gradient(135deg, ${color}20, ${color}40)`
})

// 标签类型
const tagType = computed(() => {
  const category = fileTypeInfo.value.category || ''
  const typeMap = {
    'image': 'success',
    'pdf': 'warning',
    'word': 'primary',
    'excel': 'success',
    'ppt': 'danger',
    'text': 'info'
  }
  return typeMap[category] || 'info'
})

// 是否可以删除（作者或管理员）
const canDelete = computed(() => {
  const user = currentUser.value
  if (!user || !user.id) {
    return false
  }
  
  // 检查是否是作者
  const documentAuthorId = typeof props.document.author === 'object' 
    ? props.document.author?.id 
    : props.document.author
  const isAuthor = documentAuthorId === user.id
  
  // 检查是否是管理员
  const isAdmin = user.role === 'admin' || user.is_staff === true
  
  return isAuthor || isAdmin
})

/**
 * 格式化日期
 */
function formatDate(dateStr) {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  const now = new Date()
  const diff = now - date
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  
  if (days === 0) return '今天'
  if (days === 1) return '昨天'
  if (days < 7) return `${days} 天前`
  if (days < 30) return `${Math.floor(days / 7)} 周前`
  
  return date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit'
  })
}

/**
 * 格式化文件大小
 */
function formatFileSize(bytes) {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

/**
 * 下载处理
 */
function handleDownload() {
  emit('download', props.document)
}

/**
 * 删除处理
 */
function handleDelete() {
  emit('delete', props.document)
}
</script>


<style lang="scss" scoped>
.resource-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1);
  border: 1px solid #f0f0f0;

  &:hover {
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.1);
    transform: translateY(-3px);
    border-color: var(--primary-color);
  }

  .card-preview {
    position: relative;
    height: 110px;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;

    .file-icon {
      font-size: 44px;
      opacity: 0.9;
      transition: all 0.3s ease;
    }

    .file-extension {
      position: absolute;
      bottom: 8px;
      right: 8px;
      background: rgba(255, 255, 255, 0.95);
      backdrop-filter: blur(10px);
      padding: 2px 8px;
      border-radius: 4px;
      font-size: 10px;
      font-weight: 600;
      color: #606266;
      box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08);
    }
  }

  &:hover .card-preview .file-icon {
    transform: scale(1.08);
  }

  .card-content {
    padding: 12px;
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 8px;

    .type-tag {
      align-self: flex-start;
      font-size: 10px;
      height: 20px;
      line-height: 20px;
      padding: 0 6px;
      border-radius: 3px;
    }

    .file-name {
      font-size: 14px;
      font-weight: 600;
      color: #303133;
      margin: 0;
      line-height: 1.3;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
      word-break: break-word;
      min-height: 36px;
    }

    .file-description {
      font-size: 12px;
      color: #606266;
      margin: 0;
      line-height: 1.4;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
      min-height: 34px;

      &.empty {
        color: #c0c4cc;
        font-style: italic;
      }
    }

    .file-meta {
      display: flex;
      flex-direction: column;
      gap: 4px;
      margin-top: auto;
      padding-top: 6px;
      border-top: 1px solid #f0f0f0;

      .meta-item {
        display: flex;
        align-items: center;
        gap: 4px;
        font-size: 11px;
        color: #909399;

        .el-icon {
          font-size: 12px;
        }

        span {
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
      }
    }
  }

  .card-actions {
    display: flex;
    gap: 6px;
    padding: 10px 12px;
    background: #fafafa;
    border-top: 1px solid #f0f0f0;

    &.has-delete {
      .download-btn {
        flex: 1;
      }
      
      .delete-btn {
        flex: 0 0 auto;
        min-width: 70px;
      }
    }

    .action-btn {
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 4px;
      font-size: 12px;
      height: 32px;
      border-radius: 6px;
      transition: all 0.3s ease;

      .el-icon {
        font-size: 14px;
      }

      &:hover {
        transform: translateY(-1px);
      }
      
      &.download-btn:not(.has-delete) {
        flex: 1;
      }
    }
    
    // 只有下载按钮时占满宽度
    &:not(.has-delete) .download-btn {
      flex: 1;
    }
  }
}

@media (max-width: 480px) {
  .resource-card {
    .card-preview {
      height: 100px;

      .file-icon {
        font-size: 40px;
      }
    }

    .card-content {
      padding: 10px;

      .file-name {
        font-size: 13px;
      }

      .file-description {
        font-size: 11px;
      }
      
      .file-meta {
        flex-direction: row;
        flex-wrap: wrap;
        gap: 8px;
      }
    }

    .card-actions {
      flex-direction: column;

      .action-btn {
        width: 100%;
      }
    }
  }
}

@media (max-width: 768px) {
  .resource-card {
    .card-actions {
      flex-direction: row;

      .action-btn {
        flex: 1;
        width: auto;
      }
    }
  }
}
</style>
