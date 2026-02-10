<template>
  <header class="app-header">
    <div class="container">
      <div class="header-wrapper">
        <div class="logo">
          <router-link to="/">
            <div class="logo-container">
              <div class="sisyphus-icon">
                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 60" width="50" height="40">
                  <!-- 定义深蓝渐变 -->
                  <defs>
                    <linearGradient id="deepBlueGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                      <stop offset="0%" stop-color="#0f2c5c" />
                      <stop offset="100%" stop-color="#1e3a8a" />
                    </linearGradient>
                    <!-- 卡通风格阴影 -->
                    <filter id="cartoonShadow" x="-20%" y="-20%" width="140%" height="140%">
                      <feGaussianBlur in="SourceAlpha" stdDeviation="2" />
                      <feOffset dx="1" dy="2" result="offsetblur" />
                      <feFlood flood-color="#0f2c5c" flood-opacity="0.3" />
                      <feComposite in2="offsetblur" operator="in" />
                      <feMerge>
                        <feMergeNode />
                        <feMergeNode in="SourceGraphic" />
                      </feMerge>
                    </filter>
                  </defs>

                  <!-- 卡通风格斜面 - 保持之前的角度 -->
                  <path class="mountain" d="M5,59 L95,7" fill="none" stroke="url(#deepBlueGradient)" stroke-width="3"
                    stroke-linecap="round" stroke-linejoin="round" filter="url(#cartoonShadow)" />

                  <!-- 更圆的卡通风格石头 - 往上移动 -->
                  <circle class="boulder" cx="52" cy="18" r="12" fill="rgba(15, 44, 92, 0.06)"
                    stroke="url(#deepBlueGradient)" stroke-width="2.2" filter="url(#cartoonShadow)" />

                  <!-- 卡通风格小人 - 无阴影 -->
                  <g class="person-group" transform="translate(-22, -35) scale(1.8)">
                    <!-- 头部 - 更圆 -->
                    <circle class="head" cx="30" cy="30" r="3.2" fill="none" stroke="url(#deepBlueGradient)"
                      stroke-width="1.8" />

                    <!-- 身体 - 弯曲一点但保持位置 -->
                    <path class="body" d="M30,33 Q30.5,35.5 30,38" stroke="url(#deepBlueGradient)" stroke-width="1.8"
                      stroke-linecap="round" />

                    <!-- 双臂 - 卡通式弯曲 -->
                    <path class="arms" d="M30,35 Q27.5,35.5 26,37 M30,35 Q32,34 34,33" stroke="url(#deepBlueGradient)"
                      stroke-width="1.8" stroke-linecap="round" />

                    <!-- 双腿 - 卡通式弯曲 -->
                    <path class="legs" d="M30,38 Q28.5,39 27,40 M30,38 Q31.5,39 33,40" stroke="url(#deepBlueGradient)"
                      stroke-width="1.8" stroke-linecap="round" />
                  </g>
                </svg>
              </div>
              <h1 class="logo-text">Sisyphus CV Lab</h1>
              <span class="logo-underline"></span>
            </div>
          </router-link>
        </div>
        <nav class="desktop-nav">
          <ul v-if="!isInternalCommunity">
            <li v-for="(item, index) in publicNavItems" :key="index" class="nav-item">
              <router-link :to="item.path" :class="{ active: isActive(item.path) }">
                <span class="nav-text">{{ t(item.titleKey) }}</span>
                <span class="nav-hover-effect"></span>
              </router-link>
            </li>
          </ul>
          <ul v-else>
            <li v-for="(item, index) in communityNavItems" :key="index" class="nav-item">
              <router-link :to="item.path" :class="{ active: isActive(item.path) }">
                <span class="nav-text">{{ t(item.titleKey) }}</span>
                <span class="nav-hover-effect"></span>
              </router-link>
            </li>
          </ul>
        </nav>
        <div class="header-actions">
          <template v-if="isInternalCommunity">
            <GlobalSearch class="header-search" />
          </template>
          <language-switcher />
          <template v-if="isInternalCommunity">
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
                  <el-dropdown-item divided @click="handleLogout">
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
        </div>
        <div class="mobile-menu-toggle" @click="toggleMobileMenu" aria-label="菜单" role="button" tabindex="0">
          <div class="hamburger-menu" :class="{ 'active': mobileMenuOpen }">
            <span></span>
            <span></span>
            <span></span>
          </div>
        </div>
      </div>
    </div>
    <transition name="mobile-nav-fade">
      <div class="mobile-nav" v-show="mobileMenuOpen" :class="{ active: mobileMenuOpen }">
        <ul v-if="!isInternalCommunity">
          <li v-for="(item, index) in publicNavItems" :key="index" class="mobile-nav-item">
            <router-link :to="item.path" @click="closeMobileMenu" :class="{ active: isActive(item.path) }">
              {{ t(item.titleKey) }}
            </router-link>
          </li>
          <li class="mobile-nav-item language-item">
            <language-switcher />
          </li>
        </ul>
        <ul v-else>
          <li v-for="(item, index) in communityNavItems" :key="index" class="mobile-nav-item">
            <router-link :to="item.path" @click="closeMobileMenu" :class="{ active: isActive(item.path) }">
              {{ t(item.titleKey) }}
            </router-link>
          </li>
          <li v-if="authStore.isAuthenticated" class="mobile-nav-item">
            <router-link to="/community/profile" @click="closeMobileMenu"
              :class="{ active: isActive('/community/profile') }">
              {{ t('nav.profile') }}
            </router-link>
          </li>
          <li class="mobile-nav-item">
            <router-link to="/" @click="closeMobileMenu">
              {{ t('nav.backToPublic') }}
            </router-link>
          </li>
          <li v-if="authStore.isAuthenticated" class="mobile-nav-item">
            <a href="#" @click.prevent="handleLogout" class="logout-link">
              {{ t('auth.logout') }}
            </a>
          </li>
          <li v-else class="mobile-nav-item">
            <router-link to="/login" @click="closeMobileMenu">
              {{ t('auth.login') }}
            </router-link>
          </li>
          <li class="mobile-nav-item language-item">
            <language-switcher />
          </li>
        </ul>
      </div>
    </transition>
  </header>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { User, Document, Star, SwitchButton } from '@element-plus/icons-vue'
import LanguageSwitcher from '@/components/common/LanguageSwitcher.vue'
import GlobalSearch from '@/components/internal/GlobalSearch.vue'
import NotificationBell from '@/components/internal/NotificationBell.vue'
import { useAuthStore } from '@/store/auth'

const route = useRoute()
const router = useRouter()
const mobileMenuOpen = ref(false)
const avatarLoadError = ref(false)
const { t } = useI18n()
const authStore = useAuthStore()

// 对外展示导航菜单数据
const publicNavItems = [
  { titleKey: 'nav.home', path: '/' },
  { titleKey: 'nav.team', path: '/team' },
  { titleKey: 'nav.research', path: '/research' },
  { titleKey: 'nav.news', path: '/news' },
  { titleKey: 'nav.about', path: '/about' },
  { titleKey: 'nav.community', path: '/community' }
]

// 内部社区导航菜单数据
const communityNavItems = [
  { titleKey: 'nav.communityHome', path: '/community' },
  { titleKey: 'nav.articles', path: '/community/articles' },
  { titleKey: 'nav.resources', path: '/community/resources' },
  { titleKey: 'nav.calendar', path: '/community/calendar' },
  { titleKey: 'analytics.title', path: '/community/analytics' }
]

// 判断当前是否为内部社区页面
const isInternalCommunity = computed(() => {
  return route.path.startsWith('/community')
})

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

// 检查当前路由是否激活
const isActive = (path) => {
  return route.path === path
}

// 切换移动端菜单
const toggleMobileMenu = () => {
  mobileMenuOpen.value = !mobileMenuOpen.value
  if (mobileMenuOpen.value) {
    // 禁用页面滚动
    document.body.style.overflow = 'hidden'
  } else {
    // 恢复页面滚动
    document.body.style.overflow = ''
  }
}

// 关闭移动端菜单
const closeMobileMenu = () => {
  mobileMenuOpen.value = false
  document.body.style.overflow = ''
}

// 处理ESC键关闭菜单
const handleEscKey = (event) => {
  if (event.key === 'Escape' && mobileMenuOpen.value) {
    closeMobileMenu()
  }
}

// 处理窗口尺寸变化
const handleResize = () => {
  if (window.innerWidth > 768 && mobileMenuOpen.value) {
    closeMobileMenu()
  }
}

const handleAvatarError = () => {
  avatarLoadError.value = true
}

// 添加事件监听器
onMounted(() => {
  window.addEventListener('keydown', handleEscKey)
  window.addEventListener('resize', handleResize)
})

// 移除事件监听器
onUnmounted(() => {
  window.removeEventListener('keydown', handleEscKey)
  window.removeEventListener('resize', handleResize)
})

// 处理登出
const handleLogout = async () => {
  await authStore.logout()
  router.push('/')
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
.container {
  width: 100%;
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.app-header {
  background-color: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(15px);
  -webkit-backdrop-filter: blur(15px);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  z-index: 1000;
  transition: all 0.4s ease;
  border-bottom: 1px solid rgba(0, 0, 0, 0.04);

  &:before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 3px;
    background: linear-gradient(90deg, var(--primary-color), var(--secondary-color), var(--accent-color));
    opacity: 0;
    transition: opacity 0.4s ease;
  }

  &:hover {
    background-color: rgba(255, 255, 255, 0.95);
    box-shadow: 0 4px 25px rgba(0, 0, 0, 0.1);

    &:before {
      opacity: 1;
    }
  }
}

.header-wrapper {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 75px;
  padding: 0;
  position: relative;

  &:after {
    content: '';
    position: absolute;
    bottom: -1px;
    left: 0;
    width: 100%;
    height: 1px;
    background: linear-gradient(90deg,
        transparent 0%,
        rgba(30, 58, 138, 0.05) 20%,
        rgba(30, 58, 138, 0.1) 50%,
        rgba(30, 58, 138, 0.05) 80%,
        transparent 100%);
    opacity: 0;
    transition: opacity 0.3s ease;
  }

  &:hover:after {
    opacity: 1;
  }
}

.logo {
  position: relative;

  a {
    text-decoration: none;
  }

  .logo-container {
    position: relative;
    padding: 5px 0;
    display: flex;
    align-items: center;
    gap: 8px;
    transition: transform 0.4s cubic-bezier(0.165, 0.84, 0.44, 1);

    &:hover {
      transform: translateY(-2px);

      .logo-text {
        text-shadow: 1px 3px 6px rgba(30, 58, 138, 0.2);
      }

      .logo-underline {
        width: 100%;
        opacity: 0.8;
      }

      .sisyphus-icon {
        transform: scale(1.05);

        .boulder {
          filter: drop-shadow(0px 2px 4px rgba(30, 58, 138, 0.3));
        }

        .mountain,
        .mountain-surface {
          stroke-opacity: 0.9;
        }
      }
    }
  }

  .sisyphus-icon {
    height: 44px;
    width: 54px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.4s cubic-bezier(0.165, 0.84, 0.44, 1);
    position: relative;
    filter: drop-shadow(0px 1px 2px rgba(30, 58, 138, 0.1));
    margin-right: 2px;

    svg {
      overflow: visible;
      position: relative;
      display: block;
      width: 100%;
      height: 100%;
    }

    .mountain,
    .mountain-surface,
    .boulder,
    .head,
    .body,
    .arms,
    .legs {
      stroke: #1e3a8a;
      stroke-linecap: round;
      stroke-linejoin: round;
      transition: all 0.4s ease;
    }

    .boulder {
      filter: drop-shadow(0px 1px 2px rgba(30, 58, 138, 0.15));
    }
  }

  h1 {
    font-size: clamp(22px, 5vw, 28px);
    font-weight: 700;
    margin: 0;
    line-height: 1;
  }

  .logo-text {
    font-family: 'Comic Sans MS', cursive;
    background: linear-gradient(to right, #0f2c5c, #1e3a8a);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    letter-spacing: 0.5px;
    position: relative;
    transition: all 0.4s cubic-bezier(0.165, 0.84, 0.44, 1);
    text-shadow: 1px 2px 4px rgba(15, 44, 92, 0.1);
    padding-bottom: 4px;
    margin-bottom: 0;
  }

  .logo-underline {
    display: block;
    position: absolute;
    bottom: -2px;
    left: 0;
    width: 0;
    height: 2px;
    background: linear-gradient(to right, #0f2c5c, #1e3a8a);
    transition: all 0.4s cubic-bezier(0.165, 0.84, 0.44, 1);
    border-radius: 2px;
    opacity: 0.6;
  }
}

.desktop-nav {
  ul {
    display: flex;
    list-style: none;
    padding: 0;
    margin: 0;
  }

  .nav-item {
    margin-left: 35px;
    position: relative;

    a {
      font-family: 'Raleway', sans-serif;
      font-size: 16px;
      font-weight: 500;
      color: var(--text-color, #333);
      display: inline-block;
      padding: 8px 0;
      position: relative;
      text-decoration: none;
      transition: all 0.3s ease;

      .nav-hover-effect {
        position: absolute;
        bottom: 0;
        left: 0;
        width: 0;
        height: 2px;
        background: #1e3a8a;
        transition: width 0.3s ease, opacity 0.3s ease;
        opacity: 0;
        border-radius: 2px;
      }

      &:hover {
        color: var(--primary-color, #1e3a8a);
        transform: translateY(-2px);

        .nav-hover-effect {
          width: 100%;
          opacity: 1;
          background: linear-gradient(to right, #0f2c5c, #1e3a8a);
        }
      }

      &.active {
        color: var(--primary-color, #1e3a8a);
        font-weight: 600;

        &:after {
          content: '';
          position: absolute;
          bottom: 0;
          left: 0;
          width: 100%;
          height: 2px;
          background: linear-gradient(to right, #0f2c5c, #1e3a8a);
          border-radius: 2px;
        }
      }
    }
  }
}

.mobile-menu-toggle {
  display: none;
  cursor: pointer;
  width: 44px;
  height: 44px;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: background-color 0.3s;
  background-color: rgba(0, 0, 0, 0.02);

  &:hover {
    background-color: rgba(0, 0, 0, 0.05);
  }

  &:focus {
    outline: none;
    box-shadow: 0 0 0 2px rgba(30, 58, 138, 0.2);
  }
}

/* 汉堡菜单样式 */
.hamburger-menu {
  width: 24px;
  height: 20px;
  position: relative;
  display: inline-block;

  span {
    display: block;
    position: absolute;
    height: 2px;
    width: 100%;
    background: linear-gradient(to right, #0f2c5c, #1e3a8a);
    border-radius: 4px;
    opacity: 1;
    left: 0;
    transform: rotate(0deg);
    transition: .25s ease-in-out;

    &:nth-child(1) {
      top: 0px;
    }

    &:nth-child(2) {
      top: 9px;
      width: 75%;
      right: 0;
      left: auto;
      background: #1e3a8a;
    }

    &:nth-child(3) {
      top: 18px;
    }
  }

  &.active {
    span {
      &:nth-child(1) {
        top: 9px;
        transform: rotate(135deg);
      }

      &:nth-child(2) {
        opacity: 0;
        width: 0;
      }

      &:nth-child(3) {
        top: 9px;
        transform: rotate(-135deg);
      }
    }
  }
}

.mobile-nav {
  display: none;
  background: linear-gradient(to bottom, rgba(255, 255, 255, 0.98), rgba(248, 248, 252, 0.98));
  padding: 25px;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
  position: fixed;
  top: 75px;
  left: 0;
  width: 100%;
  height: calc(100vh - 75px);
  z-index: 999;
  overflow-y: auto;
  overscroll-behavior: contain;

  ul {
    list-style: none;
    padding: 0;
    margin: 0;
  }

  .mobile-nav-item {
    margin-bottom: 15px;
    transform: translateY(20px);
    opacity: 0;
    animation: slideIn 0.4s forwards;

    @for $i from 1 through 6 {
      &:nth-child(#{$i}) {
        animation-delay: $i * 0.05s;
      }
    }

    a {
      font-family: 'Raleway', sans-serif;
      font-size: 18px;
      font-weight: 500;
      color: var(--text-color, #333);
      display: block;
      padding: 15px 0;
      text-decoration: none;
      border-bottom: 1px solid rgba(0, 0, 0, 0.05);
      transition: all 0.3s;

      &:hover,
      &.active {
        color: var(--primary-color, #1e3a8a);
        background: rgba(15, 44, 92, 0.05);
        padding-left: 10px;
        border-radius: 6px;
        border-bottom-color: transparent;
      }

      &.active {
        font-weight: 600;
      }
    }
  }
}

@keyframes slideIn {
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

// 移动导航过渡动画
.mobile-nav-fade-enter-active,
.mobile-nav-fade-leave-active {
  transition: opacity 0.4s ease, transform 0.4s ease;
}

.mobile-nav-fade-enter-from,
.mobile-nav-fade-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

// 平板适配
@media (max-width: 992px) {
  .header-wrapper {
    height: 70px;
  }

  .desktop-nav {
    .nav-item {
      margin-left: 25px;
    }
  }
}

// 移动端适配
@media (max-width: 768px) {
  .header-wrapper {
    height: 65px;
  }

  .desktop-nav {
    display: none;
  }

  .mobile-menu-toggle {
    display: flex;
  }

  .mobile-nav {
    display: block;
    top: 65px;
    height: calc(100vh - 65px);
  }

  .app-header {
    background-color: rgba(255, 255, 255, 0.98);
  }

  .sisyphus-icon {
    width: 48px;
    height: 40px;
  }
}

// 小屏手机适配
@media (max-width: 480px) {
  .logo h1 {
    font-size: 20px;
  }

  .mobile-nav-item a {
    padding: 12px 0;
    font-size: 16px;
  }

  .logo .logo-text {
    letter-spacing: 0.3px;
  }

  .header-wrapper {
    height: 60px;
  }

  .mobile-nav {
    top: 60px;
    height: calc(100vh - 60px);
    padding: 20px;
  }

  .sisyphus-icon {
    width: 42px;
    height: 36px;
  }
}

// 语言切换器样式
.header-actions {
  display: flex;
  align-items: center;
  margin-right: 20px;

  @media (max-width: 768px) {
    display: none;
  }
}

.mobile-nav-item.language-item {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid rgba(0, 0, 0, 0.1);
}

.login-btn {
  margin-right: 16px;
  font-weight: 500;
  transition: all 0.3s ease;

  &:hover {
    color: var(--primary-color);
    opacity: 0.9;
  }
}

.header-search {
  margin-right: 12px;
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
