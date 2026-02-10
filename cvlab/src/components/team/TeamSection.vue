<template>
  <section class="team-section" :class="sectionClass">
    <div class="container">
      <h2 class="section-title animate-on-scroll">{{ title }}</h2>
      <p class="section-description animate-on-scroll delay-100">{{ description }}</p>

      <div class="team-grid" :class="gridClass">
        <slot></slot>
      </div>
    </div>
  </section>
</template>

<script setup>
import { defineProps } from 'vue';

defineProps({
  title: {
    type: String,
    required: true
  },
  description: {
    type: String,
    required: true
  },
  sectionClass: {
    type: String,
    default: ''
  },
  gridClass: {
    type: String,
    default: ''
  }
});
</script>

<style lang="scss" scoped>
// 团队部分样式
.team-section {
  padding: 36px 0 44px;
  position: relative;
  overflow: hidden;

  &:nth-child(even) {
    background: linear-gradient(to bottom, #f9fafb, #ffffff);
  }

  &:nth-child(odd) {
    background: linear-gradient(to bottom, #ffffff, #f9fafb);
  }

  // 添加装饰背景
  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 100%;
    background-image: url("data:image/svg+xml,%3Csvg width='100' height='100' viewBox='0 0 100 100' xmlns='http://www.w3.org/2000/svg'%3E%3Cpath d='M11 18c3.866 0 7-3.134 7-7s-3.134-7-7-7-7 3.134-7 7 3.134 7 7 7zm48 25c3.866 0 7-3.134 7-7s-3.134-7-7-7-7 3.134-7 7 3.134 7 7 7zm-43-7c1.657 0 3-1.343 3-3s-1.343-3-3-3-3 1.343-3 3 1.343 3 3 3zm63 31c1.657 0 3-1.343 3-3s-1.343-3-3-3-3 1.343-3 3 1.343 3 3 3zM34 90c1.657 0 3-1.343 3-3s-1.343-3-3-3-3 1.343-3 3 1.343 3 3 3zm56-76c1.657 0 3-1.343 3-3s-1.343-3-3-3-3 1.343-3 3 1.343 3 3 3zM12 86c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm28-65c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm23-11c2.76 0 5-2.24 5-5s-2.24-5-5-5-5 2.24-5 5 2.24 5 5 5zm-6 60c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm29 22c2.76 0 5-2.24 5-5s-2.24-5-5-5-5 2.24-5 5 2.24 5 5 5zM32 63c2.76 0 5-2.24 5-5s-2.24-5-5-5-5 2.24-5 5 2.24 5 5 5zm57-13c2.76 0 5-2.24 5-5s-2.24-5-5-5-5 2.24-5 5 2.24 5 5 5zm-9-21c1.105 0 2-.895 2-2s-.895-2-2-2-2 .895-2 2 .895 2 2 2zM60 91c1.105 0 2-.895 2-2s-.895-2-2-2-2 .895-2 2 .895 2 2 2zM35 41c1.105 0 2-.895 2-2s-.895-2-2-2-2 .895-2 2 .895 2 2 2zM12 60c1.105 0 2-.895 2-2s-.895-2-2-2-2 .895-2 2 .895 2 2 2z' fill='%231a56db' fill-opacity='0.02' fill-rule='evenodd'/%3E%3C/svg%3E");
    z-index: 0;
  }

  .section-title {
    font-size: 2.2rem;
    font-weight: 700;
    margin-top: 0;
    margin-bottom: 12px;
    text-align: center;
    color: #1a56db;
    position: relative;
    z-index: 1;

    &::after {
      content: '';
      display: block;
      width: 80px;
      height: 4px;
      background: linear-gradient(to right, #1a56db, #4f46e5);
      margin: 8px auto 0;
      border-radius: 2px;
    }
  }

  .section-description {
    text-align: center;
    max-width: 800px;
    margin: 0 auto 24px;
    color: #6b7280;
    line-height: 1.7;
    position: relative;
    z-index: 1;
  }
}

// 团队网格布局
.team-grid {
  display: grid;
  gap: 16px;
  position: relative;
  z-index: 1;
}

.group-stack {
  display: flex;
  flex-direction: column;
  gap: 32px;
}

// 导师网格
.mentors-grid {
  grid-template-columns: 1fr;
}

// 学生网格
.students-grid {
  grid-template-columns: repeat(4, minmax(0, 1fr));
}

// 校友网格
.alumni-grid {
  grid-template-columns: repeat(4, minmax(0, 1fr));
}

// 特殊部分样式
.mentors-section {
  .section-title {
    color: #1a56db;

    &::after {
      background: linear-gradient(to right, #1a56db, #4f46e5);
    }
  }
}

.students-section {
  .section-title {
    color: #4f46e5;

    &::after {
      background: linear-gradient(to right, #4f46e5, #7c3aed);
    }
  }
}

.alumni-section {
  .section-title {
    color: #0891b2;

    &::after {
      background: linear-gradient(to right, #0891b2, #0ea5e9);
    }
  }
}

// 响应式设计
@media (max-width: 768px) {
  .team-section {
    padding: 24px 0 32px;

    .section-title {
      font-size: 1.8rem;
    }
  }

  .students-grid,
  .alumni-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .group-stack {
    gap: 30px;
  }
}

@media (max-width: 480px) {

  .students-grid,
  .alumni-grid {
    grid-template-columns: 1fr;
  }

  .team-section {
    padding: 20px 0 28px;

    .section-title {
      font-size: 1.5rem;

      &::after {
        width: 60px;
        margin-top: 10px;
      }
    }

    .section-description {
      margin-bottom: 18px;
    }
  }
}
</style>
