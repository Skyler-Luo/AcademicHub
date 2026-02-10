<template>
    <div class="section-background">
        <div class="bg-layer bg-layer--gradient"></div>
        <div class="bg-layer bg-layer--pattern"></div>
        <div class="pulse pulse--primary"></div>
        <div class="pulse pulse--accent"></div>
        <div class="orb orb--primary parallax-element" data-speed="0.04"></div>
        <div class="orb orb--accent parallax-element" data-speed="0.06"></div>
    </div>
</template>

<script setup>
// 纯装饰组件，无需脚本逻辑
</script>

<style lang="scss" scoped>
.section-background {
    position: absolute;
    inset: 0;
    pointer-events: none;
    overflow: hidden;
    z-index: 0;
}

.bg-layer,
.pulse,
.orb {
    position: absolute;
    inset: 0;
}

.bg-layer--gradient {
    background: linear-gradient(to bottom, #ffffff 0%, #fafcff 100%);
}

.bg-layer--pattern {
    background-image: url('data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI1MCIgaGVpZ2h0PSI1MCI+PHBhdGggZD0iTTI1LDAgTDUwLDI1IEwyNSw1MCBMMCwyNSBaIiBmaWxsPSJub25lIiBzdHJva2U9IiMxYTU2ZGIiIHN0cm9rZS13aWR0aD0iMC4zIiBzdHJva2Utb3BhY2l0eT0iMC4wNSIvPjwvc3ZnPg==');
    opacity: 0.15;
    mix-blend-mode: multiply;
}

.pulse {
    border-radius: 50%;
    filter: blur(70px);
    opacity: 0.25;
    animation: pulseWave 12s ease-in-out infinite alternate;
}

.pulse--primary {
    width: 520px;
    height: 520px;
    bottom: -220px;
    right: -220px;
    background: radial-gradient(circle, rgba(26, 86, 219, 0.4) 0%, rgba(26, 86, 219, 0) 70%);
    animation-delay: 0s;
}

.pulse--accent {
    width: 420px;
    height: 420px;
    top: -180px;
    left: -180px;
    background: radial-gradient(circle, rgba(255, 153, 0, 0.4) 0%, rgba(255, 153, 0, 0) 70%);
    animation-delay: 2s;
}

.orb {
    width: 180px;
    height: 180px;
    border-radius: 48%;
    filter: blur(10px);
    transform: rotate(20deg);
    transition: transform 0.6s ease;
}

.orb--primary {
    top: 18%;
    left: 8%;
    background: rgba(26, 86, 219, 0.1);
}

.orb--accent {
    bottom: 16%;
    right: 10%;
    background: rgba(255, 153, 0, 0.12);
}

@keyframes pulseWave {
    0% {
        transform: scale(0.95);
        opacity: 0.2;
    }

    100% {
        transform: scale(1.05);
        opacity: 0.4;
    }
}
</style>
