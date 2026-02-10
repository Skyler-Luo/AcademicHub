<template>
    <transition name="fade">
        <button 
            v-show="visible" 
            type="button"
            class="back-to-top" 
            :style="{ backgroundColor: bgColor }" 
            @click.stop="backToTop"
        >
            <el-icon :size="20" :color="iconColor">
                <component :is="icon" />
            </el-icon>
        </button>
    </transition>
</template>

<script setup>
import { ref, shallowRef, onMounted, onUnmounted, markRaw } from 'vue';
import { ArrowUp, HomeFilled, Top } from '@element-plus/icons-vue';

const props = defineProps({
    visibilityHeight: {
        type: Number,
        default: 300
    },
    backPosition: {
        type: Number,
        default: 0
    },
    customIcon: {
        type: String,
        default: ''
    },
    iconColor: {
        type: String,
        default: '#fff'
    },
    bgColor: {
        type: String,
        default: '#1a56db'
    },
    transitionName: {
        type: String,
        default: 'fade'
    },
    animationTime: {
        type: Number,
        default: 500
    }
});

const visible = ref(false);

// 使用 shallowRef 和 markRaw 避免组件被做成响应式对象
const icon = shallowRef(markRaw(ArrowUp));

// 根据自定义图标设置实际使用的图标
if (props.customIcon === 'home') {
    icon.value = markRaw(HomeFilled);
} else if (props.customIcon === 'top') {
    icon.value = markRaw(Top);
}

// 处理滚动事件，控制按钮显示
const handleScroll = () => {
    visible.value = window.pageYOffset > props.visibilityHeight;
};

// 平滑滚动到顶部
const backToTop = () => {
    const start = window.pageYOffset;
    const end = props.backPosition;
    const startTime = performance.now();
    const duration = props.animationTime;

    const animateScroll = (currentTime) => {
        const elapsedTime = currentTime - startTime;
        const progress = Math.min(elapsedTime / duration, 1);
        const easeInOut = progress < 0.5
            ? 4 * progress * progress * progress
            : 1 - Math.pow(-2 * progress + 2, 3) / 2;

        window.scrollTo(0, start + (end - start) * easeInOut);

        if (elapsedTime < duration) {
            requestAnimationFrame(animateScroll);
        }
    };

    requestAnimationFrame(animateScroll);
};

// 生命周期钩子
onMounted(() => {
    window.addEventListener('scroll', handleScroll);
    handleScroll(); // 初始检查
});

onUnmounted(() => {
    window.removeEventListener('scroll', handleScroll);
});
</script>

<style lang="scss" scoped>
.back-to-top {
    position: relative;
    width: 40px;
    height: 40px;
    border: none;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    box-shadow: 0 5px 15px rgba(0, 0, 0, 0.2);
    z-index: 999;
    transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1);
    outline: none;
    -webkit-tap-highlight-color: transparent;

    // 移除伪元素，避免点击问题
    &:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 20px rgba(0, 0, 0, 0.3);
    }

    &:active {
        transform: translateY(-2px) scale(0.95);
    }
}

// 旋转动画
@keyframes rotate {
    from {
        transform: rotate(0deg);
    }

    to {
        transform: rotate(360deg);
    }
}

// 渐变动画
.fade-enter-active,
.fade-leave-active {
    transition: opacity 0.5s, transform 0.5s;
}

.fade-enter-from,
.fade-leave-to {
    opacity: 0;
    transform: translateY(20px);
}
</style>