<template>
    <div>
        <div class="floating-circle"
            style="width: 300px; height: 300px; top: 20%; left: 10%; background: radial-gradient(circle, rgba(26, 86, 219, 0.2) 0%, rgba(26, 86, 219, 0) 70%);">
        </div>
        <div class="floating-circle"
            style="width: 250px; height: 250px; top: 40%; right: 5%; background: radial-gradient(circle, rgba(255, 153, 0, 0.2) 0%, rgba(255, 153, 0, 0) 70%);">
        </div>
        <div class="floating-circle"
            style="width: 200px; height: 200px; bottom: 30%; left: 5%; background: radial-gradient(circle, rgba(79, 70, 229, 0.2) 0%, rgba(79, 70, 229, 0) 70%);">
        </div>
        <div class="floating-circle"
            style="width: 350px; height: 350px; bottom: 10%; right: 10%; background: radial-gradient(circle, rgba(255, 106, 0, 0.15) 0%, rgba(255, 106, 0, 0) 70%);">
        </div>
    </div>
</template>

<script>
export default {
    name: 'FloatingDecorations'
}
</script>

<style lang="scss" scoped>
// 添加悬浮球效果
.floating-circle {
    position: absolute;
    border-radius: 50%;
    opacity: 0.4;
    filter: blur(40px);
    z-index: -1;
    animation: float-circle 15s ease-in-out infinite;
}

@keyframes float-circle {

    0%,
    100% {
        transform: translate(0, 0) scale(1);
    }

    25% {
        transform: translate(5%, -5%) scale(1.05);
    }

    50% {
        transform: translate(0, 10%) scale(0.95);
    }

    75% {
        transform: translate(-5%, -5%) scale(1.05);
    }
}
</style>