<template>
    <div class="about-page">
        <!-- 页面头部 -->
        <section class="page-header">
            <div class="container">
                <div class="header-content">
                    <h1 class="page-title animate-on-scroll">{{ t('about.header.title') }}</h1>
                    <p class="page-description animate-on-scroll delay-100">{{ t('about.header.description') }}</p>
                </div>
            </div>
            <!-- 添加装饰元素 -->
            <div class="decoration-circle" style="top: 20%; left: 5%; width: 300px; height: 300px;"></div>
            <div class="decoration-circle" style="bottom: 10%; right: 5%; width: 250px; height: 250px;"></div>
        </section>

        <!-- 实验室介绍部分 -->
        <section class="lab-intro section">
            <div class="container">
                <div class="intro-content">
                    <div class="intro-text animate-on-scroll">
                        <h2>{{ introTitle }}</h2>
                        <p v-if="introParagraphs" class="intro-paragraphs">{{ introParagraphs }}</p>
                    </div>
                    <div class="intro-image animate-on-scroll delay-200 hover-3d">
                        <img v-if="introImage" :src="introImage" :alt="t('about.intro.title')" loading="lazy">
                    </div>
                </div>
            </div>
        </section>

        <!-- 历史与发展部分 -->
        <section class="lab-history section with-background">
            <!-- 添加背景图案 -->
            <div class="bg-pattern"></div>
            <div class="container">
                <h2 class="section-title animate-on-scroll">{{ t('about.history.title') }}</h2>
                <div class="timeline animate-on-scroll delay-100">
                    <div v-for="(milestone, index) in historyMilestones" :key="index" class="timeline-item">
                        <div class="timeline-badge" :class="{ 'has-month': milestone?.month }">{{
                            formatMilestoneDate(milestone) }}</div>
                        <div class="timeline-content hover-3d">
                            <h3>{{ t(milestone.titleKey || '', {}) || milestone.title }}</h3>
                            <p>{{ t(milestone.descriptionKey || '', {}) || milestone.description }}</p>
                            <div class="timeline-image" v-if="milestone.image">
                                <img :src="milestone.image" :alt="milestone.title" loading="lazy">
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </section>

        <!-- 使命与愿景部分 -->
        <section class="mission-vision section">
            <div class="container">
                <div class="mission-vision-content">
                    <div class="mission animate-on-scroll hover-3d">
                        <div class="card-icon">
                            <el-icon :size="50">
                                <Aim />
                            </el-icon>
                        </div>
                        <h2>{{ t('about.mission.title') }}</h2>
                        <p>{{ t('about.mission.description') }}</p>
                    </div>
                    <div class="vision animate-on-scroll hover-3d delay-200">
                        <div class="card-icon">
                            <el-icon :size="50">
                                <Compass />
                            </el-icon>
                        </div>
                        <h2>{{ t('about.vision.title') }}</h2>
                        <p>{{ t('about.vision.description') }}</p>
                    </div>
                </div>
            </div>
        </section>

        <!-- 研究设施部分 -->
        <section class="facilities section with-background">
            <div class="container">
                <h2 class="section-title animate-on-scroll">{{ t('about.facilities.title') }}</h2>
                <p class="section-description animate-on-scroll delay-100">{{ t('about.facilities.description') }}</p>

                <el-row :gutter="30" justify="center" class="facilities-grid">
                    <el-col v-for="(facility, index) in facilities" :key="index" :xs="24" :sm="12" :md="8">
                        <div class="facility-card animate-on-scroll hover-3d" :class="`delay-${index * 100}`">
                            <div class="facility-image">
                                <img :src="facility.image" :alt="facility.title" loading="lazy">
                            </div>
                            <div class="facility-content">
                                <h3>{{ t(facility.titleKey || '', {}) || facility.title }}</h3>
                                <p>{{ t(facility.descriptionKey || '', {}) || facility.description }}</p>
                            </div>
                        </div>
                    </el-col>
                </el-row>
            </div>
        </section>

    </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { useI18n } from 'vue-i18n'
import { Aim, Compass } from '@element-plus/icons-vue'
import { getAbout } from '@/services/publicContent.js'
import initAllAnimations from '@/assets/js/animation'

const { t, tm } = useI18n()

// 历史里程碑数据
const historyMilestones = ref([])

// 研究设施数据
const facilities = ref([])

const normalizeParagraphs = (value) => {
    if (Array.isArray(value)) {
        return value.filter(Boolean).join('\n')
    }
    return value || ''
}

const introTitle = ref(t('about.intro.title'))
const introParagraphs = ref(normalizeParagraphs(tm('about.intro.paragraphs')))
const introImage = ref(t('about.intro.image') || '')

const formatMilestoneDate = (milestone) => {
    const year = milestone?.year || ''
    const month = milestone?.month || ''
    if (month) {
        const normalizedMonth = String(month).padStart(2, '0')
        return year ? `${year}.${normalizedMonth}` : normalizedMonth
    }
    return year
}

onMounted(() => {
    getAbout().then(async data => {
        if (data) {
            historyMilestones.value = Array.isArray(data.milestones) ? data.milestones : []
            facilities.value = Array.isArray(data.facilities) ? data.facilities : []
            if (data.intro) {
                introTitle.value = data.intro.title || introTitle.value
                introParagraphs.value = normalizeParagraphs(data.intro.paragraphs)
                introImage.value = data.intro.image || ''
            }
        }
        await nextTick()
        initAllAnimations()
    }).catch(() => { })
})
</script>

<style lang="scss" scoped>
.about-page {
    position: relative;
    overflow: hidden;
}

.page-header {
    position: relative;
    background: linear-gradient(135deg, #1a56db 0%, #4f46e5 100%);
    color: white;
    padding: 90px 0 50px;
    text-align: center;
    overflow: hidden;
    z-index: 1;
}

.decoration-circle {
    position: absolute;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.1);
    z-index: -1;
}

.header-content {
    position: relative;
    z-index: 2;
    max-width: 800px;
    margin: 0 auto;
}

.page-title {
    font-size: 3rem;
    margin-bottom: 1rem;
}

.page-description {
    font-size: 1.2rem;
    opacity: 0.9;
    max-width: 600px;
    margin: 0 auto;
}

.section {
    padding: 44px 0;
    position: relative;
}

.with-background {
    background-color: #ffffff;
}

.section-title {
    text-align: center;
    margin-bottom: 1.5rem;
    font-size: 2.2rem;
    color: #1a56db;
}

.section-description {
    text-align: center;
    max-width: 700px;
    margin: 0 auto 1.5rem;
    color: #4b5563;
}

.container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 20px;
}

// 实验室介绍样式
.intro-content {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 20px;
}

.intro-text {
    flex: 1;
    min-width: 300px;

    h2 {
        color: #1a56db;
        margin-bottom: 1.5rem;
        font-size: 2rem;
        text-align: center;
    }

    p {
        margin-bottom: 1.5rem;
        color: #4b5563;
        line-height: 1.6;
    }

    .intro-paragraphs {
        white-space: pre-line;
    }
}

.intro-image {
    flex: 1;
    min-width: 300px;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);

    img {
        width: 100%;
        height: auto;
        display: block;
        transition: transform 0.3s ease;
    }
}

// 历史里程碑样式
.bg-pattern {
    display: none;
}

.timeline {
    position: relative;
    max-width: 800px;
    margin: 0 auto;
    padding: 20px 0;

    &::before {
        content: '';
        position: absolute;
        top: 0;
        left: 50%;
        width: 4px;
        height: 100%;
        background: #1a56db;
        transform: translateX(-50%);
    }
}

.timeline-item {
    position: relative;
    margin-bottom: 24px;

    &:nth-child(odd) .timeline-content {
        margin-left: auto;
        border-radius: 20px 0 20px 20px;
    }

    &:nth-child(even) .timeline-content {
        margin-right: auto;
        border-radius: 0 20px 20px 20px;
    }
}

.timeline-badge {
    position: absolute;
    top: 0;
    left: 50%;
    transform: translateX(-50%);
    width: 60px;
    height: 60px;
    border-radius: 50%;
    background: #1a56db;
    color: white;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: bold;
    z-index: 1;
    box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
}

.timeline-badge.has-month {
    font-size: 0.85rem;
    letter-spacing: 0.02em;
}

.timeline-content {
    width: calc(50% - 50px);
    padding: 20px;
    background: white;
    border-radius: 10px;
    box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);

    h3 {
        color: #1a56db;
        margin-bottom: 10px;
    }

    p {
        color: #4b5563;
        margin-bottom: 15px;
    }

    .timeline-image {
        border-radius: 8px;
        overflow: hidden;
        margin-top: 15px;

        img {
            width: 100%;
            height: auto;
            display: block;
        }
    }
}

// 使命与愿景样式
.mission-vision-content {
    display: flex;
    flex-wrap: wrap;
    gap: 20px;
    justify-content: center;
}

.mission,
.vision {
    flex: 1;
    min-width: 300px;
    background: white;
    padding: 40px;
    border-radius: 12px;
    box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1);
    text-align: center;

    h2 {
        color: #1a56db;
        margin: 20px 0;
    }

    p {
        color: #4b5563;
        line-height: 1.6;
    }
}

.card-icon {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    background: rgba(26, 86, 219, 0.1);
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto;
    color: #1a56db;
}

// 研究设施样式
.facilities-grid {
    margin-top: 16px;
}

.facility-card {
    background: white;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
    margin-bottom: 16px;
    height: 100%;
}

.facility-image {
    width: 100%;
    height: 200px;
    overflow: hidden;

    img {
        width: 100%;
        height: 100%;
        object-fit: cover;
        transition: transform 0.3s ease;
    }
}

.facility-content {
    padding: 20px;

    h3 {
        color: #1a56db;
        margin-bottom: 10px;
    }

    p {
        color: #4b5563;
    }
}

// 联系部分样式
.contact-section {
    padding: 36px 0;
}

.contact-card {
    background: linear-gradient(135deg, #1a56db 0%, #4f46e5 100%);
    border-radius: 12px;
    padding: 40px 28px;
    text-align: center;
    color: white;

    h2 {
        font-size: 2rem;
        margin-bottom: 1rem;
    }

    p {
        margin-bottom: 2rem;
        max-width: 600px;
        margin-left: auto;
        margin-right: auto;
    }
}

// 动画和悬停效果
.animate-on-scroll {
    opacity: 0;
    transform: translateY(30px);
    transition: opacity 0.6s ease, transform 0.6s ease;

    &.visible {
        opacity: 1;
        transform: translateY(0);
    }
}

.delay-100 {
    transition-delay: 0.1s;
}

.delay-200 {
    transition-delay: 0.2s;
}

.hover-3d {
    transition: transform 0.3s ease;

    &:hover {
        transform: translateY(-5px);
    }
}

// 响应式调整
@media (max-width: 768px) {
    .page-title {
        font-size: 2.2rem;
    }

    .timeline::before {
        left: 20px;
    }

    .timeline-badge {
        left: 20px;
    }

    .timeline-content {
        width: calc(100% - 70px);
        margin-left: 70px !important;
        border-radius: 10px !important;
    }

    .mission-vision-content {
        flex-direction: column;
    }
}
</style>
