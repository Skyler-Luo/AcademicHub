<template>
    <section class="lab-intro section">
        <div class="container">
            <h2 class="section-title animate-on-scroll">{{ t('home.about.title') }}</h2>
            <div class="intro-content">
                <div class="intro-image animate-on-scroll hover-3d">
                    <img v-if="aboutIntro && aboutIntro.image" :src="aboutIntro.image"
                        :alt="aboutIntro?.title || '实验室照片'" loading="lazy">
                </div>
                <div class="intro-text animate-on-scroll delay-200">
                    <h3 v-if="aboutIntro && aboutIntro.title">{{ aboutIntro.title }}</h3>
                    <p v-if="normalizedParagraphs" class="intro-paragraphs">{{ normalizedParagraphs }}</p>
                    <template v-else>
                        <p class="placeholder">{{ t('common.comingSoon') }}</p>
                    </template>
                    <div class="view-more-container">
                        <router-link to="/about" class="el-button el-button--text">
                            {{ t('home.about.more') }} >
                        </router-link>
                    </div>
                </div>
            </div>
        </div>
    </section>
</template>

<script>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

export default {
    props: {
        aboutIntro: {
            type: Object,
            default: () => ({})
        }
    },
    setup(props) {
        // 获取i18n实例
        const { t } = useI18n()

        return {
            normalizedParagraphs: computed(() => {
                const value = props.aboutIntro?.paragraphs
                if (Array.isArray(value)) {
                    return value.filter(Boolean).join('\n')
                }
                return value || ''
            }),
            t
        }
    }
}
</script>

<style lang="scss" scoped>
// 实验室简介样式
.lab-intro {
    position: relative;
}

.intro-content {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 40px;
    align-items: center;

    .intro-image {
        position: relative;

        // 添加装饰元素
        &::before,
        &::after {
            content: '';
            position: absolute;
            border-radius: var(--border-radius);
            z-index: -1;
            transition: all 0.6s ease-in-out;
        }

        &::before {
            width: 100%;
            height: 100%;
            bottom: -12px;
            right: -12px;
            background: linear-gradient(135deg, var(--primary-color) 0%, var(--secondary-color) 100%);
            opacity: 0.2;
        }

        &::after {
            width: 70%;
            height: 70%;
            top: -12px;
            left: -12px;
            background: linear-gradient(135deg, var(--accent-color) 0%, #ff6a00 100%);
            opacity: 0.15;
        }

        &:hover {

            &::before,
            &::after {
                transform: translateY(-5px);
            }
        }

        img {
            width: 100%;
            border-radius: var(--border-radius);
            box-shadow: var(--box-shadow);
            transition: transform 0.5s cubic-bezier(0.22, 1, 0.36, 1);
            position: relative;
            z-index: 1;

            &:hover {
                transform: scale(1.02) translateY(-5px);
            }
        }
    }

    .intro-text {
        h3 {
            font-size: clamp(1.5rem, 3vw, 28px);
            margin-bottom: 20px;
            color: var(--primary-color);
            position: relative;
            padding-bottom: 15px;

            &::after {
                content: '';
                position: absolute;
                bottom: 0;
                left: 0;
                width: 60px;
                height: 3px;
                background: linear-gradient(90deg, var(--primary-color), var(--accent-color));
                border-radius: 3px;
                transition: width 0.4s ease;
            }

            &:hover::after {
                width: 100px;
            }
        }

        p {
            margin-bottom: 15px;
            font-size: 16px;
            line-height: 1.8;
            position: relative;
            transition: all 0.3s ease;

            &:hover {
                transform: translateX(5px);
            }

            &.placeholder {
                text-align: center;
                color: var(--text-color-secondary);
                font-style: italic;
                margin: 30px 0;
            }
        }

        .intro-paragraphs {
            white-space: pre-line;
        }

        .view-more-container {
            display: flex;
            justify-content: center;
            margin-top: 0;

            .el-button {
                font-weight: 600;
                transition: all 0.3s ease;
                position: relative;
                overflow: hidden;

                &::before {
                    content: '';
                    position: absolute;
                    top: 0;
                    left: -100%;
                    width: 100%;
                    height: 100%;
                    background: linear-gradient(90deg,
                            rgba(255, 255, 255, 0) 0%,
                            rgba(255, 255, 255, 0.2) 50%,
                            rgba(255, 255, 255, 0) 100%);
                    transition: all 0.5s ease;
                }

                &:hover::before {
                    left: 100%;
                }
            }
        }
    }
}

// 响应式设计
@media (max-width: 992px) {
    .intro-content {
        grid-template-columns: 1fr;
        gap: 30px;
    }
}
</style>
