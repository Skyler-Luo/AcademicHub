<template>
  <NotificationBell v-if="authStore.isAuthenticated" class="header-notification" />
  <!-- 用户头像下拉菜单 -->
  <el-dropdown v-if="authStore.isAuthenticated" trigger="click" class="user-dropdown">
    <div class="user-avatar-wrapper">
      <el-avatar :size="36" :src="userAvatarUrl" class="user-avatar" @error="handleAvatarError">
        {{ userInitial }}
      </el-avatar>
    </div>
    <template #dropdown>
      <el-dropdown-menu>
        <el-dropdown-item @click="goToProfile">
          <el-icon>
            <User />
          </el-icon>
          {{ t('nav.profile') }}
        </el-dropdown-item>
        <el-dropdown-item @click="goToMyArticles">
          <el-icon>
            <Document />
          </el-icon>
          {{ t('nav.myArticles') }}
        </el-dropdown-item>
        <el-dropdown-item @click="goToMyFavorites">
          <el-icon>
            <Star />
          </el-icon>
          {{ t('nav.myFavorites') }}
        </el-dropdown-item>
        <el-dropdown-item divided @click="$emit('logout')">
          <el-icon>
            <SwitchButton />
          </el-icon>
          {{ t('auth.logout') }}
        </el-dropdown-item>
      </el-dropdown-menu>
    </template>
  </el-dropdown>
  <router-link v-else to="/login" class="login-btn">
    <el-button type="text">{{ t('auth.login') }}</el-button>
  </router-link>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { User, Document, Star, SwitchButton } from '@element-plus/icons-vue'
import { useAuthStore } from '@/store/auth'
import NotificationBell from '@/components/internal/NotificationBell.vue'

defineEmits(['logout'])
const authStore = useAuthStore()
const router = useRouter()
const { t } = useI18n()
const avatarLoadError = ref(false)
watch(() => authStore.user?.avatar, () => { avatarLoadError.value = false })

// 用户头像 URL（通过代理访问）
const userAvatarUrl = computed(() => {
  if (avatarLoadError.value) return ''
  return authStore.user?.avatar || ''
})

const userInitial = computed(() => {
  const name = authStore.user?.username || authStore.user?.name || ''
  if (!authStore.user?.id && name === 'user') return ''
  return (name.charAt(0) || '').toUpperCase()
})

const handleAvatarError = () => {
  avatarLoadError.value = true
}

// 导航到个人中心
const goToProfile = () => {
  router.push('/community/profile')
}

// 导航到我的文章
const goToMyArticles = () => {
  router.push('/community/profile/articles')
}

// 导航到我的收藏
const goToMyFavorites = () => {
  router.push('/community/profile/favorites')
}
</script>

<style lang="scss" scoped>
.login-btn {
  margin-right: 16px;
  font-weight: 500;
  transition: all 0.3s ease;

  &:hover {
    color: var(--primary-color);
    opacity: 0.9;
  }
}

.header-notification {
  margin-left: 60px;
}

// 用户头像下拉菜单
.user-dropdown {
  margin-left: 12px;

  .user-avatar-wrapper {
    cursor: pointer;
    display: flex;
    align-items: center;
    padding: 4px;
    border-radius: 50%;
    transition: all 0.3s ease;

    &:hover {
      background-color: rgba(30, 58, 138, 0.08);
    }
  }

  .user-avatar {
    border: 2px solid transparent;
    background: linear-gradient(135deg, #e8eef7, #f0f4fa);
    transition: all 0.3s ease;

    &:hover {
      border-color: var(--primary-color);
      box-shadow: 0 2px 8px rgba(30, 58, 138, 0.2);
    }
  }
}

:deep(.el-dropdown-menu__item) {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;

  .el-icon {
    font-size: 16px;
    color: var(--text-color-secondary);
  }

  &:hover .el-icon {
    color: var(--primary-color);
  }
}
</style>
