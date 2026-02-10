<template>
    <section class="hero-carousel">

        <el-carousel :interval="5000" :type="isMobile ? '' : 'card'" :height="isMobile ? '250px' : '450px'"
            indicator-position="outside" arrow="hover" :autoplay="true">
            <el-carousel-item v-for="(item, index) in carouselData" :key="item.id">
                <div class="carousel-item" :style="{ backgroundImage: `url(${item.image})` }"
                    :class="{ 'active-item': index === activeIndex }">
                    <div class="carousel-content">
                        <span class="slide-number">0{{ index + 1 }}</span>
                        <h2>{{ item.titleKey ? t(item.titleKey, item.titleParams) : item.title }}</h2>
                        <p>{{ item.descriptionKey ? t(item.descriptionKey, item.descriptionParams) : item.description }}</p>
                    </div>
                </div>
            </el-carousel-item>
        </el-carousel>
    </section>
</template>

<script>
import { useI18n } from 'vue-i18n'
import { ref } from 'vue'

export default {
    props: {
        carouselData: {
            type: Array,
            required: true
        },
        isMobile: {
            type: Boolean,
            required: true
        }
    },
    setup() {
        // 获取i18n实例
        const { t } = useI18n()

        // 追踪当前活动的轮播项索引
        const activeIndex = ref(0)

        // 轮播切换处理函数
        const handleCarouselChange = (index) => {
            activeIndex.value = index
        }

        return {
            t,
            activeIndex,
            handleCarouselChange
        }
    }
}
</script>

<style lang="scss" scoped>
// 轮播图样式
.hero-carousel {
    margin-bottom: 40px;
    background-color: var(--white-bg);
    position: relative;
    max-width: 92%;
    margin-left: auto;
    margin-right: auto;
    border-radius: var(--border-radius);
    overflow: hidden;

    &::before,
    &::after {
        content: '';
        position: absolute;
        height: 300px;
        width: 300px;
        border-radius: 50%;
        filter: blur(60px);
        z-index: -1;
        animation: pulse 8s infinite alternate;
    }

    &::before {
        background: radial-gradient(circle, rgba(79, 70, 229, 0.25) 0%, rgba(79, 70, 229, 0) 70%);
        top: -100px;
        right: -100px;
        animation-delay: 0s;
    }

    &::after {
        background: radial-gradient(circle, rgba(255, 153, 0, 0.25) 0%, rgba(255, 153, 0, 0) 70%);
        bottom: -100px;
        left: -100px;
        animation-delay: 2s;
    }


    // 自定义ElementUI轮播图样式
    :deep(.el-carousel__indicators) {
        margin-bottom: -5px;

        .el-carousel__button {
            width: 30px;
            border-radius: 4px;
            height: 4px;
            background-color: rgba(255, 255, 255, 0.4);
            transition: all 0.3s ease;

            &:hover {
                background-color: var(--primary-color);
            }
        }

        .el-carousel__indicator.is-active .el-carousel__button {
            background-color: var(--primary-color);
            width: 50px;
        }
    }

    :deep(.el-carousel__arrow) {
        background-color: rgba(0, 0, 0, 0.3);
        border-radius: 50%;
        width: 40px;
        height: 40px;
        transition: all 0.3s ease;

        &:hover {
            background-color: var(--primary-color);
            transform: scale(1.1);
        }
    }

    .carousel-item {
        height: 100%;
        background-size: cover;
        background-position: center;
        border-radius: var(--border-radius);
        display: flex;
        align-items: center;
        position: relative;
        overflow: hidden;
        transition: all 0.5s ease-in-out;
        box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);

        &:before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: linear-gradient(135deg, rgba(0, 0, 0, 0.85), rgba(0, 0, 0, 0.3), rgba(0, 0, 0, 0.4));
            border-radius: var(--border-radius);
        }

        &:after {
            content: '';
            position: absolute;
            top: -150%;
            left: -50%;
            width: 200%;
            height: 200%;
            opacity: 0.1;
            transform: rotate(30deg);
            background: linear-gradient(to right, rgba(255, 255, 255, 0) 0%, rgba(255, 255, 255, 0.3) 50%, rgba(255, 255, 255, 0) 100%);
            animation: shine 8s infinite;
        }

        &.active-item {
            transform: scale(1.02);
        }
    }

    .carousel-content {
        color: white;
        max-width: 550px;
        margin-left: 50px;
        position: relative;
        z-index: 2;
        padding: 0 20px;
        perspective: 1000px;

        .slide-number {
            display: inline-block;
            font-size: 1.5rem;
            font-weight: 300;
            opacity: 0.6;
            margin-bottom: 10px;
            letter-spacing: 2px;
            text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
            animation: fadeInLeft 1s ease-out;
            position: relative;

            &::after {
                content: '';
                position: absolute;
                bottom: -5px;
                left: 0;
                width: 100%;
                height: 2px;
                background: linear-gradient(90deg, var(--primary-color), transparent);
                transform-origin: left;
                animation: expandWidth 1s ease-out forwards;
            }
        }

        h2 {
            font-size: clamp(1.3rem, 3.5vw, 2.4rem);
            margin-bottom: 12px;
            font-weight: bold;
            line-height: 1.2;
            text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
            animation: fadeInUp 1s ease-out;
            transform: translateZ(50px);
            color: white;
        }

        p {
            font-size: clamp(0.9rem, 1.8vw, 1.1rem);
            margin-bottom: 0;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
            text-shadow: 0 1px 3px rgba(0, 0, 0, 0.3);
            animation: fadeInUp 1s 0.2s ease-out both;
            transform: translateZ(30px);
            opacity: 0.9;
            font-weight: 300;
            letter-spacing: 0.3px;
        }
    }
}

// 定义动画
@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(30px);
    }

    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes fadeInLeft {
    from {
        opacity: 0;
        transform: translateX(-30px);
    }

    to {
        opacity: 0.6;
        transform: translateX(0);
    }
}

@keyframes expandWidth {
    from {
        transform: scaleX(0);
    }

    to {
        transform: scaleX(1);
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

// 添加脉动动画
@keyframes pulse {
    0% {
        opacity: 0.2;
        transform: scale(0.95);
    }

    100% {
        opacity: 0.4;
        transform: scale(1.05);
    }
}

// 添加漂浮动画
@keyframes float {
    0% {
        transform: translateY(0) translateX(0);
    }

    50% {
        transform: translateY(-10px) translateX(5px);
    }

    100% {
        transform: translateY(0) translateX(0);
    }
}

@media (max-width: 768px) {
    .carousel-content {
        margin-left: 0;
        text-align: center;
        padding: 0 15px;
        max-width: 90%;
        margin: 0 auto;

        .slide-number {
            font-size: 1.2rem;

            &::after {
                left: 50%;
                transform: translateX(-50%) scaleX(0);
                animation: expandWidthCentered 1s ease-out forwards;
            }
        }

        .carousel-btn {
            padding: 8px 18px;
        }
    }

    :deep(.el-carousel__arrow) {
        width: 36px;
        height: 36px;
    }
}

@keyframes expandWidthCentered {
    from {
        transform: translateX(-50%) scaleX(0);
    }

    to {
        transform: translateX(-50%) scaleX(1);
    }
}

@media (max-width: 480px) {
    .hero-carousel {
        max-width: 96%;

        :deep(.el-carousel__indicators) {
            margin-bottom: -8px;

            .el-carousel__button {
                width: 20px;
            }

            .el-carousel__indicator.is-active .el-carousel__button {
                width: 35px;
            }
        }
    }

    .carousel-content {
        h2 {
            margin-bottom: 8px;
        }

        p {
            margin-bottom: 12px;
            -webkit-line-clamp: 2;
            line-clamp: 2;
        }

        .carousel-btn {
            padding: 6px 14px;
            font-size: 13px;
        }

        .slide-number {
            font-size: 1rem;
            margin-bottom: 5px;
        }
    }
}
</style>
