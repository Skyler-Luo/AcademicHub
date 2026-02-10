import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import i18n from './plugins/i18n'
import { createPinia } from 'pinia'
// 导入动画效果
import initAllAnimations from './assets/js/animation'
// 导入兼容样式
import './assets/styles/tailwind-compat.css'
// 导入Montserrat字体
import '@fontsource/montserrat/400.css'
import '@fontsource/montserrat/500.css'
import '@fontsource/montserrat/600.css'
import '@fontsource/montserrat/700.css'
import '@fontsource/cinzel'
import '@fontsource/cinzel/500.css'
import '@fontsource/cinzel/700.css'
import '@fontsource/dancing-script'
import '@fontsource/dancing-script/500.css'
import '@fontsource/dancing-script/700.css'
import '@fontsource/great-vibes'
import '@fontsource/playfair-display'
import '@fontsource/playfair-display/500.css'
import '@fontsource/playfair-display/700.css'
import '@fontsource/raleway/400.css'
import '@fontsource/raleway/500.css'
import '@fontsource/raleway/600.css'
import '@fontsource/raleway/700.css'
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

// 全局注册Element Plus图标
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
    app.component(key, component)
}

// 将全局属性添加到应用实例
app.config.globalProperties.$t = i18n.global.t

// 使用插件
app.use(router)
app.use(ElementPlus)
app.use(i18n)
app.use(pinia) // 使用 Pinia

// 挂载应用
app.mount('#app')

// 在Vue应用挂载后初始化动画效果
router.afterEach(() => {
    // 在每次路由变化后初始化动画，确保新页面上的元素也能应用动画效果
    setTimeout(() => {
        initAllAnimations()
    }, 100)
})

// 初始化首次加载的动画
window.addEventListener('DOMContentLoaded', () => {
    initAllAnimations()
})
