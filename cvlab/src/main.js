import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import 'element-plus/es/components/base/style/css'
// 下拉菜单和选择器以不同顺序依赖滚动条和弹层，共用同一份滚动条基础样式。
import 'element-plus/es/components/scrollbar/style/css'
import 'element-plus/es/components/message/style/css'
import { createPinia } from 'pinia'
// 导入动画效果
import initAllAnimations from './assets/js/animation'
// 导入兼容样式
import './assets/styles/tailwind-compat.css'
import '@fontsource/raleway/latin-400.css'
import '@fontsource/raleway/latin-500.css'
import '@fontsource/raleway/latin-600.css'
import '@fontsource/raleway/latin-700.css'
import '@/assets/styles/global.scss'

// 添加ResizeObserver和Script error错误处理
const setupErrorHandlers = () => {
    window.addEventListener('error', (e) => {
        // 屏蔽常见的、不影响功能的扰人错误
        if (e.message === 'ResizeObserver loop completed with undelivered notifications.' ||
            e.message === 'ResizeObserver loop limit exceeded' ||
            e.message === 'Script error.') {
            e.stopImmediatePropagation();
            return;
        }
    });

    window.addEventListener('unhandledrejection', (e) => {
        if (e.reason && (
            e.reason.message === 'ResizeObserver loop completed with undelivered notifications.' ||
            e.reason.message === 'ResizeObserver loop limit exceeded' ||
            e.reason.message === 'Script error.'
        )) {
            e.stopImmediatePropagation();
            return;
        }
    });
};
setupErrorHandlers();

// 创建Pinia实例
const pinia = createPinia()

// 创建Vue实例
const app = createApp(App)

app.use(pinia)
app.use(router)

// 与首个路由并行加载国际化资源，挂载前完成插件注册。
import(/* webpackChunkName: "layout" */ './plugins/i18n').then(({ installI18n }) => {
    installI18n(app)
    app.mount('#app')
    initAllAnimations()
})

// 在Vue应用挂载后初始化动画效果
router.afterEach(() => {
    // 在每次路由变化后初始化动画，确保新页面上的元素也能应用动画效果
    setTimeout(() => {
        initAllAnimations()
    }, 100)
})
