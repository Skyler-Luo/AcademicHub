<template>
  <div class="comment-editor">
    <!-- 工具栏 -->
    <div class="editor-toolbar">
      <el-button-group size="small">
        <el-tooltip content="粗体 (Ctrl+B)" placement="top">
          <el-button @click="insertFormat('**', '**')">
            <strong>B</strong>
          </el-button>
        </el-tooltip>
        <el-tooltip content="斜体 (Ctrl+I)" placement="top">
          <el-button @click="insertFormat('*', '*')">
            <em>I</em>
          </el-button>
        </el-tooltip>
        <el-tooltip content="行内代码" placement="top">
          <el-button @click="insertFormat('`', '`')">
            <code>&lt;/&gt;</code>
          </el-button>
        </el-tooltip>
        <el-tooltip content="链接" placement="top">
          <el-button @click="insertLink">
            🔗
          </el-button>
        </el-tooltip>
      </el-button-group>
      
      <div class="toolbar-right">
        <el-tooltip content="表情" placement="top">
          <el-button size="small" @click="toggleEmojiPicker">
            😀
          </el-button>
        </el-tooltip>
        <el-tooltip v-if="maxImages > 0" :content="`上传图片 (最多${maxImages}张)`" placement="top">
          <el-button size="small" :disabled="submitting || readingImages" @click="triggerImageUpload">
            📷
          </el-button>
        </el-tooltip>
        <el-tooltip content="预览" placement="top">
          <el-button 
            size="small" 
            :type="showPreview ? 'primary' : 'default'"
            @click="showPreview = !showPreview"
          >
            👁️
          </el-button>
        </el-tooltip>
      </div>
    </div>
    
    <!-- 表情选择器 -->
    <div v-if="showEmojiPicker" class="emoji-picker-container">
      <EmojiPicker @select="insertEmoji" />
    </div>
    
    <!-- 编辑区域 -->
    <div class="editor-content">
      <el-input
        ref="textareaRef"
        :disabled="submitting"
        v-model="content"
        type="textarea"
        :rows="rows"
        :placeholder="placeholder"
        :maxlength="maxLength"
        show-word-limit
        @keydown="handleKeydown"
      />
    </div>
    
    <!-- 预览区域 -->
    <div v-if="showPreview && content" class="preview-area">
      <div class="preview-label">预览</div>
      <MarkdownPreview :content="content" />
    </div>
    
    <!-- 图片预览 -->
    <div v-if="uploadedImages.length > 0" class="image-preview-list">
      <div 
        v-for="(image, index) in uploadedImages" 
        :key="index" 
        class="image-preview-item"
      >
        <img :src="image.url" :alt="image.name" />
        <el-button 
          class="remove-btn"
          :disabled="submitting"
          type="danger" 
          size="small" 
          circle
          @click="removeImage(index)"
        >
          ×
        </el-button>
      </div>
    </div>
    
    <!-- 隐藏的文件输入 -->
    <input
      v-if="maxImages > 0"
      ref="fileInputRef"
      type="file"
      accept="image/*"
      multiple
      style="display: none"
      @change="handleImageSelect"
    />
    
    <!-- 底部操作栏 -->
    <div class="editor-footer">
      <span class="hint-text">支持 Markdown 格式</span>
      <div class="footer-actions">
        <el-button v-if="showCancel" :disabled="submitting || readingImages" @click="handleCancel">取消</el-button>
        <el-button 
          type="primary" 
          :loading="submitting"
          :disabled="!canSubmit"
          @click="handleSubmit"
        >
          {{ submitText }}
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import EmojiPicker from './EmojiPicker.vue'
import MarkdownPreview from './MarkdownPreview.vue'

// Props
const props = defineProps({
  modelValue: {
    type: String,
    default: ''
  },
  placeholder: {
    type: String,
    default: '写下你的评论...'
  },
  rows: {
    type: Number,
    default: 4
  },
  maxLength: {
    type: Number,
    default: 2000
  },
  maxImages: {
    type: Number,
    default: 3
  },
  submitText: {
    type: String,
    default: '发表评论'
  },
  showCancel: {
    type: Boolean,
    default: false
  },
  submitting: {
    type: Boolean,
    default: false
  },
})

// Emits
const emit = defineEmits(['update:modelValue', 'submit', 'cancel', 'images-change'])

// Refs
const textareaRef = ref(null)
const fileInputRef = ref(null)

// State
const content = computed({
  get: () => props.modelValue,
  set: (value) => emit('update:modelValue', value)
})
const showEmojiPicker = ref(false)
const showPreview = ref(false)
const uploadedImages = ref([])
const readingImages = ref(false)

// 是否可以提交
const canSubmit = computed(() => {
  return !props.submitting && !readingImages.value && (content.value.trim().length > 0 || uploadedImages.value.length > 0)
})

// 切换表情选择器
const toggleEmojiPicker = () => {
  showEmojiPicker.value = !showEmojiPicker.value
}

// 插入表情
const insertEmoji = (emoji) => {
  insertAtCursor(emoji)
  showEmojiPicker.value = false
}

// 插入格式化文本
const insertFormat = (prefix, suffix) => {
  const textarea = textareaRef.value?.$el?.querySelector('textarea')
  if (!textarea) return
  
  const start = textarea.selectionStart
  const end = textarea.selectionEnd
  const selectedText = content.value.substring(start, end)
  
  const newText = content.value.substring(0, start) + 
    prefix + (selectedText || '文本') + suffix + 
    content.value.substring(end)
  
  content.value = newText
  
  // 恢复光标位置
  nextTick(() => {
    const newCursorPos = selectedText 
      ? start + prefix.length + selectedText.length + suffix.length
      : start + prefix.length
    textarea.setSelectionRange(newCursorPos, newCursorPos)
    textarea.focus()
  })
}

// 插入链接
const insertLink = () => {
  const textarea = textareaRef.value?.$el?.querySelector('textarea')
  if (!textarea) return
  
  const start = textarea.selectionStart
  const end = textarea.selectionEnd
  const selectedText = content.value.substring(start, end)
  
  const linkText = selectedText || '链接文本'
  const newText = content.value.substring(0, start) + 
    `[${linkText}](url)` + 
    content.value.substring(end)
  
  content.value = newText
  
  nextTick(() => {
    // 选中 url 部分方便用户替换
    const urlStart = start + linkText.length + 3
    const urlEnd = urlStart + 3
    textarea.setSelectionRange(urlStart, urlEnd)
    textarea.focus()
  })
}

// 在光标位置插入文本
const insertAtCursor = (text) => {
  const textarea = textareaRef.value?.$el?.querySelector('textarea')
  if (!textarea) return
  
  const start = textarea.selectionStart
  const end = textarea.selectionEnd
  
  content.value = content.value.substring(0, start) + text + content.value.substring(end)
  
  nextTick(() => {
    const newPos = start + text.length
    textarea.setSelectionRange(newPos, newPos)
    textarea.focus()
  })
}

// 处理快捷键
const handleKeydown = (event) => {
  if (event.ctrlKey || event.metaKey) {
    switch (event.key.toLowerCase()) {
      case 'b':
        event.preventDefault()
        insertFormat('**', '**')
        break
      case 'i':
        event.preventDefault()
        insertFormat('*', '*')
        break
      case 'enter':
        event.preventDefault()
        if (canSubmit.value) {
          handleSubmit()
        }
        break
    }
  }
}

// 触发图片上传
const triggerImageUpload = () => {
  if (uploadedImages.value.length >= props.maxImages) {
    ElMessage.warning(`最多只能上传 ${props.maxImages} 张图片`)
    return
  }
  fileInputRef.value?.click()
}

// 处理图片选择
const handleImageSelect = async (event) => {
  const files = Array.from(event.target.files || [])
  event.target.value = ''
  if (props.submitting || readingImages.value || !files.length) return
  readingImages.value = true
  try {
    await readImages(files)
  } finally {
    readingImages.value = false
  }
}

const readImages = async files => {
  const remainingSlots = props.maxImages - uploadedImages.value.length
  
  if (files.length > remainingSlots) {
    ElMessage.warning(`最多还能上传 ${remainingSlots} 张图片`)
  }
  
  const filesToUpload = files.slice(0, remainingSlots)
  
  for (const file of filesToUpload) {
    // 验证文件大小 (最大 5MB)
    if (file.size > 5 * 1024 * 1024) {
      ElMessage.error(`图片 ${file.name} 超过 5MB 限制`)
      continue
    }
    
    // 验证文件类型
    if (!file.type.startsWith('image/')) {
      ElMessage.error(`${file.name} 不是有效的图片文件`)
      continue
    }
    
    try {
      const imageData = await uploadImage(file)
      uploadedImages.value.push(imageData)
      emit('images-change', uploadedImages.value)
    } catch (error) {
      ElMessage.error(`上传 ${file.name} 失败`)
    }
  }
}

// 上传图片 - 转换为 Base64
const uploadImage = async (file) => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    
    reader.onload = (e) => {
      resolve({
        id: Date.now() + Math.random(), // 临时 ID
        url: e.target.result, // Base64 数据 URL 用于预览
        data: e.target.result, // Base64 数据用于上传
        name: file.name
      })
    }
    
    reader.onabort = reader.onerror = () => {
      reject(new Error('读取文件失败'))
    }
    
    reader.readAsDataURL(file)
  })
}

// 移除图片
const removeImage = (index) => {
  uploadedImages.value.splice(index, 1)
  emit('images-change', uploadedImages.value)
}

// 提交评论
const handleSubmit = () => {
  if (!canSubmit.value) return
  
  // 提取图片的 Base64 数据
  const imageData = uploadedImages.value.map(img => img.data)
  
  emit('submit', {
    content: content.value,
    images: imageData
  })
}

// 取消
const handleCancel = () => {
  content.value = ''
  uploadedImages.value = []
  showPreview.value = false
  showEmojiPicker.value = false
  emit('cancel')
}

// 清空编辑器
const clear = () => {
  content.value = ''
  uploadedImages.value = []
  showPreview.value = false
  showEmojiPicker.value = false
}

// 暴露方法
defineExpose({
  clear
})
</script>

<style lang="scss" scoped>
.comment-editor {
  background: white;
  border: 1px solid #dcdfe6;
  border-radius: 8px;
  overflow: hidden;
  
  &:focus-within {
    border-color: var(--primary-color, #409eff);
  }
}

.editor-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: #f5f7fa;
  border-bottom: 1px solid #e4e7ed;
  
  .toolbar-right {
    display: flex;
    gap: 4px;
  }
}

.emoji-picker-container {
  position: relative;
  padding: 8px;
  border-bottom: 1px solid #e4e7ed;
}

.editor-content {
  :deep(.el-textarea__inner) {
    border: none;
    border-radius: 0;
    resize: none;
    padding: 12px;
    font-size: 14px;
    line-height: 1.6;
    
    &:focus {
      box-shadow: none;
    }
  }
}

.preview-area {
  border-top: 1px solid #e4e7ed;
  padding: 12px;
  background: #fafafa;
  max-height: 200px;
  overflow-y: auto;
  
  .preview-label {
    font-size: 12px;
    color: #909399;
    margin-bottom: 8px;
  }
}

.image-preview-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 8px 12px;
  border-top: 1px solid #e4e7ed;
}

.image-preview-item {
  position: relative;
  width: 80px;
  height: 80px;
  border-radius: 4px;
  overflow: hidden;
  
  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
  
  .remove-btn {
    position: absolute;
    top: 4px;
    right: 4px;
    width: 20px;
    height: 20px;
    padding: 0;
    font-size: 14px;
    line-height: 1;
  }
}

.editor-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: #f5f7fa;
  border-top: 1px solid #e4e7ed;
  
  .hint-text {
    font-size: 12px;
    color: #909399;
  }
  
  .footer-actions {
    display: flex;
    gap: 8px;
  }
}

@media (max-width: 480px) {
  .editor-toolbar {
    flex-wrap: nowrap;
    gap: 6px;
    padding: 6px 10px;
  }

  .editor-toolbar .el-button-group {
    flex: 1;
    min-width: 0;
  }

  .editor-toolbar .toolbar-right {
    flex-shrink: 0;
  }

  .editor-footer {
    flex-direction: row;
    align-items: center;
    gap: 10px;
    
    .hint-text {
      order: 0;
      flex: 1;
      min-width: 0;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    
    .footer-actions {
      order: 0;
      justify-content: flex-end;
    }
  }
}
</style>
