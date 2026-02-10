<template>
  <div class="calendar-grid">
    <!-- 星期标题行 -->
    <div class="weekday-header">
      <div 
        v-for="day in weekdays" 
        :key="day" 
        class="weekday-cell"
      >
        {{ day }}
      </div>
    </div>
    
    <!-- 日期网格 -->
    <div class="date-grid">
      <div
        v-for="(day, index) in calendarDays"
        :key="index"
        class="date-cell"
        :class="{
          'other-month': !day.isCurrentMonth,
          'today': day.isToday,
          'has-events': day.events.length > 0,
          'selected': isSelected(day)
        }"
        @click="handleDayClick(day)"
      >
        <div class="date-number">{{ day.date }}</div>
        
        <!-- 事件标记 -->
        <div class="event-markers" v-if="day.events.length > 0">
          <div
            v-for="event in day.events.slice(0, 3)"
            :key="event.id"
            class="event-marker"
            :class="[`event-${event.event_type}`, { 'upcoming': isUpcoming(event) }]"
            :title="event.title"
          >
            <span class="event-dot"></span>
            <span class="event-title">{{ event.title }}</span>
          </div>
          <div v-if="day.events.length > 3" class="more-events">
            +{{ day.events.length - 3 }} {{ t('community.sections.calendar.noEvents') }}
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

const { t } = useI18n()

const props = defineProps({
  year: {
    type: Number,
    required: true
  },
  month: {
    type: Number,
    required: true
  },
  events: {
    type: Array,
    default: () => []
  },
  selectedDate: {
    type: Date,
    default: null
  }
})

const emit = defineEmits(['day-click', 'event-click'])

// 星期标题
const weekdays = computed(() => [
  t('community.sections.calendar.weekdays.sun'),
  t('community.sections.calendar.weekdays.mon'),
  t('community.sections.calendar.weekdays.tue'),
  t('community.sections.calendar.weekdays.wed'),
  t('community.sections.calendar.weekdays.thu'),
  t('community.sections.calendar.weekdays.fri'),
  t('community.sections.calendar.weekdays.sat')
])

// 生成日历天数数组
const calendarDays = computed(() => {
  const days = []
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  
  // 当月第一天
  const firstDay = new Date(props.year, props.month - 1, 1)
  // 当月最后一天
  const lastDay = new Date(props.year, props.month, 0)
  
  // 上个月需要显示的天数
  const startDayOfWeek = firstDay.getDay()
  const prevMonthLastDay = new Date(props.year, props.month - 1, 0).getDate()
  
  // 添加上个月的日期
  for (let i = startDayOfWeek - 1; i >= 0; i--) {
    const date = prevMonthLastDay - i
    const fullDate = new Date(props.year, props.month - 2, date)
    days.push({
      date,
      fullDate,
      isCurrentMonth: false,
      isToday: false,
      events: getEventsForDate(fullDate)
    })
  }
  
  // 添加当月的日期
  for (let date = 1; date <= lastDay.getDate(); date++) {
    const fullDate = new Date(props.year, props.month - 1, date)
    const isToday = fullDate.getTime() === today.getTime()
    days.push({
      date,
      fullDate,
      isCurrentMonth: true,
      isToday,
      events: getEventsForDate(fullDate)
    })
  }
  
  // 添加下个月的日期，补齐到 42 天（6 行）
  const remainingDays = 42 - days.length
  for (let date = 1; date <= remainingDays; date++) {
    const fullDate = new Date(props.year, props.month, date)
    days.push({
      date,
      fullDate,
      isCurrentMonth: false,
      isToday: false,
      events: getEventsForDate(fullDate)
    })
  }
  
  return days
})

// 获取指定日期的事件
function getEventsForDate(date) {
  const dateStr = formatDateStr(date)
  return props.events.filter(event => {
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

// 判断事件是否即将到来（3天内）
function isUpcoming(event) {
  const now = new Date()
  const eventDate = new Date(event.start_time)
  const diffDays = (eventDate - now) / (1000 * 60 * 60 * 24)
  return diffDays >= 0 && diffDays <= 3
}

// 判断日期是否被选中
function isSelected(day) {
  if (!props.selectedDate) return false
  return formatDateStr(day.fullDate) === formatDateStr(props.selectedDate)
}

// 处理日期点击
function handleDayClick(day) {
  emit('day-click', {
    date: day.fullDate,
    events: day.events
  })
}
</script>

<style lang="scss" scoped>
.calendar-grid {
  background: white;
  border-radius: 8px;
  overflow: hidden;
}

.weekday-header {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  background: #f5f7fa;
  border-bottom: 1px solid #ebeef5;
  
  .weekday-cell {
    padding: 12px 8px;
    text-align: center;
    font-weight: 600;
    color: #606266;
    font-size: 14px;
  }
}

.date-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
}

.date-cell {
  min-height: 100px;
  padding: 8px;
  border-right: 1px solid #ebeef5;
  border-bottom: 1px solid #ebeef5;
  cursor: pointer;
  transition: background-color 0.2s;
  
  &:nth-child(7n) {
    border-right: none;
  }
  
  &:hover {
    background-color: #f5f7fa;
  }
  
  &.other-month {
    background-color: #fafafa;
    
    .date-number {
      color: #c0c4cc;
    }
  }
  
  &.today {
    .date-number {
      background: var(--primary-color, #409eff);
      color: white;
      border-radius: 50%;
      width: 28px;
      height: 28px;
      display: flex;
      align-items: center;
      justify-content: center;
    }
  }
  
  &.selected {
    background-color: #ecf5ff;
  }
  
  &.has-events {
    .date-number {
      font-weight: 600;
    }
  }
}

.date-number {
  font-size: 14px;
  color: #303133;
  margin-bottom: 4px;
}

.event-markers {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.event-marker {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 2px 4px;
  border-radius: 3px;
  font-size: 11px;
  overflow: hidden;
  
  .event-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    flex-shrink: 0;
  }
  
  .event-title {
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    color: #606266;
  }
  
  &.event-meeting {
    background-color: rgba(64, 158, 255, 0.1);
    .event-dot { background-color: #409eff; }
  }
  
  &.event-seminar {
    background-color: rgba(103, 194, 58, 0.1);
    .event-dot { background-color: #67c23a; }
  }
  
  &.event-deadline {
    background-color: rgba(245, 108, 108, 0.1);
    .event-dot { background-color: #f56c6c; }
  }
  
  &.event-other {
    background-color: rgba(144, 147, 153, 0.1);
    .event-dot { background-color: #909399; }
  }
  
  &.upcoming {
    animation: pulse 2s infinite;
  }
}

.more-events {
  font-size: 11px;
  color: #909399;
  padding: 2px 4px;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.6;
  }
}

@media (max-width: 768px) {
  .date-cell {
    min-height: 60px;
    padding: 4px;
  }
  
  .date-number {
    font-size: 12px;
  }
  
  .event-marker {
    .event-title {
      display: none;
    }
  }
  
  .weekday-cell {
    padding: 8px 4px;
    font-size: 12px;
  }
}
</style>
