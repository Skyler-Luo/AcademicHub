<template>
  <div class="loading-skeleton" :class="[`skeleton-${type}`, { 'skeleton-animated': animated }]">
    <!-- 文章卡片骨架屏 -->
    <template v-if="type === 'article-card'">
      <div class="skeleton-card" v-for="i in count" :key="i">
        <div class="skeleton-cover shimmer"></div>
        <div class="skeleton-content">
          <div class="skeleton-title shimmer"></div>
          <div class="skeleton-text shimmer"></div>
          <div class="skeleton-text short shimmer"></div>
          <div class="skeleton-meta">
            <div class="skeleton-avatar shimmer"></div>
            <div class="skeleton-info shimmer"></div>
          </div>
        </div>
      </div>
    </template>

    <!-- 文章列表骨架屏 -->
    <template v-else-if="type === 'article-list'">
      <div class="skeleton-list-item" v-for="i in count" :key="i">
        <div class="skeleton-list-cover shimmer"></div>
        <div class="skeleton-list-content">
          <div class="skeleton-title shimmer"></div>
          <div class="skeleton-text shimmer"></div>
          <div class="skeleton-meta-row">
            <div class="skeleton-tag shimmer"></div>
            <div class="skeleton-tag shimmer"></div>
            <div class="skeleton-tag shimmer"></div>
          </div>
        </div>
      </div>
    </template>

    <!-- 资源卡片骨架屏 -->
    <template v-else-if="type === 'resource-card'">
      <div class="skeleton-resource-card" v-for="i in count" :key="i">
        <div class="skeleton-icon shimmer"></div>
        <div class="skeleton-resource-content">
          <div class="skeleton-title short shimmer"></div>
          <div class="skeleton-text shimmer"></div>
          <div class="skeleton-meta-row">
            <div class="skeleton-tag shimmer"></div>
            <div class="skeleton-info shimmer"></div>
          </div>
        </div>
      </div>
    </template>

    <!-- 项目卡片骨架屏 -->
    <template v-else-if="type === 'project-card'">
      <div class="skeleton-project-card" v-for="i in count" :key="i">
        <div class="skeleton-project-cover shimmer"></div>
        <div class="skeleton-project-content">
          <div class="skeleton-title shimmer"></div>
          <div class="skeleton-text shimmer"></div>
          <div class="skeleton-text short shimmer"></div>
          <div class="skeleton-avatars">
            <div class="skeleton-avatar small shimmer" v-for="j in 3" :key="j"></div>
          </div>
        </div>
      </div>
    </template>

    <!-- 学习路径卡片骨架屏 -->
    <template v-else-if="type === 'learning-card'">
      <div class="skeleton-learning-card" v-for="i in count" :key="i">
        <div class="skeleton-learning-header">
          <div class="skeleton-icon small shimmer"></div>
          <div class="skeleton-title shimmer"></div>
        </div>
        <div class="skeleton-text shimmer"></div>
        <div class="skeleton-progress shimmer"></div>
        <div class="skeleton-meta-row">
          <div class="skeleton-tag shimmer"></div>
          <div class="skeleton-info shimmer"></div>
        </div>
      </div>
    </template>

    <!-- 日历骨架屏 -->
    <template v-else-if="type === 'calendar'">
      <div class="skeleton-calendar">
        <div class="skeleton-calendar-header">
          <div class="skeleton-btn shimmer"></div>
          <div class="skeleton-title shimmer"></div>
          <div class="skeleton-btn shimmer"></div>
        </div>
        <div class="skeleton-calendar-grid">
          <div class="skeleton-day shimmer" v-for="i in 35" :key="i"></div>
        </div>
      </div>
    </template>

    <!-- 评论骨架屏 -->
    <template v-else-if="type === 'comment'">
      <div class="skeleton-comment" v-for="i in count" :key="i">
        <div class="skeleton-avatar shimmer"></div>
        <div class="skeleton-comment-content">
          <div class="skeleton-comment-header">
            <div class="skeleton-name shimmer"></div>
            <div class="skeleton-time shimmer"></div>
          </div>
          <div class="skeleton-text shimmer"></div>
          <div class="skeleton-text short shimmer"></div>
        </div>
      </div>
    </template>

    <!-- 通知骨架屏 -->
    <template v-else-if="type === 'notification'">
      <div class="skeleton-notification" v-for="i in count" :key="i">
        <div class="skeleton-icon shimmer"></div>
        <div class="skeleton-notification-content">
          <div class="skeleton-title short shimmer"></div>
          <div class="skeleton-text shimmer"></div>
          <div class="skeleton-time shimmer"></div>
        </div>
      </div>
    </template>

    <!-- 统计卡片骨架屏 -->
    <template v-else-if="type === 'stats'">
      <div class="skeleton-stats-grid">
        <div class="skeleton-stat-card" v-for="i in count" :key="i">
          <div class="skeleton-stat-value shimmer"></div>
          <div class="skeleton-stat-label shimmer"></div>
        </div>
      </div>
    </template>

    <!-- 详情页骨架屏 -->
    <template v-else-if="type === 'detail'">
      <div class="skeleton-detail">
        <div class="skeleton-detail-header shimmer"></div>
        <div class="skeleton-detail-content">
          <div class="skeleton-title large shimmer"></div>
          <div class="skeleton-meta-row">
            <div class="skeleton-avatar shimmer"></div>
            <div class="skeleton-info shimmer"></div>
            <div class="skeleton-tag shimmer"></div>
          </div>
          <div class="skeleton-body">
            <div class="skeleton-text shimmer" v-for="i in 8" :key="i"></div>
          </div>
        </div>
      </div>
    </template>

    <!-- 默认骨架屏 -->
    <template v-else>
      <div class="skeleton-default" v-for="i in count" :key="i">
        <div class="skeleton-title shimmer"></div>
        <div class="skeleton-text shimmer"></div>
        <div class="skeleton-text short shimmer"></div>
      </div>
    </template>
  </div>
</template>

<script setup>
defineProps({
  type: {
    type: String,
    default: 'default',
    validator: (value) => [
      'default', 'article-card', 'article-list', 'resource-card',
      'project-card', 'learning-card', 'calendar', 'comment',
      'notification', 'stats', 'detail'
    ].includes(value)
  },
  count: {
    type: Number,
    default: 3
  },
  animated: {
    type: Boolean,
    default: true
  }
})
</script>


<style lang="scss" scoped>
.loading-skeleton {
  width: 100%;
}

// Shimmer 动画
@keyframes shimmer {
  0% {
    background-position: -200% 0;
  }
  100% {
    background-position: 200% 0;
  }
}

.shimmer {
  background: linear-gradient(
    90deg,
    #f0f0f0 25%,
    #e8e8e8 50%,
    #f0f0f0 75%
  );
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: 4px;
}

// 文章卡片骨架屏
.skeleton-article-card {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 24px;
}

.skeleton-card {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);

  .skeleton-cover {
    height: 180px;
  }

  .skeleton-content {
    padding: 20px;
  }

  .skeleton-title {
    height: 24px;
    margin-bottom: 12px;
    width: 80%;
  }

  .skeleton-text {
    height: 16px;
    margin-bottom: 8px;

    &.short {
      width: 60%;
    }
  }

  .skeleton-meta {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-top: 16px;
  }

  .skeleton-avatar {
    width: 32px;
    height: 32px;
    border-radius: 50%;
  }

  .skeleton-info {
    height: 14px;
    width: 100px;
  }
}

// 文章列表骨架屏
.skeleton-article-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.skeleton-list-item {
  display: flex;
  gap: 20px;
  padding: 20px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);

  .skeleton-list-cover {
    width: 160px;
    height: 100px;
    border-radius: 8px;
    flex-shrink: 0;
  }

  .skeleton-list-content {
    flex: 1;
    min-width: 0;
  }

  .skeleton-title {
    height: 22px;
    width: 70%;
    margin-bottom: 12px;
  }

  .skeleton-text {
    height: 16px;
    margin-bottom: 12px;
  }

  .skeleton-meta-row {
    display: flex;
    gap: 12px;
  }

  .skeleton-tag {
    height: 20px;
    width: 60px;
    border-radius: 10px;
  }
}

// 资源卡片骨架屏
.skeleton-resource-card {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
}

.skeleton-resource-card {
  display: flex;
  gap: 16px;
  padding: 20px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);

  .skeleton-icon {
    width: 48px;
    height: 48px;
    border-radius: 10px;
    flex-shrink: 0;
  }

  .skeleton-resource-content {
    flex: 1;
    min-width: 0;
  }

  .skeleton-title {
    height: 20px;
    margin-bottom: 8px;

    &.short {
      width: 60%;
    }
  }

  .skeleton-text {
    height: 14px;
    margin-bottom: 12px;
  }

  .skeleton-meta-row {
    display: flex;
    gap: 12px;
    align-items: center;
  }

  .skeleton-tag {
    height: 20px;
    width: 50px;
    border-radius: 10px;
  }

  .skeleton-info {
    height: 14px;
    width: 80px;
  }
}

// 项目卡片骨架屏
.skeleton-project-card {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 24px;
}

.skeleton-project-card {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);

  .skeleton-project-cover {
    height: 160px;
  }

  .skeleton-project-content {
    padding: 20px;
  }

  .skeleton-title {
    height: 22px;
    width: 75%;
    margin-bottom: 12px;
  }

  .skeleton-text {
    height: 14px;
    margin-bottom: 8px;

    &.short {
      width: 50%;
    }
  }

  .skeleton-avatars {
    display: flex;
    gap: 8px;
    margin-top: 16px;
  }

  .skeleton-avatar {
    width: 32px;
    height: 32px;
    border-radius: 50%;

    &.small {
      width: 28px;
      height: 28px;
    }
  }
}

// 学习路径卡片骨架屏
.skeleton-learning-card {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 24px;
}

.skeleton-learning-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);

  .skeleton-learning-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 16px;
  }

  .skeleton-icon {
    width: 40px;
    height: 40px;
    border-radius: 10px;

    &.small {
      width: 32px;
      height: 32px;
    }
  }

  .skeleton-title {
    height: 20px;
    flex: 1;
  }

  .skeleton-text {
    height: 14px;
    margin-bottom: 16px;
  }

  .skeleton-progress {
    height: 8px;
    border-radius: 4px;
    margin-bottom: 16px;
  }

  .skeleton-meta-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .skeleton-tag {
    height: 20px;
    width: 60px;
    border-radius: 10px;
  }

  .skeleton-info {
    height: 14px;
    width: 80px;
  }
}

// 日历骨架屏
.skeleton-calendar {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);

  .skeleton-calendar-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 24px;
  }

  .skeleton-btn {
    width: 36px;
    height: 36px;
    border-radius: 50%;
  }

  .skeleton-title {
    height: 28px;
    width: 160px;
  }

  .skeleton-calendar-grid {
    display: grid;
    grid-template-columns: repeat(7, 1fr);
    gap: 8px;
  }

  .skeleton-day {
    aspect-ratio: 1;
    border-radius: 8px;
  }
}

// 评论骨架屏
.skeleton-comment {
  display: flex;
  gap: 16px;
  padding: 16px;
  background: white;
  border-radius: 12px;
  margin-bottom: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);

  &:last-child {
    margin-bottom: 0;
  }

  .skeleton-avatar {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    flex-shrink: 0;
  }

  .skeleton-comment-content {
    flex: 1;
    min-width: 0;
  }

  .skeleton-comment-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
  }

  .skeleton-name {
    height: 16px;
    width: 80px;
  }

  .skeleton-time {
    height: 12px;
    width: 60px;
  }

  .skeleton-text {
    height: 14px;
    margin-bottom: 8px;

    &.short {
      width: 70%;
    }
  }
}

// 通知骨架屏
.skeleton-notification {
  display: flex;
  gap: 16px;
  padding: 16px 20px;
  background: white;
  border-radius: 12px;
  margin-bottom: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);

  &:last-child {
    margin-bottom: 0;
  }

  .skeleton-icon {
    width: 48px;
    height: 48px;
    border-radius: 50%;
    flex-shrink: 0;
  }

  .skeleton-notification-content {
    flex: 1;
    min-width: 0;
  }

  .skeleton-title {
    height: 18px;
    margin-bottom: 8px;

    &.short {
      width: 50%;
    }
  }

  .skeleton-text {
    height: 14px;
    margin-bottom: 8px;
  }

  .skeleton-time {
    height: 12px;
    width: 60px;
  }
}

// 统计卡片骨架屏
.skeleton-stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
}

.skeleton-stat-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  text-align: center;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);

  .skeleton-stat-value {
    height: 36px;
    width: 60%;
    margin: 0 auto 12px;
  }

  .skeleton-stat-label {
    height: 16px;
    width: 80%;
    margin: 0 auto;
  }
}

// 详情页骨架屏
.skeleton-detail {
  .skeleton-detail-header {
    height: 300px;
    border-radius: 0 0 12px 12px;
    margin-bottom: 24px;
  }

  .skeleton-detail-content {
    max-width: 800px;
    margin: 0 auto;
    padding: 0 20px;
  }

  .skeleton-title {
    height: 32px;
    margin-bottom: 20px;

    &.large {
      height: 40px;
      width: 80%;
    }
  }

  .skeleton-meta-row {
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 24px;
  }

  .skeleton-avatar {
    width: 40px;
    height: 40px;
    border-radius: 50%;
  }

  .skeleton-info {
    height: 16px;
    width: 120px;
  }

  .skeleton-tag {
    height: 24px;
    width: 60px;
    border-radius: 12px;
  }

  .skeleton-body {
    background: white;
    border-radius: 12px;
    padding: 30px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  }

  .skeleton-text {
    height: 16px;
    margin-bottom: 16px;

    &:nth-child(odd) {
      width: 100%;
    }

    &:nth-child(even) {
      width: 85%;
    }

    &:last-child {
      width: 60%;
      margin-bottom: 0;
    }
  }
}

// 默认骨架屏
.skeleton-default {
  background: white;
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);

  &:last-child {
    margin-bottom: 0;
  }

  .skeleton-title {
    height: 22px;
    width: 70%;
    margin-bottom: 16px;
  }

  .skeleton-text {
    height: 14px;
    margin-bottom: 12px;

    &.short {
      width: 50%;
    }
  }
}

// 响应式
@media (max-width: 768px) {
  .skeleton-list-item {
    flex-direction: column;

    .skeleton-list-cover {
      width: 100%;
      height: 150px;
    }
  }

  .skeleton-calendar {
    .skeleton-calendar-grid {
      gap: 4px;
    }
  }
}
</style>
