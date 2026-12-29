import { computed } from 'vue'
import { createI18n } from 'vue-i18n'
import { localeContextKey } from 'element-plus'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import english from 'element-plus/es/locale/lang/en'
import zh from '@/locales/zh'
import en from '@/locales/en'

// 从 localStorage 读取保存的语言设置，默认为中文
const savedLocale = localStorage.getItem('locale') || 'zh'

const i18n = createI18n({
    legacy: false, // 使用Composition API模式
    locale: savedLocale, // 从 localStorage 恢复语言设置
    fallbackLocale: 'zh', // 回退语言
    messages: {
        zh,
        en
    }
})

// 初始化时设置 HTML lang 属性
document.querySelector('html').setAttribute('lang', savedLocale)

// 让日期面板、分页和确认框跟随站点语言切换。
export function installI18n(app) {
    app.use(i18n)
    app.provide(localeContextKey, computed(() => i18n.global.locale.value === 'en' ? english : zhCn))
}

export default i18n 