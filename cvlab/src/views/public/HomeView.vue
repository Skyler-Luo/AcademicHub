<template>
    <div class="home-page">

        <!-- 动态装饰元素 -->
        <div class="dynamic-shapes">
            <!-- 脉动光晕层 -->
            <div class="pulse-layer pulse--primary"></div>
            <div class="pulse-layer pulse--secondary"></div>
            <div class="pulse-layer pulse--tertiary"></div>
            <div class="pulse-layer pulse--quaternary"></div>
            <div class="pulse-layer pulse--quinary"></div>
            <div class="pulse-layer pulse--senary"></div>
            <div class="pulse-layer pulse--septenary"></div>
        </div>

        <!-- 轮播图部分 -->
        <HeroCarousel :carousel-data="carouselData" :is-mobile="isMobile" />

        <!-- 实验室简介部分 -->
        <LabIntro :about-intro="aboutIntro" />

        <!-- 研究方向部分 -->
        <ResearchDirections :research-directions="researchDirections" />

        <!-- 最新动态部分 -->
        <LatestNews :lab-news="labNews" />

        <!-- 研究成果展示部分 -->
        <ResearchShowcase :research-projects="researchProjects" />

        <!-- 团队成员展示部分 -->
        <TeamMembers :team-members="teamMembers" />

    </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { getLatestNews, getHomeConfig, getPeopleList, getAbout } from '@/services/publicContent.js'
import { init3DHoverEffects } from '@/components/home/AnimationHelpers.js'
import initAllAnimations from '@/assets/js/animation'

// 导入组件
// 首页的“查看更多”链接直接复用按钮样式。
import 'element-plus/es/components/button/style/css'
import HeroCarousel from '@/components/home/HeroCarousel.vue'
import LabIntro from '@/components/home/LabIntro.vue'
import ResearchDirections from '@/components/home/ResearchDirections.vue'
import LatestNews from '@/components/home/LatestNews.vue'
import ResearchShowcase from '@/components/home/ResearchShowcase.vue'
import TeamMembers from '@/components/home/TeamMembers.vue'

// 检测是否为移动设备
const isMobile = ref(false)

// 首页所需数据从后端公开内容接口拉取；初始为空
const carouselData = ref([])
const researchDirections = ref([])
const researchProjects = ref([])
const teamMembers = ref([])
const labNews = ref([])
const aboutIntro = ref({})
let cleanup3DHoverEffects = () => { }
let animationsScheduled = false

// 更新设备类型
const updateDeviceType = () => {
    isMobile.value = window.innerWidth < 768
}

const scheduleAnimations = async () => {
    if (animationsScheduled) return
    animationsScheduled = true
    await nextTick()
    initAllAnimations()
    animationsScheduled = false
}

// 初始化设备类型检测和滚动监听
onMounted(() => {
    updateDeviceType()
    window.addEventListener('resize', updateDeviceType)

    Promise.all([
        getLatestNews({ pageSize: 4 }).catch(() => []),
        getHomeConfig().catch(() => null),
        getPeopleList({ featured: true, pageSize: 12 }).catch(() => []),
        getAbout().catch(() => null)
    ]).then(async ([news, homeCfg, people, about]) => {
        labNews.value = Array.isArray(news) ? news : []
        if (homeCfg) {
            carouselData.value = Array.isArray(homeCfg.slides) ? homeCfg.slides : []
            researchDirections.value = Array.isArray(homeCfg.directions) ? homeCfg.directions : []
            researchProjects.value = Array.isArray(homeCfg.featuredProjects) ? homeCfg.featuredProjects : []
        }
        teamMembers.value = Array.isArray(people) ? people : []
        if (about && about.intro) {
            aboutIntro.value = about.intro
        }
        await scheduleAnimations()
    })

    cleanup3DHoverEffects = init3DHoverEffects()
    scheduleAnimations()
})

onUnmounted(() => {
    window.removeEventListener('resize', updateDeviceType)
    cleanup3DHoverEffects()
})

watch([carouselData, researchDirections, researchProjects, teamMembers, labNews, aboutIntro], () => {
    scheduleAnimations()
}, { deep: true })
</script>

<style lang="scss" scoped>
.home-page {
    position: relative;
    overflow: hidden;
    background: #ffffff;


    // 动态光晕效果
    &::after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        pointer-events: none;
        z-index: 1;
        background:
            radial-gradient(circle 400px at 15% 25%, rgba(26, 86, 219, 0.15) 0%, transparent 60%),
            radial-gradient(circle 350px at 85% 75%, rgba(255, 153, 0, 0.12) 0%, transparent 60%),
            radial-gradient(circle 300px at 65% 15%, rgba(79, 70, 229, 0.08) 0%, transparent 70%),
            radial-gradient(circle 250px at 25% 85%, rgba(244, 114, 182, 0.1) 0%, transparent 70%);
        animation: gentleFloat 15s ease-in-out infinite alternate;
        mix-blend-mode: multiply;
    }
}

// 柔和浮动动画
@keyframes gentleFloat {
    0% {
        transform: translate(0, 0) scale(1);
        opacity: 0.8;
    }

    50% {
        transform: translate(-10px, -5px) scale(1.02);
        opacity: 0.6;
    }

    100% {
        transform: translate(5px, 3px) scale(0.98);
        opacity: 0.9;
    }
}

// 动态装饰形状
.dynamic-shapes {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: 1;
    overflow: hidden;
}


// 脉动光晕层
.pulse-layer {
    position: absolute;
    border-radius: 50%;
    z-index: 0;
    opacity: 0.6;
    filter: blur(40px);
    animation: contactPulse 12s infinite alternate;

    &.pulse--primary {
        background: radial-gradient(circle, rgba(26, 86, 219, 0.5) 0%, rgba(26, 86, 219, 0) 70%);
        width: 400px;
        height: 400px;
        right: -150px;
        top: -100px;
        animation-delay: 0s;
    }

    &.pulse--secondary {
        background: radial-gradient(circle, rgba(255, 153, 0, 0.45) 0%, rgba(255, 153, 0, 0) 65%);
        width: 350px;
        height: 350px;
        left: -120px;
        bottom: -80px;
        animation-delay: 2.5s;
    }

    &.pulse--tertiary {
        background: radial-gradient(circle, rgba(79, 70, 229, 0.4) 0%, rgba(79, 70, 229, 0) 75%);
        width: 280px;
        height: 280px;
        left: 10%;
        top: 15%;
        animation-delay: 1.2s;
    }

    &.pulse--quaternary {
        background: radial-gradient(circle, rgba(244, 114, 182, 0.35) 0%, rgba(244, 114, 182, 0) 60%);
        width: 260px;
        height: 260px;
        right: 5%;
        bottom: 25%;
        animation-delay: 3.8s;
    }

    &.pulse--quinary {
        background: radial-gradient(circle, rgba(16, 185, 129, 0.3) 0%, rgba(16, 185, 129, 0) 80%);
        width: 220px;
        height: 220px;
        left: 75%;
        top: 30%;
        animation-delay: 5.5s;
    }

    &.pulse--senary {
        background: radial-gradient(circle, rgba(168, 85, 247, 0.28) 0%, rgba(168, 85, 247, 0) 65%);
        width: 240px;
        height: 240px;
        left: 25%;
        bottom: 8%;
        animation-delay: 4.2s;
    }

    &.pulse--septenary {
        background: radial-gradient(circle, rgba(59, 130, 246, 0.25) 0%, rgba(59, 130, 246, 0) 70%);
        width: 200px;
        height: 200px;
        right: 35%;
        top: 60%;
        animation-delay: 6.8s;
    }
}

// 优化的脉动动画
@keyframes contactPulse {
    0% {
        transform: scale(0.9);
        opacity: 0.4;
    }

    50% {
        transform: scale(1.1);
        opacity: 0.8;
    }

    100% {
        transform: scale(0.95);
        opacity: 0.5;
    }
}
</style>
