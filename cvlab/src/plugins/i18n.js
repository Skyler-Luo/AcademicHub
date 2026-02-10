import { createI18n } from 'vue-i18n'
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

export default i18n 