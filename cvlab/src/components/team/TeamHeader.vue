<template>
  <section class="team-header">
    <div class="container">
      <div class="header-content">
        <h1 class="page-title animate-on-scroll">{{ title }}</h1>
        <p class="page-description animate-on-scroll delay-100">{{ description }}</p>
      </div>
    </div>
    <!-- 添加装饰元素 -->
    <div class="decoration-circle circle-1"></div>
    <div class="decoration-circle circle-2"></div>
    <div class="decoration-circle circle-3"></div>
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
  }
});
</script>

<style lang="scss" scoped>
.team-header {
  padding: 90px 0 70px;
  position: relative;
  overflow: hidden;
  background: linear-gradient(135deg, #1a56db 0%, #4f46e5 100%);

  // 装饰元素
  .decoration-circle {
    position: absolute;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.1);
    z-index: 0;
  }

  .circle-1 {
    top: 20%;
    left: 5%;
    width: 300px;
    height: 300px;
    animation: float 15s ease-in-out infinite;
  }

  .circle-2 {
    bottom: 10%;
    right: 5%;
    width: 250px;
    height: 250px;
    animation: float 18s ease-in-out infinite reverse;
    animation-delay: 2s;
  }

  .circle-3 {
    top: 40%;
    right: 20%;
    width: 180px;
    height: 180px;
    animation: float 20s ease-in-out infinite;
    animation-delay: 1s;
  }

  .header-content {
    position: relative;
    z-index: 1;
    text-align: center;
    max-width: 800px;
    margin: 0 auto;
  }

  .page-title {
    font-size: 3.5rem;
    font-weight: 800;
    margin-bottom: 24px;
    color: #ffffff;
    letter-spacing: -0.5px;
    text-shadow: 0 10px 30px rgba(26, 86, 219, 0.1);
  }

  .page-description {
    font-size: 1.25rem;
    line-height: 1.7;
    color: rgba(255, 255, 255, 0.9);
    margin-bottom: 40px;
    max-width: 700px;
    margin-left: auto;
    margin-right: auto;
  }
}

@keyframes float {
  0% {
    transform: translate(0, 0);
  }
  50% {
    transform: translate(-10px, 10px);
  }
  100% {
    transform: translate(0, 0);
  }
}

// 响应式设计
@media (max-width: 768px) {
  .team-header {
    padding: 70px 0 50px;

    .page-title {
      font-size: 2.5rem;
    }

    .page-description {
      font-size: 1.1rem;
    }
  }
}

@media (max-width: 480px) {
  .team-header {
    padding: 50px 0 35px;

    .page-title {
      font-size: 2rem;
    }
  }
}
</style> 
