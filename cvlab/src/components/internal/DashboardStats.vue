<template>
  <div class="dashboard-stats">
    <div class="stats-grid">
      <!-- 文章总数 -->
      <div class="stat-card articles">
        <div class="stat-icon">
          <el-icon :size="28"><Document /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-value">
            <el-skeleton v-if="loading" :rows="0" animated style="width: 60px; height: 32px;" />
            <span v-else>{{ animatedStats.articles }}</span>
          </div>
          <div class="stat-label">{{ t('dashboard.stats.articles') }}</div>
        </div>
      </div>

      <!-- 评论总数 -->
      <div class="stat-card comments">
        <div class="stat-icon">
          <el-icon :size="28"><ChatDotRound /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-value">
            <el-skeleton v-if="loading" :rows="0" animated style="width: 60px; height: 32px;" />
            <span v-else>{{ animatedStats.comments }}</span>
          </div>
          <div class="stat-label">{{ t('dashboard.stats.comments') }}</div>
        </div>
      </div>

      <!-- 活跃用户 -->
      <div class="stat-card users">
        <div class="stat-icon">
          <el-icon :size="28"><User /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-value">
            <el-skeleton v-if="loading" :rows="0" animated style="width: 60px; height: 32px;" />
            <span v-else>{{ animatedStats.users }}</span>
          </div>
          <div class="stat-label">{{ t('dashboard.stats.users') }}</div>
        </div>
      </div>

      <!-- 资源总数 -->
      <div class="stat-card resources">
        <div class="stat-icon">
          <el-icon :size="28"><Folder /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-value">
            <el-skeleton v-if="loading" :rows="0" animated style="width: 60px; height: 32px;" />
            <span v-else>{{ animatedStats.resources }}</span>
          </div>
          <div class="stat-label">{{ t('dashboard.stats.resources') }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { Document, ChatDotRound, User, Folder } from '@element-plus/icons-vue'

const { t } = useI18n()

const props = defineProps({
  stats: {
    type: Object,
    default: () => ({
      articles: 0,
      comments: 0,
      users: 0,
      resources: 0
    })
  },
  loading: {
    type: Boolean,
    default: false
  }
})

// 动画数值
const animatedStats = ref({
  articles: 0,
  comments: 0,
  users: 0,
  resources: 0
})

// 数字动画函数
const animateValue = (key, endValue, duration = 1000) => {
  const startValue = animatedStats.value[key]
  const startTime = performance.now()
  
  const animate = (currentTime) => {
    const elapsed = currentTime - startTime
    const progress = Math.min(elapsed / duration, 1)
    
    // 使用 easeOutQuart 缓动函数
    const easeProgress = 1 - Math.pow(1 - progress, 4)
    animatedStats.value[key] = Math.round(startValue + (endValue - startValue) * easeProgress)
    
    if (progress < 1) {
      requestAnimationFrame(animate)
    }
  }
  
  requestAnimationFrame(animate)
}

// 监听 stats 变化，触发动画
watch(() => props.stats, (newStats) => {
  if (!props.loading && newStats) {
    Object.keys(newStats).forEach(key => {
      if (animatedStats.value.hasOwnProperty(key)) {
        animateValue(key, newStats[key])
      }
    })
  }
}, { deep: true, immediate: true })
</script>

<style lang="scss" scoped>
.dashboard-stats {
  margin-bottom: 0;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.stat-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
  transition: all 0.3s ease;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  }

  .stat-icon {
    width: 56px;
    height: 56px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  .stat-content {
    flex: 1;
    min-width: 0;

    .stat-value {
      font-size: 28px;
      font-weight: 700;
      line-height: 1.2;
      margin-bottom: 4px;
    }

    .stat-label {
      font-size: 14px;
      color: var(--text-color-secondary);
    }
  }

  // 不同类型的颜色
  &.articles {
    .stat-icon {
      background: rgba(64, 158, 255, 0.1);
      color: #409eff;
    }
    .stat-value {
      color: #409eff;
    }
  }

  &.comments {
    .stat-icon {
      background: rgba(103, 194, 58, 0.1);
      color: #67c23a;
    }
    .stat-value {
      color: #67c23a;
    }
  }

  &.users {
    .stat-icon {
      background: rgba(230, 162, 60, 0.1);
      color: #e6a23c;
    }
    .stat-value {
      color: #e6a23c;
    }
  }

  &.resources {
    .stat-icon {
      background: rgba(144, 147, 153, 0.1);
      color: #909399;
    }
    .stat-value {
      color: #909399;
    }
  }
}

// 响应式
@media (max-width: 992px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 576px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }

  .stat-card {
    padding: 20px;

    .stat-icon {
      width: 48px;
      height: 48px;
    }

    .stat-content {
      .stat-value {
        font-size: 24px;
      }
    }
  }
}
</style>
