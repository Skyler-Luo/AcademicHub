<template>
  <div
    class="notification-toast"
    @click="$emit('open')"
  >
    <div class="toast-icon">
      <el-icon :size="20"><Bell /></el-icon>
    </div>
    <button type="button" class="toast-content">
      <span class="toast-title">{{ $t('notifications.newNotification') }}</span>
      <span class="toast-message">{{ message }}</span>
    </button>
    <el-button class="toast-close" :aria-label="$t('notifications.dismiss')" link @click.stop="$emit('close')">
      <el-icon><Close /></el-icon>
    </el-button>
  </div>
</template>

<script setup>
import { Bell, Close } from '@element-plus/icons-vue'

defineProps({ message: String })
defineEmits(['open', 'close'])
</script>

<style lang="scss">
// 通知弹窗样式
.notification-toast {
  position: fixed;
  top: 90px;
  right: 20px;
  box-sizing: border-box;
  width: min(360px, calc(100vw - 40px));
  padding: 16px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
  display: flex;
  align-items: flex-start;
  gap: 12px;
  cursor: pointer;
  z-index: 2000;
  transition: all 0.3s ease;

  &:hover {
    box-shadow: 0 6px 24px rgba(0, 0, 0, 0.2);
    transform: translateY(-2px);
  }
}

.toast-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #1e3a8a, #3b82f6);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;

  .el-icon {
    color: #fff;
  }
}

.toast-content {
  flex: 1;
  min-width: 0;
  padding: 0;
  border: 0;
  background: none;
  font: inherit;
  text-align: start;
  cursor: pointer;
}

.toast-title {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  display: block;
  margin-bottom: 4px;
}

.toast-message {
  margin: 0;
  font-size: 13px;
  color: #666;
  line-height: 1.5;
  overflow-wrap: anywhere;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.toast-close {
  flex-shrink: 0;
  color: #999;

  &:hover {
    color: #333;
  }
}
</style>
