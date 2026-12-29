<template>
  <div class="event-type-manager">
    <!-- 头部操作栏 -->
    <div class="manager-header">
      <h3>{{ t('calendar.eventTypes.title') }}</h3>
      <el-button type="primary" :icon="Plus" @click="openCreateDialog">
        {{ t('calendar.eventTypes.create') }}
      </el-button>
    </div>

    <!-- 事件类型列表 -->
    <div class="type-list" v-loading="loading">
      <div
        v-for="item in eventTypes"
        :key="item.id"
        class="type-item"
        :class="{ inactive: !item.is_active }"
      >
        <div class="type-color" :style="{ backgroundColor: item.color }"></div>
        <div class="type-info">
          <div class="type-name">{{ item.name }}</div>
          <div class="type-slug">{{ item.slug }}</div>
        </div>
        <div class="type-actions">
          <el-button text :icon="Edit" @click="openEditDialog(item)" />
          <el-button text :icon="Delete" type="danger" @click="handleDelete(item)" />
        </div>
      </div>
      <el-empty v-if="!loading && eventTypes.length === 0" :description="t('calendar.eventTypes.empty')" />
    </div>

    <!-- 创建/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? t('calendar.eventTypes.edit') : t('calendar.eventTypes.create')"
      width="450px"
      :close-on-click-modal="false"
    >
      <el-form ref="formRef" :model="formData" :rules="formRules" label-width="80px">
        <el-form-item :label="t('calendar.eventTypes.form.name')" prop="name">
          <el-input v-model="formData.name" :placeholder="t('calendar.eventTypes.form.namePlaceholder')" />
        </el-form-item>
        <el-form-item :label="t('calendar.eventTypes.form.slug')" prop="slug">
          <el-input v-model="formData.slug" :placeholder="t('calendar.eventTypes.form.slugPlaceholder')" />
        </el-form-item>
        <el-form-item :label="t('calendar.eventTypes.form.color')" prop="color">
          <el-color-picker v-model="formData.color" />
        </el-form-item>
        <el-form-item :label="t('calendar.eventTypes.form.description')" prop="description">
          <el-input v-model="formData.description" type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item :label="t('calendar.eventTypes.form.sortOrder')" prop="sort_order">
          <el-input-number v-model="formData.sort_order" :min="0" />
        </el-form-item>
        <el-form-item :label="t('calendar.eventTypes.form.isActive')" prop="is_active">
          <el-switch v-model="formData.is_active" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">{{ t('common.cancel') }}</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">
          {{ t('common.save') }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import 'element-plus/es/components/message-box/style/css'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Edit, Delete } from '@element-plus/icons-vue'
import { getEventTypes, createEventType, updateEventType, deleteEventType } from '@/services/calendar'

const { t } = useI18n()

const emit = defineEmits(['updated'])

// 状态
const loading = ref(false)
const eventTypes = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const editingId = ref(null)
const submitting = ref(false)
const formRef = ref(null)

// 表单数据
const defaultFormData = {
  name: '',
  slug: '',
  color: '#409eff',
  description: '',
  sort_order: 0,
  is_active: true
}
const formData = ref({ ...defaultFormData })

// 表单验证
const formRules = {
  name: [{ required: true, message: t('calendar.eventTypes.form.nameRequired'), trigger: 'blur' }],
  slug: [
    { required: true, message: t('calendar.eventTypes.form.slugRequired'), trigger: 'blur' },
    { pattern: /^[a-z0-9-]+$/, message: t('calendar.eventTypes.form.slugPattern'), trigger: 'blur' }
  ]
}

// 加载事件类型
async function loadEventTypes() {
  loading.value = true
  try {
    eventTypes.value = await getEventTypes()
  } catch (error) {
    ElMessage.error(t('calendar.eventTypes.loadError'))
  } finally {
    loading.value = false
  }
}

// 打开创建对话框
function openCreateDialog() {
  isEdit.value = false
  editingId.value = null
  formData.value = { ...defaultFormData }
  dialogVisible.value = true
}

// 打开编辑对话框
function openEditDialog(item) {
  isEdit.value = true
  editingId.value = item.id
  formData.value = {
    name: item.name,
    slug: item.slug,
    color: item.color,
    description: item.description || '',
    sort_order: item.sort_order,
    is_active: item.is_active
  }
  dialogVisible.value = true
}

// 提交表单
async function handleSubmit() {
  if (!formRef.value || submitting.value) return
  submitting.value = true
  try {
    if (!await formRef.value.validate().catch(() => false)) return
    if (isEdit.value) {
      await updateEventType(editingId.value, formData.value)
      ElMessage.success(t('calendar.eventTypes.updateSuccess'))
    } else {
      await createEventType(formData.value)
      ElMessage.success(t('calendar.eventTypes.createSuccess'))
    }
    dialogVisible.value = false
    await loadEventTypes()
    emit('updated')
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || t('calendar.eventTypes.submitError'))
    }
  } finally {
    submitting.value = false
  }
}

// 删除事件类型
async function handleDelete(item) {
  try {
    await ElMessageBox.confirm(
      t('calendar.eventTypes.deleteConfirm', { name: item.name }),
      t('calendar.eventTypes.delete'),
      { confirmButtonText: t('common.delete'), cancelButtonText: t('common.cancel'), type: 'warning' }
    )
    await deleteEventType(item.id)
    ElMessage.success(t('calendar.eventTypes.deleteSuccess'))
    await loadEventTypes()
    emit('updated')
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || t('calendar.eventTypes.deleteError'))
    }
  }
}

onMounted(() => {
  loadEventTypes()
})

defineExpose({ loadEventTypes })
</script>

<style lang="scss" scoped>
.event-type-manager {
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.manager-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  h3 { margin: 0; font-size: 16px; color: #303133; }
}

.type-list {
  min-height: 100px;
}

.type-item {
  display: flex;
  align-items: center;
  padding: 12px;
  border-radius: 8px;
  margin-bottom: 8px;
  background: #f5f7fa;
  transition: all 0.2s;
  &:hover { background: #ebeef5; }
  &.inactive { opacity: 0.6; }
}

.type-color {
  width: 16px;
  height: 16px;
  border-radius: 4px;
  margin-right: 12px;
  flex-shrink: 0;
}

.type-info {
  flex: 1;
  .type-name { font-weight: 500; color: #303133; }
  .type-slug { font-size: 12px; color: #909399; margin-top: 2px; }
}

.type-actions {
  display: flex;
  gap: 4px;
}
</style>
