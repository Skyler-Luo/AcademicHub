<template>
    <transition name="fade">
        <button 
            v-show="visible" 
            type="button"
            class="back-to-home" 
            :style="{ backgroundColor: bgColor }" 
            @click.stop="goToHome"
        >
            <el-icon :size="20" :color="iconColor">
                <component :is="icon" />
            </el-icon>
        </button>
    </transition>
</template>

<script setup>
import { ref, shallowRef, onMounted, onUnmounted, computed, watch, markRaw } from 'vue';
import { HomeFilled } from '@element-plus/icons-vue';
import { useRouter, useRoute } from 'vue-router';

const props = defineProps({
    visibilityHeight: {
        type: Number,
        default: 300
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
    // 是否只在非首页显示
    onlyNonHome: {
        type: Boolean,
        default: true
    }
});

const router = useRouter();
const route = useRoute();
const visible = ref(false);

// 使用 shallowRef 和 markRaw 避免组件被做成响应式对象
const icon = shallowRef(markRaw(HomeFilled));

// 判断是否在内部社区
const isInCommunity = computed(() => {
    return route.path.startsWith('/community');
});

// 计算当前应该返回的首页路径
const currentHomePath = computed(() => {
    return isInCommunity.value ? '/community' : '/';
});

// 判断是否为首页（外部首页或社区首页）
const isHomePage = computed(() => {
    return route.path === currentHomePath.value;
});

// 更新可见性
const updateVisibility = () => {
    // 如果设置了只在非首页显示，且当前在首页，则隐藏
    if (props.onlyNonHome && isHomePage.value) {
        visible.value = false;
        return;
    }
    
    // 非首页时：visibilityHeight 为 0 表示始终显示，否则需要滚动超过阈值
    visible.value = props.visibilityHeight === 0 || window.pageYOffset > props.visibilityHeight;
};

// 跳转到首页
const goToHome = () => {
    if (isHomePage.value) {
        // 如果已经在首页，平滑滚动到顶部
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    } else {
        // 如果不在首页，跳转到对应的首页（社区首页或外部首页）
        router.push(currentHomePath.value);
    }
};

// 监听路由变化，更新可见性
watch(() => route.path, () => {
    updateVisibility();
});

// 生命周期钩子
onMounted(() => {
    window.addEventListener('scroll', updateVisibility);
    updateVisibility();
});

onUnmounted(() => {
    window.removeEventListener('scroll', updateVisibility);
});
</script>

<style lang="scss" scoped>
.back-to-home {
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