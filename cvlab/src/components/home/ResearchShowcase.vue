<template>
    <section class="research-showcase section">
        <div class="container">
            <h2 class="section-title animate-on-scroll">{{ t('home.showcase.title') }}</h2>
            <div class="research-projects">
                <el-row :gutter="30">
                    <el-col v-for="(project, index) in researchProjects" :key="project.id" :xs="24" :sm="24" :md="8">
                        <router-link :to="project.link || '/research'" class="project-card-link animate-on-scroll"
                            :class="`delay-${index * 100}`">
                            <div class="project-card hover-3d">
                                <div class="project-image">
                                    <img :src="project.image" :alt="project.title" loading="lazy">
                                </div>
                                <div class="project-content">
                                    <h3>{{ project.titleKey ? t(project.titleKey, {}) : project.title }}</h3>
                                    <p>{{ project.descriptionKey ? t(project.descriptionKey, {}) : project.description }}</p>
                                    <span class="project-date">{{ project.date || (project.startDate + (project.endDate ? (' - ' + project.endDate) : (' - ' + t('common.ongoing')))) }}</span>
                                </div>
                            </div>
                        </router-link>
                    </el-col>
                </el-row>
                <div class="view-more-container">
                    <router-link to="/research" class="el-button el-button--text">
                        {{ t('home.showcase.viewMore') }} <el-icon>
                            <ArrowRight />
                        </el-icon>
                    </router-link>
                </div>
            </div>
        </div>
    </section>
</template>

<script>
import { useI18n } from 'vue-i18n'
import { ArrowRight } from '@element-plus/icons-vue'

export default {
    components: {
        ArrowRight
    },
    props: {
        researchProjects: {
            type: Array,
            required: true
        }
    },
    setup() {
        // 获取i18n实例
        const { t } = useI18n()

        return {
            t
        }
    }
}
</script>

<style lang="scss" scoped>
.research-projects {
    margin-bottom: 30px;
}

.project-card {
    background-color: white;
    border-radius: var(--border-radius);
    overflow: hidden;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.05);
    margin-bottom: 0;
    transition: all 0.4s cubic-bezier(0.22, 1, 0.36, 1);
    height: 100%;
    position: relative;
    transform: perspective(1000px);
    transform-style: preserve-3d;
    will-change: transform;

    &::before {
        content: '';
        position: absolute;
        top: 0;
        left: -150%;
        width: 150%;
        height: 100%;
        background: linear-gradient(90deg,
                rgba(255, 255, 255, 0) 0%,
                rgba(255, 255, 255, 0.2) 50%,
                rgba(255, 255, 255, 0) 100%);
        transform: skewX(-25deg);
        z-index: 2;
        opacity: 0;
        transition: opacity 0.1s ease;
    }

    &:hover {
        transform: perspective(1000px) rotateX(2deg) rotateY(2deg) translateY(-10px);

        .project-image img {
            transform: scale(1.05);
        }

        &::before {
            animation: shine 0.8s forwards;
        }

        h3 {
            color: var(--primary-color);
        }
    }

    .project-image {
        height: 220px;
        overflow: hidden;
        position: relative;

        &::after {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: linear-gradient(to bottom,
                    rgba(0, 0, 0, 0) 0%,
                    rgba(0, 0, 0, 0.05) 50%,
                    rgba(0, 0, 0, 0.1) 100%);
            z-index: 1;
            opacity: 0;
            transition: opacity 0.4s ease;
        }

        img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            transition: transform 0.5s cubic-bezier(0.22, 1, 0.36, 1);
        }
    }

    .project-content {
        padding: 25px;
        position: relative;

        h3 {
            font-size: 20px;
            font-weight: 600;
            margin-bottom: 15px;
            color: var(--text-color);
            transition: color 0.4s ease;
        }

        p {
            margin-bottom: 20px;
            font-size: 15px;
            line-height: 1.7;
            color: var(--info-color);
        }

        .project-date {
            font-size: 14px;
            color: var(--primary-color);
            font-weight: 500;
            display: flex;
            align-items: center;

            &:before {
                content: '';
                display: inline-block;
                width: 4px;
                height: 4px;
                background-color: var(--accent-color);
                border-radius: 50%;
                margin-right: 8px;
                transition: transform 0.3s ease;
            }
        }
    }
}

.project-card-link {
    text-decoration: none;
    color: inherit;
    height: 100%;
    display: block;
}

.view-more-container {
    display: flex;
    justify-content: center;
    margin-top: 10px;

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

// 修改shine动画，使其更自然
@keyframes shine {
    0% {
        transform: translateX(-100%) rotate(20deg);
        opacity: 0;
    }

    20% {
        opacity: 0.5;
    }

    100% {
        transform: translateX(100%) rotate(20deg);
        opacity: 0;
    }
}

@media (max-width: 768px) {
    .project-card .project-image {
        height: 180px;
    }
}
</style>
