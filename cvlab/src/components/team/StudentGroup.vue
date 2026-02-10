<template>
  <div class="student-group" v-if="students.length > 0">
    <h3 class="group-title animate-on-scroll">{{ title }}</h3>
    <div class="team-grid students-grid">
      <slot>
        <team-member-card v-for="student in students" :key="student.id" :member="student"
          card-type="student-card animate-on-scroll" :show-actions="false" />
      </slot>
    </div>
  </div>
</template>

<script setup>
import { defineProps } from 'vue';
import TeamMemberCard from './TeamMemberCard.vue';

defineProps({
  title: {
    type: String,
    required: true
  },
  students: {
    type: Array,
    default: () => []
  }
});
</script>

<style lang="scss" scoped>
.student-group {
  margin-bottom: 60px;
  position: relative;

  &:last-child {
    margin-bottom: 0;
  }

  .group-title {
    font-size: 1.8rem;
    color: #4f46e5;
    margin-bottom: 20px;
    position: relative;
    padding-left: 15px;

    &::before {
      content: '';
      position: absolute;
      left: 0;
      top: 0;
      bottom: 0;
      width: 4px;
      background: linear-gradient(to bottom, #4f46e5, #1a56db);
      border-radius: 4px;
    }
  }
}

// 团队网格布局
.team-grid {
  display: grid;
  gap: 16px;
}

// 学生网格
.students-grid {
  grid-template-columns: repeat(4, minmax(0, 1fr));
}

// 响应式设计
/* 统一与校友区域断点：768px 为 2 列，480px 为 1 列 */

@media (max-width: 768px) {
  .student-group {
    margin-bottom: 40px;

    .group-title {
      font-size: 1.5rem;
    }
  }

  .students-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 480px) {
  .students-grid {
    grid-template-columns: 1fr;
  }
}
</style>
