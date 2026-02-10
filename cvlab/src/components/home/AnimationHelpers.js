// 处理滚动动画
export const handleScroll = () => {
    // 为页面元素添加滚动显示动画
    const animateOnScroll = document.querySelectorAll('.animate-on-scroll')
    animateOnScroll.forEach(el => {
        const elementTop = el.getBoundingClientRect().top
        const elementVisible = 100
        if (elementTop < window.innerHeight - elementVisible) {
            el.classList.add('visible')
        }
    })

    // 添加视差滚动效果
    const parallaxElements = document.querySelectorAll('.parallax-element')
    parallaxElements.forEach(el => {
        const speed = el.getAttribute('data-speed') || 0.2
        const yPos = -(window.scrollY * speed)
        el.style.transform = `translateY(${yPos}px)`
    })

    // 添加旋转效果
    const rotateElements = document.querySelectorAll('.rotate-on-scroll')
    rotateElements.forEach(el => {
        const speed = el.getAttribute('data-rotate-speed') || 0.1
        const rotation = window.scrollY * speed
        el.style.transform = `rotate(${rotation}deg)`
    })
}

// 鼠标移动效果 (悬浮卡片3D效果)
export const handleHover3D = (e) => {
    const element = e.currentTarget
    const { clientX, clientY } = e
    const { left, top, width, height } = element.getBoundingClientRect()

    const x = (clientX - left) / width - 0.5
    const y = (clientY - top) / height - 0.5

    element.style.transform =
        `perspective(1000px) rotateX(${y * -10}deg) rotateY(${x * 10}deg) translateZ(10px)`
}

export const resetHover3D = (e) => {
    const element = e.currentTarget
    element.style.transform =
        `perspective(1000px) rotateX(0deg) rotateY(0deg) translateZ(0px)`
}

// 初始化3D悬浮效果
export const init3DHoverEffects = () => {
    const cards = document.querySelectorAll('.hover-3d')
    cards.forEach(card => {
        card.addEventListener('mousemove', handleHover3D)
        card.addEventListener('mouseleave', resetHover3D)
    })

    return () => {
        // 清理函数
        cards.forEach(card => {
            card.removeEventListener('mousemove', handleHover3D)
            card.removeEventListener('mouseleave', resetHover3D)
        })
    }
} 
