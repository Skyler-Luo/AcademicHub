<template>
  <section class="team-nav">
    <div class="container">
      <el-tabs :model-value="activeCategory" @update:model-value="handleCategoryChange" class="custom-tabs">
        <el-tab-pane v-for="category in categories" :key="category.value" :label="t(category.labelKey)"
          :name="category.value">
        </el-tab-pane>
      </el-tabs>
    </div>
  </section>
</template>

<script setup>
import { useI18n } from 'vue-i18n';

const { t } = useI18n();

defineProps({
  categories: {
    type: Array,
    required: true
  },
  activeCategory: {
    type: String,
    required: true
  }
});

const emit = defineEmits(['update:active-category', 'category-change']);

const handleCategoryChange = (newCategory) => {
  emit('update:active-category', newCategory);
  emit('category-change', newCategory);
};
</script>

<style lang="scss" scoped>
.team-nav {
  padding: 20px 0;
  background-color: white;
  box-shadow: 0 4px 15px -1px rgba(0, 0, 0, 0.08);
  position: sticky;
  top: 0;
  z-index: 10;
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  
  // 可以通过::v-deep来自定义Element Plus的Tab样式
  :deep(.el-tabs__header) {
    margin-bottom: 0;
  }
  
  :deep(.el-tabs__nav-wrap::after) {
    height: 1px;
    background-color: rgba(0, 0, 0, 0.05);
  }
  
  :deep(.el-tabs__active-bar) {
    background-color: #1a56db;
    height: 3px;
    border-radius: 3px;
  }
  
  :deep(.el-tabs__item) {
    font-size: 1rem;
    color: #6b7280;
    padding: 0 20px;
    height: 50px;
    line-height: 50px;
    transition: all 0.3s;
    
    &.is-active {
      color: #1a56db;
      font-weight: 600;
    }
    
    &:hover {
      color: #4f46e5;
    }
  }
}

// 响应式设计
@media (max-width: 768px) {
  .team-nav {
    padding: 10px 0;
    
    :deep(.el-tabs__item) {
      padding: 0 15px;
      height: 40px;
      line-height: 40px;
      font-size: 0.9rem;
    }
  }
}

@media (max-width: 480px) {
  .team-nav {
    :deep(.el-tabs__item) {
      padding: 0 10px;
      font-size: 0.85rem;
    }
  }
}
</style> 
