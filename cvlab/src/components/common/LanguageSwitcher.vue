<template>
    <div class="language-switcher">
        <div class="lang-links">
            <a class="lang-link" :class="{ 'active': currentLang === 'zh' }" @click.prevent="changeLanguage('zh')"
                href="#">中文</a>
            <span class="lang-separator">|</span>
            <a class="lang-link" :class="{ 'active': currentLang === 'en' }" @click.prevent="changeLanguage('en')"
                href="#">English</a>
        </div>
    </div>
</template>

<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

const i18n = useI18n()
const currentLang = computed(() => i18n.locale.value)

const changeLanguage = (lang) => {
    // 更新 i18n 语言
    i18n.locale.value = lang
    // 持久化到 localStorage
    localStorage.setItem('locale', lang)
    // 更新 HTML lang 属性（用于 SEO 和无障碍）
    document.querySelector('html').setAttribute('lang', lang)
}
</script>

<style lang="scss" scoped>
.language-switcher {
    display: inline-flex;
    align-items: center;
}

.lang-links {
    display: flex;
    align-items: center;
    font-size: 14px;
}

.lang-link {
    color: var(--el-text-color-secondary);
    text-decoration: none;
    font-weight: 500;
    transition: all 0.2s ease;
    position: relative;
    padding: 2px 0;

    &:hover {
        color: var(--el-color-primary);
    }

    &.active {
        color: var(--el-color-primary);
        font-weight: 600;

        &::after {
            content: '';
            position: absolute;
            bottom: -2px;
            left: 0;
            width: 100%;
            height: 2px;
            background-color: var(--el-color-primary);
        }
    }
}

.lang-separator {
    margin: 0 8px;
    color: var(--el-border-color);
    font-weight: 300;
}
</style>