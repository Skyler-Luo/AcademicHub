<template>
  <div class="resource-uploader">
    <el-form ref="formRef" :model="form" :rules="rules" label-position="top">
      <!-- 文件上传区域 -->
      <el-form-item :label="t('resources.selectFile')" prop="file">
        <el-upload ref="uploadRef" :show-file-list="false" :disabled="uploading" class="upload-area" drag :auto-upload="false" :limit="1"
          :on-change="handleFileChange" :on-exceed="handleExceed" :before-upload="beforeUpload" :file-list="fileList">
          <template v-if="!selectedFile">
            <el-icon class="upload-icon">
              <UploadFilled />
            </el-icon>
            <div class="upload-text">
              {{ t('resources.dragOrClick') }}
            </div>
            <div class="upload-hint">
              {{ t('resources.allowedTypes') }}
            </div>
          </template>
          <template v-else>
            <div class="selected-file">
              <el-icon :style="{ color: fileTypeInfo.color }">
                <component :is="fileTypeInfo.icon === 'Picture' ? Picture : Document" />
              </el-icon>
              <div class="file-info">
                <span class="file-name">{{ selectedFile.name }}</span>
                <span class="file-size">{{ formatFileSize(selectedFile.size) }}</span>
              </div>
              <el-button type="danger" size="small" circle @click.stop="removeFile">
                <el-icon>
                  <Close />
                </el-icon>
              </el-button>
            </div>
          </template>
        </el-upload>
      </el-form-item>

      <!-- 文件描述 -->
      <el-form-item :label="t('resources.description')" prop="description" required>
        <el-input v-model="form.description" type="textarea" :rows="3"
          :placeholder="t('resources.descriptionPlaceholder')" maxlength="500" show-word-limit />
      </el-form-item>

      <!-- 上传进度 -->
      <div v-if="uploading" class="upload-progress">
        <el-progress :percentage="uploadProgress" :status="uploadProgress === 100 ? 'success' : undefined" />
        <span class="progress-text">
          {{ uploadProgress === 100 ? t('resources.processing') : t('resources.uploading') }}
        </span>
      </div>
    </el-form>

    <!-- 操作按钮 -->
    <div class="dialog-footer">
      <el-button @click="handleCancel" :disabled="uploading">
        {{ t('common.cancel') }}
      </el-button>
      <el-button type="primary" @click="handleSubmit" :loading="uploading" :disabled="!selectedFile">
        {{ uploading ? t('resources.uploading') : t('resources.upload') }}
      </el-button>
    </div>
  </div>
</template>


<script setup>
import { ref, computed } from 'vue'
import { useI18n } from 'vue-i18n'
// ElUpload 已按顺序引入上传和进度条样式，避免重复自动导入打乱顺序。
import { ElMessage, ElProgress } from 'element-plus'
import { UploadFilled, Close, Document, Picture } from '@element-plus/icons-vue'
import {
  uploadDocument,
  validateFileType,
  validateFileSize,
  formatFileSize,
  getFileTypeInfo,
  ALLOWED_MIME_TYPES,
  MAX_FILE_SIZE
} from '@/services/documents'

const { t } = useI18n()

const emit = defineEmits(['success', 'cancel'])

// 表单引用
const formRef = ref(null)
const uploadRef = ref(null)

// 状态
const selectedFile = ref(null)
const fileList = ref([])
const uploading = ref(false)
const uploadProgress = ref(0)

// 表单数据
const form = ref({
  description: ''
})

const validateDescription = (rule, value, callback) => {
  if (!value || !value.trim()) {
    callback(new Error(t('resources.descriptionRequired')))
    return
  }
  callback()
}

const rules = {
  file: [
    {
      required: true,
      message: t('resources.pleaseSelectFile'),
      trigger: 'change'
    }
  ],
  description: [
    {
      required: true,
      message: t('resources.descriptionRequired'),
      trigger: 'blur'
    },
    {
      validator: validateDescription,
      trigger: 'blur'
    }
  ]
}

// 文件类型信息
const fileTypeInfo = computed(() => {
  if (!selectedFile.value) {
    return { icon: 'Document', color: '#909399' }
  }
  return getFileTypeInfo(selectedFile.value.type)
})

/**
 * 文件选择变更处理
 */
function handleFileChange(file) {
  // 验证文件类型
  if (!validateFileType(file.raw)) {
    ElMessage.error(t('resources.invalidFileType'))
    fileList.value = []
    selectedFile.value = null
    return
  }

  // 验证文件大小
  if (!validateFileSize(file.raw)) {
    ElMessage.error(t('resources.fileTooLarge'))
    fileList.value = []
    selectedFile.value = null
    return
  }

  selectedFile.value = file.raw
  fileList.value = [file]
}

/**
 * 文件数量超限处理
 */
function handleExceed() {
  ElMessage.warning(t('resources.onlyOneFile'))
}

/**
 * 上传前验证
 */
function beforeUpload(file) {
  if (!validateFileType(file)) {
    ElMessage.error(t('resources.invalidFileType'))
    return false
  }
  if (!validateFileSize(file)) {
    ElMessage.error(t('resources.fileTooLarge'))
    return false
  }
  return true
}

/**
 * 移除已选文件
 */
function removeFile() {
  selectedFile.value = null
  fileList.value = []
  if (uploadRef.value) {
    uploadRef.value.clearFiles()
  }
}

/**
 * 提交上传
 */
async function handleSubmit() {
  if (uploading.value) return
  if (!selectedFile.value) {
    ElMessage.warning(t('resources.pleaseSelectFile'))
    return
  }
  if (formRef.value) {
    try {
      await formRef.value.validateField('description')
      if (uploading.value || !selectedFile.value) return
    } catch (error) {
      return
    }
  }

  uploading.value = true
  uploadProgress.value = 0

  try {
    await uploadDocument(
      selectedFile.value,
      form.value.description,
      (progress) => {
        uploadProgress.value = progress
      }
    )
    emit('success')
    reset()
  } catch (error) {
    ElMessage.error(t('resources.uploadFailed'))
  } finally {
    uploading.value = false
  }
}

/**
 * 取消上传
 */
function handleCancel() {
  emit('cancel')
  reset()
}

/**
 * 重置表单
 */
function reset() {
  selectedFile.value = null
  fileList.value = []
  form.value.description = ''
  uploadProgress.value = 0
  if (uploadRef.value) {
    uploadRef.value.clearFiles()
  }
  if (formRef.value) {
    formRef.value.resetFields()
  }
}

// 暴露方法给父组件
defineExpose({
  reset
})
</script>


<style lang="scss" scoped>
.resource-uploader {
  .upload-area {
    width: 100%;

    :deep(.el-upload) {
      width: 100%;
    }

    :deep(.el-upload-dragger) {
      width: 100%;
      height: auto;
      padding: 40px 20px;
    }
  }

  .upload-icon {
    font-size: 48px;
    color: #c0c4cc;
    margin-bottom: 16px;
  }

  .upload-text {
    font-size: 16px;
    color: #606266;
    margin-bottom: 8px;
  }

  .upload-hint {
    font-size: 12px;
    color: #909399;
  }

  .selected-file {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 16px;
    background: #f5f7fa;
    border-radius: 8px;
    width: 100%;

    .el-icon {
      font-size: 32px;
    }

    .file-info {
      flex: 1;
      display: flex;
      flex-direction: column;
      gap: 4px;
      overflow: hidden;

      .file-name {
        font-size: 14px;
        color: #303133;
        font-weight: 500;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }

      .file-size {
        font-size: 12px;
        color: #909399;
      }
    }
  }

  .upload-progress {
    margin-top: 16px;
    display: flex;
    flex-direction: column;
    gap: 8px;

    .progress-text {
      font-size: 12px;
      color: #909399;
      text-align: center;
    }
  }

  .dialog-footer {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    margin-top: 24px;
    padding-top: 16px;
    border-top: 1px solid #ebeef5;
  }
}
</style>
