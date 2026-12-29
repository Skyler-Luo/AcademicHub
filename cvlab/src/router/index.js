import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/store/auth'

/**
 * 路由配置
 * - 公开页面：无需登录即可访问
 * - 内部社区页面：需要登录才能访问（/community 开头的路由）
 */
const routes = [
  // ==================== 公开页面路由 ====================
  {
    path: '/',
    name: 'home',
    component: () => import(/* webpackChunkName: "home" */ '../views/public/HomeView.vue'),
    meta: { title: '首页' }
  },
  {
    path: '/login',
    name: 'login',
    component: () => import(/* webpackChunkName: "login" */ '../views/public/LoginView.vue'),
    meta: { title: '登录' }
  },
  {
    path: '/reset-password',
    name: 'resetPassword',
    component: () => import(/* webpackChunkName: "login" */ '../views/public/LoginView.vue'),
    meta: { title: '找回密码' }
  },
  {
    path: '/register',
    name: 'register',
    component: () => import(/* webpackChunkName: "register" */ '../views/public/RegisterView.vue'),
    meta: { title: '注册' }
  },
  {
    path: '/about',
    name: 'about',
    component: () => import(/* webpackChunkName: "about" */ '../views/public/AboutView.vue'),
    meta: { title: '关于我们' }
  },
  {
    path: '/team',
    name: 'team',
    component: () => import(/* webpackChunkName: "team" */ '../views/public/TeamView.vue'),
    meta: { title: '团队成员' }
  },
  {
    path: '/research',
    name: 'research',
    component: () => import(/* webpackChunkName: "research" */ '../views/public/ResearchView.vue'),
    meta: { title: '研究方向' }
  },
  {
    path: '/news',
    name: 'news',
    component: () => import(/* webpackChunkName: "news" */ '../views/public/NewsView.vue'),
    meta: { title: '新闻动态' }
  },

  // ==================== 内部社区路由 ====================
  {
    path: '/community',
    name: 'community',
    component: () => import(/* webpackChunkName: "community" */ '../views/internal/CommunityView.vue'),
    meta: { title: '社区首页', requiresAuth: true }
  },

  // ---------- 文章模块 ----------
  {
    path: '/community/articles',
    name: 'articles',
    component: () => import(/* webpackChunkName: "articles" */ '../views/internal/ArticlesView.vue'),
    meta: { title: '文章列表', requiresAuth: true }
  },
  {
    path: '/community/articles/create',
    name: 'createArticle',
    component: () => import(/* webpackChunkName: "articleEditor" */ '../views/internal/ArticleEditorView.vue'),
    meta: { title: '创建文章', requiresAuth: true }
  },
  {
    path: '/community/articles/edit/:id',
    name: 'editArticle',
    component: () => import(/* webpackChunkName: "articleEditor" */ '../views/internal/ArticleEditorView.vue'),
    props: true,
    meta: { title: '编辑文章', requiresAuth: true }
  },
  {
    path: '/community/articles/:id',
    name: 'articleDetail',
    component: () => import(/* webpackChunkName: "articleDetail" */ '../views/internal/ArticleDetailView.vue'),
    props: true,
    meta: { title: '文章详情', requiresAuth: true }
  },

  // ---------- 资源模块 ----------
  {
    path: '/community/resources',
    name: 'resources',
    component: () => import(/* webpackChunkName: "resources" */ '../views/internal/ResourcesView.vue'),
    meta: { title: '资源共享', requiresAuth: true }
  },

  // ---------- 日程模块 ----------
  {
    path: '/community/calendar',
    name: 'calendar',
    component: () => import(/* webpackChunkName: "calendar" */ '../views/internal/CalendarView.vue'),
    meta: { title: '日程管理', requiresAuth: true }
  },

  // ---------- 搜索模块 ----------
  {
    path: '/community/search',
    name: 'searchResults',
    component: () => import(/* webpackChunkName: "searchResults" */ '../views/internal/SearchResultsView.vue'),
    meta: { title: '搜索结果', requiresAuth: true }
  },

  // ---------- 数据分析模块 ----------
  {
    path: '/community/analytics',
    name: 'analytics',
    component: () => import(/* webpackChunkName: "analytics" */ '../views/internal/AnalyticsView.vue'),
    meta: { title: '数据分析', requiresAuth: true }
  },

  // ==================== 个人中心路由 ====================
  {
    path: '/community/profile',
    name: 'profile',
    component: () => import(/* webpackChunkName: "profile" */ '../views/internal/ProfileView.vue'),
    meta: { title: '个人中心', requiresAuth: true }
  },
  {
    path: '/community/profile/articles',
    name: 'myArticles',
    component: () => import(/* webpackChunkName: "myArticles" */ '../views/internal/MyArticlesView.vue'),
    meta: { title: '我的文章', requiresAuth: true }
  },
  {
    path: '/community/profile/favorites',
    name: 'myFavorites',
    component: () => import(/* webpackChunkName: "myFavorites" */ '../views/internal/MyFavoritesView.vue'),
    meta: { title: '我的收藏', requiresAuth: true }
  },
  {
    path: '/community/profile/notifications',
    name: 'notifications',
    component: () => import(/* webpackChunkName: "notifications" */ '../views/internal/NotificationsView.vue'),
    meta: { title: '通知中心', requiresAuth: true }
  },
  {
    path: '/community/profile/security',
    name: 'security',
    component: () => import(/* webpackChunkName: "security" */ '../views/internal/SecurityView.vue'),
    meta: { title: '账户安全', requiresAuth: true }
  },

  // ==================== 重定向路由 ====================
  // 通知中心快捷路径重定向
  {
    path: '/community/notifications',
    redirect: '/community/profile/notifications'
  },

  // ==================== 404 页面 ====================
  {
    path: '/:pathMatch(.*)*',
    name: 'notFound',
    component: () => import(/* webpackChunkName: "notFound" */ '../views/public/NotFoundView.vue'),
    meta: { title: '页面未找到' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) {
      return savedPosition
    } else {
      return { top: 0 }
    }
  }
})

/**
 * 全局前置守卫
 * - 检查路由是否需要认证
 * - 验证用户登录状态
 * - 设置页面标题
 */
router.beforeEach(async (to, from, next) => {
  // 设置页面标题
  const baseTitle = 'CVLab'
  document.title = to.meta.title ? `${to.meta.title} - ${baseTitle}` : baseTitle

  // 检查路由是否需要认证（优先使用 meta.requiresAuth，兼容旧的路径判断）
  const requiresAuth = to.meta.requiresAuth || to.path.startsWith('/community')
  const authStore = useAuthStore()

  const guestOnly = to.name === 'login' || to.name === 'register'
  if ((requiresAuth || guestOnly) && !authStore.isAuthenticated) {
    await authStore.checkAuth()
  }
  if (requiresAuth && !authStore.isAuthenticated) {
    next({ name: 'login', query: { redirect: to.fullPath } })
  } else if (guestOnly && authStore.isAuthenticated) {
    next({ name: 'community' })
  } else {
    next()
  }
})

export default router
