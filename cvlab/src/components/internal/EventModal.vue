<template>
  <el-dialog
    v-model="visible"
    :title="modalTitle"
    width="500px"
    :close-on-click-modal="false"
    @close="handleClose"
  >
    <!-- 查看模式 -->
    <div v-if="mode === 'view'" class="event-detail">
      <div class="detail-header">
        <span 
          v-if="event?.event_type" 
          class="event-type-tag"
          :style="{ backgroundColor: getEventTypeColor(event?.event_type) + '1a', color: getEventTypeColor(event?.event_type) }"
        >
          {{ getEventTypeLabel(event?.event_type) }}
        </span>
        <h3 class="event-title">{{ event?.title }}</h3>
      </div>
      
      <div class="detail-info">
        <div class="info-item">
          <el-icon><Calendar /></el-icon>
          <span>{{ formatDateTime(event?.start_time) }}</span>
          <span v-if="event?.end_time"> - {{ formatDateTime(event?.end_time) }}</span>
        </div>
        
        <div class="info-item" v-if="event?.location">
          <el-icon><Location /></el-icon>
          <span>{{ event.location }}</span>
        </div>
        
        <div class="info-item" v-if="event?.creator">
          <el-icon><User /></el-icon>
          <span>{{ event.creator.username }}</span>
        </div>
      </div>
      
      <div class="detail-description" v-if="event?.description">
        <p>{{ event.description }}</p>
      </div>
    </div>
    
    <!-- 编辑/创建模式 -->
    <el-form
      v-else
      ref="formRef"
      :model="formData"
      :rules="formRules"
      label-width="80px"
      label-position="top"
    >
      <el-form-item :label="t('community.sections.calendar.form.title')" prop="title">
        <el-input
          v-model="formData.title"
          :placeholder="t('community.sections.calendar.form.titlePlaceholder')"
        />
      </el-form-item>
      
      <el-form-item :label="t('community.sections.calendar.form.eventType')" prop="event_type_id">
        <el-select v-model="formData.event_type_id" style="width: 100%" clearable>
          <el-option
            v-for="type in eventTypes"
            :key="type.value"
            :label="type.label"
            :value="type.value"
          >
            <span class="type-option">
              <span class="type-dot" :style="{ backgroundColor: type.color || '#909399' }"></span>
              {{ type.label }}
            </span>
          </el-option>
        </el-select>
      </el-form-item>
      
      <el-row :gutter="16">
        <el-col :span="12" :xs="24">
          <el-form-item :label="t('community.sections.calendar.form.startTime')" prop="start_time">
            <el-date-picker
              v-model="formData.start_time"
              type="datetime"
              style="width: 100%"
              format="YYYY-MM-DD HH:mm"
              value-format="YYYY-MM-DDTHH:mm:ss"
            />
          </el-form-item>
        </el-col>
        <el-col :span="12" :xs="24">
          <el-form-item :label="t('community.sections.calendar.form.endTime')" prop="end_time">
            <el-date-picker
              v-model="formData.end_time"
              type="datetime"
              style="width: 100%"
              format="YYYY-MM-DD HH:mm"
              value-format="YYYY-MM-DDTHH:mm:ss"
            />
          </el-form-item>
        </el-col>
      </el-row>
      
      <el-form-item :label="t('community.sections.calendar.form.location')" prop="location">
        <el-input
          v-model="formData.location"
          :placeholder="t('community.sections.calendar.form.locationPlaceholder')"
        />
      </el-form-item>
      
      <el-form-item :label="t('community.sections.calendar.form.description')" prop="description">
        <el-input
          v-model="formData.description"
          type="textarea"
          :rows="3"
          :placeholder="t('community.sections.calendar.form.descriptionPlaceholder')"
        />
      </el-form-item>
    </el-form>
    
    <template #footer>
      <div class="dialog-footer">
        <!-- 查看模式 -->
        <template v-if="mode === 'view'">
          <el-button @click="handleClose">{{ t('common.cancel') }}</el-button>
          <template v-if="isAdmin">
            <el-button type="primary" @click="switchToEdit">
              {{ t('community.sections.calendar.editEvent') }}
            </el-button>
            <el-button type="danger" @click="handleDelete">
              {{ t('community.sections.calendar.deleteEvent') }}
            </el-button>
          </template>
        </template>
        
        <!-- 编辑/创建模式 -->
        <template v-else>
          <el-button @click="handleClose">{{ t('common.cancel') }}</el-button>
          <el-button type="primary" :loading="submitting" @click="handleSubmit">
            {{ t('common.save') }}
          </el-button>
        </template>
      </div>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import 'element-plus/es/components/message-box/style/css'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Calendar, Location, User } from '@element-plus/icons-vue'
import { createEvent, updateEvent, deleteEvent } from '@/services/calendar'

const { t } = useI18n()

const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false
  },
  event: {
    type: Object,
    default: null
  },
  initialMode: {
    type: String,
    default: 'view', // 'view', 'edit', 'create'
    validator: (value) => ['view', 'edit', 'create'].includes(value)
  },
  initialDate: {
    type: Date,
    default: null
  },
  isAdmin: {
    type: Boolean,
    default: false
  },
  eventTypeList: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['update:modelValue', 'created', 'updated', 'deleted'])

const visible = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val)
})

const mode = ref(props.initialMode)
const formRef = ref(null)
const submitting = ref(false)

// 表单数据
const formData = ref({
  title: '',
  description: '',
  event_type_id: null,
  start_time: '',
  end_time: '',
  location: ''
})

// 不向关联字段提交静态字符串，未配置事件类型时可以留空。
const eventTypes = computed(() => props.eventTypeList
  .filter(type => type.is_active || type.id === props.event?.event_type?.id)
  .map(type => ({ value: type.id, label: type.name, color: type.color })))

// 表单验证规则
const formRules = {
  title: [
    { required: true, message: t('community.sections.calendar.form.titlePlaceholder'), trigger: 'blur' }
  ],
  start_time: [
    { required: true, message: '请选择开始时间', trigger: 'change' }
  ]
}

// 弹窗标题
const modalTitle = computed(() => {
  if (mode.value === 'create') {
    return t('community.sections.calendar.createEvent')
  } else if (mode.value === 'edit') {
    return t('community.sections.calendar.editEvent')
  }
  return t('community.sections.calendar.eventDetail')
})

// 监听 props 变化
watch(() => props.modelValue, (val) => {
  if (val) {
    mode.value = props.initialMode
    if (props.event && (props.initialMode === 'view' || props.initialMode === 'edit')) {
      // 编辑或查看现有事件
      formData.value = {
        title: props.event.title || '',
        description: props.event.description || '',
        event_type_id: props.event.event_type?.id || null,
        start_time: formatDateTimeForPicker(props.event.start_time),
        end_time: props.event.end_time ? formatDateTimeForPicker(props.event.end_time) : '',
        location: props.event.location || ''
      }
    } else if (props.initialMode === 'create') {
      // 创建新事件
      const startTime = props.initialDate || new Date()
      const defaultTypeId = eventTypes.value[0]?.value ?? null
      formData.value = {
        title: '',
        description: '',
        event_type_id: defaultTypeId,
        start_time: formatDateTimeForPicker(startTime),
        end_time: '',
        location: ''
      }
    }
  }
})

// 格式化日期时间用于选择器
function formatDateTimeForPicker(date) {
  const d = new Date(date)
  const year = d.getFullYear()
  const month = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  const hours = String(d.getHours()).padStart(2, '0')
  const minutes = String(d.getMinutes()).padStart(2, '0')
  return `${year}-${month}-${day}T${hours}:${minutes}:00`
}

// 格式化日期时间显示
function formatDateTime(dateStr) {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 获取事件类型标签
function getEventTypeLabel(eventType) {
  if (eventType && typeof eventType === 'object') {
    return eventType.name
  }
  // 兼容旧数据
  const typeMap = {
    meeting: t('community.sections.calendar.eventTypes.meeting'),
    seminar: t('community.sections.calendar.eventTypes.seminar'),
    deadline: t('community.sections.calendar.eventTypes.deadline'),
    other: t('community.sections.calendar.eventTypes.other')
  }
  return typeMap[eventType] || eventType || ''
}

// 获取事件类型颜色
function getEventTypeColor(eventType) {
  if (eventType && typeof eventType === 'object') {
    return eventType.color || '#909399'
  }
  const colorMap = {
    meeting: '#409eff',
    seminar: '#67c23a',
    deadline: '#f56c6c',
    other: '#909399'
  }
  return colorMap[eventType] || '#909399'
}

// 切换到编辑模式
function switchToEdit() {
  mode.value = 'edit'
}

// 关闭弹窗
function handleClose() {
  visible.value = false
  mode.value = 'view'
}

// 提交表单
async function handleSubmit() {
  if (!formRef.value || submitting.value) return
  submitting.value = true
  try {
    if (!await formRef.value.validate().catch(() => false)) return
    const form = formData.value
    const data = {
      ...form,
      event_type_id: form.event_type_id || null,
      start_time: new Date(form.start_time).toISOString(),
      end_time: form.end_time ? new Date(form.end_time).toISOString() : null
    }

    if (mode.value === 'create') {
      const newEvent = await createEvent(data)
      ElMessage.success(t('community.sections.calendar.messages.createSuccess'))
      emit('created', newEvent)
    } else {
      const updatedEvent = await updateEvent(props.event.id, data)
      ElMessage.success(t('community.sections.calendar.messages.updateSuccess'))
      emit('updated', updatedEvent)
    }
    
    handleClose()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.message || '操作失败')
    }
  } finally {
    submitting.value = false
  }
}

// 删除事件
async function handleDelete() {
  try {
    await ElMessageBox.confirm(
      t('community.sections.calendar.messages.deleteConfirm'),
      t('community.sections.calendar.deleteEvent'),
      {
        confirmButtonText: t('common.confirm'),
        cancelButtonText: t('common.cancel'),
        type: 'warning'
      }
    )
    
    await deleteEvent(props.event.id)
    ElMessage.success(t('community.sections.calendar.messages.deleteSuccess'))
    emit('deleted', props.event.id)
    handleClose()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.message || '删除失败')
    }
  }
}
</script>

<style lang="scss" scoped>
.event-detail {
  .detail-header {
    margin-bottom: 20px;
    
    .event-type-tag {
      display: inline-block;
      padding: 4px 12px;
      border-radius: 4px;
      font-size: 12px;
      margin-bottom: 8px;
    }
    
    .event-title {
      font-size: 20px;
      font-weight: 600;
      color: #303133;
      margin: 0;
    }
  }
  
  .detail-info {
    margin-bottom: 20px;
    
    .info-item {
      display: flex;
      align-items: center;
      gap: 8px;
      color: #606266;
      margin-bottom: 12px;
      
      .el-icon {
        color: #909399;
      }
    }
  }
  
  .detail-description {
    padding: 16px;
    background-color: #f5f7fa;
    border-radius: 8px;
    
    p {
      margin: 0;
      color: #606266;
      line-height: 1.6;
      white-space: pre-wrap;
    }
  }
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}

.type-option {
  display: flex;
  align-items: center;
  gap: 8px;
  
  .type-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    flex-shrink: 0;
  }
}
</style>
