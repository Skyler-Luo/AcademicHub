<template>
  <div class="calendar-view">
    <header class="section-header">
      <div class="container">
        <h1>{{ t('community.sections.calendar.title') }}</h1>
        <p>{{ t('community.sections.calendar.description') }}</p>
      </div>
    </header>

    <section class="content-section">
      <div class="container">
        <!-- 日历控制栏 -->
        <div class="calendar-controls">
          <div class="month-navigation">
            <el-button :icon="ArrowLeft" circle @click="prevMonth"
              :title="t('community.sections.calendar.prevMonth')" />
            <h2 class="current-month">{{ currentMonthLabel }}</h2>
            <el-button :icon="ArrowRight" circle @click="nextMonth"
              :title="t('community.sections.calendar.nextMonth')" />
          </div>

          <div class="calendar-actions">
            <el-button @click="goToToday">
              {{ t('community.sections.calendar.today') }}
            </el-button>
            <el-button v-if="isAdmin" :icon="Setting" @click="showTypeManager = true">
              {{ t('calendar.eventTypes.title') }}
            </el-button>
            <el-button v-if="isAdmin" type="primary" :icon="Plus" @click="openCreateModal">
              {{ t('community.sections.calendar.createEvent') }}
            </el-button>
          </div>
        </div>

        <!-- 事件类型图例 -->
        <div class="event-legend" v-if="eventTypeList.length > 0">
          <div v-for="type in eventTypeList" :key="type.id" class="legend-item">
            <span class="legend-dot" :style="{ backgroundColor: type.color }"></span>
            <span>{{ type.name }}</span>
          </div>
        </div>

        <!-- 加载状态 - 骨架屏 -->
        <div v-if="loading" class="loading-container">
          <div class="skeleton-calendar">
            <div class="skeleton-weekdays">
              <div class="skeleton-weekday shimmer" v-for="i in 7" :key="i"></div>
            </div>
            <div class="skeleton-days">
              <div class="skeleton-day shimmer" v-for="i in 35" :key="i"></div>
            </div>
          </div>
        </div>

        <!-- 日历网格 -->
        <CalendarGrid v-else :year="currentYear" :month="currentMonth" :events="events" :selected-date="selectedDate"
          @day-click="handleDayClick" />

        <!-- 选中日期的事件列表 -->
        <div v-if="selectedDate && selectedEvents.length > 0" class="selected-day-events">
          <h3>{{ formatSelectedDate }} 的事件</h3>
          <div class="event-list">
            <div v-for="event in selectedEvents" :key="event.id" class="event-item"
              :style="{ borderLeftColor: getEventTypeColor(event.event_type) }" @click="openViewModal(event)">
              <div class="event-time">
                {{ formatTime(event.start_time) }}
              </div>
              <div class="event-content">
                <div class="event-title">{{ event.title }}</div>
                <div class="event-location" v-if="event.location">
                  <el-icon>
                    <Location />
                  </el-icon>
                  {{ event.location }}
                </div>
              </div>
              <el-tag v-if="event.event_type" size="small"
                :style="{ backgroundColor: getEventTypeColor(event.event_type) + '1a', color: getEventTypeColor(event.event_type), borderColor: getEventTypeColor(event.event_type) }">
                {{ getEventTypeLabel(event.event_type) }}
              </el-tag>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 事件弹窗 -->
    <EventModal v-model="showEventModal" :event="currentEvent" :initial-mode="modalMode" :initial-date="selectedDate"
      :is-admin="isAdmin" :event-type-list="eventTypeList" @created="handleEventCreated" @updated="handleEventUpdated"
      @deleted="handleEventDeleted" />

    <!-- 事件类型管理抽屉 -->
    <el-drawer v-model="showTypeManager" :title="t('calendar.eventTypes.title')" direction="rtl" size="400px">
      <EventTypeManager @updated="handleEventTypesUpdated" />
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { ArrowLeft, ArrowRight, Plus, Location, Setting } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import CalendarGrid from '@/components/internal/CalendarGrid.vue'
import EventModal from '@/components/internal/EventModal.vue'
import EventTypeManager from '@/components/internal/EventTypeManager.vue'
import { getMonthEvents, getEventTypes } from '@/services/calendar'
import { useAuthStore } from '@/store/auth'

const { t } = useI18n()
const authStore = useAuthStore()

// 当前日期
const today = new Date()
const currentYear = ref(today.getFullYear())
const currentMonth = ref(today.getMonth() + 1)

// 状态
const loading = ref(false)
const events = ref([])
const selectedDate = ref(null)
const selectedEvents = ref([])
const eventTypeList = ref([])
const showTypeManager = ref(false)

// 弹窗状态
const showEventModal = ref(false)
const currentEvent = ref(null)
const modalMode = ref('view')

// 管理员权限判断
const isAdmin = computed(() => {
  const user = authStore.user
  return user && (user.is_staff || user.is_superuser || user.role === 'admin')
})

// 当前月份标签
const currentMonthLabel = computed(() => {
  const date = new Date(currentYear.value, currentMonth.value - 1)
  return date.toLocaleDateString('zh-CN', { year: 'numeric', month: 'long' })
})

// 格式化选中日期
const formatSelectedDate = computed(() => {
  if (!selectedDate.value) return ''
  return selectedDate.value.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
})

// 加载事件类型
async function loadEventTypes() {
  try {
    eventTypeList.value = await getEventTypes()
  } catch (error) {
    eventTypeList.value = []
  }
}

// 加载事件数据
async function loadEvents() {
  loading.value = true
  try {
    const response = await getMonthEvents(currentYear.value, currentMonth.value)
    events.value = response.results || []
  } catch (error) {
    ElMessage.error('加载事件失败')
    events.value = []
  } finally {
    loading.value = false
  }
}

// 上个月
function prevMonth() {
  if (currentMonth.value === 1) {
    currentMonth.value = 12
    currentYear.value--
  } else {
    currentMonth.value--
  }
}

// 下个月
function nextMonth() {
  if (currentMonth.value === 12) {
    currentMonth.value = 1
    currentYear.value++
  } else {
    currentMonth.value++
  }
}

// 回到今天
function goToToday() {
  const today = new Date()
  currentYear.value = today.getFullYear()
  currentMonth.value = today.getMonth() + 1
  selectedDate.value = today
  updateSelectedEvents()
}

// 处理日期点击
function handleDayClick({ date, events: dayEvents }) {
  selectedDate.value = date
  selectedEvents.value = dayEvents
}

// 更新选中日期的事件
function updateSelectedEvents() {
  if (!selectedDate.value) {
    selectedEvents.value = []
    return
  }

  const dateStr = formatDateStr(selectedDate.value)
  selectedEvents.value = events.value.filter(event => {
    const eventDate = new Date(event.start_time)
    return formatDateStr(eventDate) === dateStr
  })
}

// 格式化日期为 YYYY-MM-DD
function formatDateStr(date) {
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

// 格式化时间
function formatTime(dateStr) {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

// 获取事件类型标签
function getEventTypeLabel(eventType) {
  if (eventType && typeof eventType === 'object') {
    return eventType.name
  }
  return ''
}

// 获取事件类型颜色
function getEventTypeColor(eventType) {
  if (eventType && typeof eventType === 'object') {
    return eventType.color || '#909399'
  }
  return '#909399'
}

// 打开创建弹窗
function openCreateModal() {
  currentEvent.value = null
  modalMode.value = 'create'
  showEventModal.value = true
}

// 打开查看弹窗
function openViewModal(event) {
  currentEvent.value = event
  modalMode.value = 'view'
  showEventModal.value = true
}

// 事件创建成功
function handleEventCreated(newEvent) {
  events.value.push(newEvent)
  updateSelectedEvents()
}

// 事件更新成功
function handleEventUpdated(updatedEvent) {
  const index = events.value.findIndex(e => e.id === updatedEvent.id)
  if (index !== -1) {
    events.value[index] = updatedEvent
  }
  updateSelectedEvents()
}

// 事件删除成功
function handleEventDeleted(eventId) {
  events.value = events.value.filter(e => e.id !== eventId)
  updateSelectedEvents()
}

// 监听月份变化
watch([currentYear, currentMonth], () => {
  loadEvents()
})

// 事件类型更新后刷新
function handleEventTypesUpdated() {
  loadEventTypes()
}

// 初始化
onMounted(() => {
  loadEventTypes()
  loadEvents()
})
</script>


<style lang="scss" scoped>
.calendar-view {
  width: 100%;
}

.section-header {
  background: linear-gradient(120deg, var(--primary-color), var(--secondary-color));
  padding: 50px 0 40px;
  color: white;

  .container {
    text-align: center;
  }

  h1 {
    font-size: 2.2rem;
    margin-bottom: 1rem;
    font-weight: 700;
    text-align: center;
  }

  p {
    font-size: 1.1rem;
    max-width: 800px;
    margin: 0 auto;
    opacity: 0.9;
    text-align: center;
  }
}

.content-section {
  padding: 40px 0;
  background-color: #f5f7fa;
  min-height: calc(100vh - 200px);
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.calendar-controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  background: white;
  padding: 16px 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);

  .month-navigation {
    display: flex;
    align-items: center;
    gap: 16px;

    .current-month {
      font-size: 1.4rem;
      font-weight: 600;
      color: #303133;
      margin: 0;
      min-width: 160px;
      text-align: center;
    }
  }

  .calendar-actions {
    display: flex;
    gap: 12px;
  }
}

.event-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  margin-bottom: 20px;
  padding: 12px 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);

  .legend-item {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 14px;
    color: #606266;

    .legend-dot {
      width: 10px;
      height: 10px;
      border-radius: 50%;
      flex-shrink: 0;
    }
  }
}

.loading-container {
  background: white;
  padding: 24px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

// 骨架屏动画
@keyframes shimmer {
  0% {
    background-position: -200% 0;
  }

  100% {
    background-position: 200% 0;
  }
}

.shimmer {
  background: linear-gradient(90deg, #f0f0f0 25%, #e8e8e8 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: 4px;
}

.skeleton-calendar {
  .skeleton-weekdays {
    display: grid;
    grid-template-columns: repeat(7, 1fr);
    gap: 8px;
    margin-bottom: 16px;
  }

  .skeleton-weekday {
    height: 32px;
    border-radius: 6px;
  }

  .skeleton-days {
    display: grid;
    grid-template-columns: repeat(7, 1fr);
    gap: 8px;
  }

  .skeleton-day {
    aspect-ratio: 1;
    border-radius: 8px;
    min-height: 80px;
  }
}

.selected-day-events {
  margin-top: 24px;
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);

  h3 {
    font-size: 1.1rem;
    font-weight: 600;
    color: #303133;
    margin: 0 0 16px 0;
  }

  .event-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .event-item {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 16px;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.2s;
    border-left: 4px solid #909399;
    background-color: #fafafa;

    &:hover {
      transform: translateX(4px);
      background-color: #f5f5f5;
    }

    .event-time {
      font-size: 14px;
      font-weight: 600;
      color: #303133;
      min-width: 60px;
    }

    .event-content {
      flex: 1;

      .event-title {
        font-size: 15px;
        font-weight: 500;
        color: #303133;
        margin-bottom: 4px;
      }

      .event-location {
        display: flex;
        align-items: center;
        gap: 4px;
        font-size: 13px;
        color: #909399;
      }
    }
  }
}

@media (max-width: 768px) {
  .section-header {
    padding: 40px 0 30px;
    text-align: center;

    h1 {
      font-size: 1.8rem;
    }

    p {
      font-size: 1rem;
    }
  }

  .calendar-controls {
    flex-direction: column;
    gap: 12px;
    padding: 12px 14px;
    align-items: stretch;

    .month-navigation {
      width: 100%;
      justify-content: space-between;
      gap: 8px;

      .current-month {
        font-size: 1.1rem;
        min-width: 0;
        flex: 1;
      }
    }

    .calendar-actions {
      width: 100%;
      justify-content: flex-start;
      display: flex;
      flex-wrap: wrap;
      gap: 8px;

      :deep(.el-button) {
        width: auto;
        flex: 0 0 auto;
      }

      :deep(.el-button:first-child) {
        flex: 1 0 100%;
      }

      :deep(.el-button:not(:first-child)) {
        min-width: 120px;
      }
    }
  }

  .event-legend {
    flex-wrap: wrap;
    gap: 12px;
  }

  .selected-day-events {
    .event-item {
      flex-wrap: wrap;

      .event-time {
        width: 100%;
        margin-bottom: 8px;
      }
    }
  }
}

@media (max-width: 480px) {
  .calendar-controls {
    .month-navigation {
      gap: 6px;

      .current-month {
        font-size: 1rem;
      }
    }
  }
}
</style>
