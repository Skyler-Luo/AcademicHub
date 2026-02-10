<template>
    <div class="floating-buttons-container">
        <slot></slot>
    </div>
</template>

<script setup>
// 简化版悬浮按钮容器
</script>

<style lang="scss" scoped>
.floating-buttons-container {
    position: fixed;
    right: 30px;
    bottom: 100px;
    z-index: 99999;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
}

@media (max-width: 768px) {
    .floating-buttons-container {
        right: 20px;
        bottom: 80px;
    }
}
</style>
