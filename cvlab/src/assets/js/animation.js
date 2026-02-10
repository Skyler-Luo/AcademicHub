/**
 * 滚动动画工具
 * 为带有animate-on-scroll类的元素添加滚动动画效果
 */

// 动画元素观察器选项
const observerOptions = {
    root: null, // 相对于视口
    rootMargin: '0px',
    threshold: 0.1 // 当目标元素10%可见时触发
}

// 存储全局观察器
let scrollObserver = null;
let parallaxEnabled = false;
let rotateEnabled = false;
let hover3DEnabled = false;

/**
 * 初始化滚动动画
 * 为所有带有animate-on-scroll类的元素添加Intersection Observer
 */
export function initScrollAnimations() {
    // 如果已经创建了观察器，先断开连接
    if (scrollObserver) {
        scrollObserver.disconnect();
    }

    // 创建观察器
    scrollObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            // 当元素进入视口时
            if (entry.isIntersecting) {
                // 添加visible类触发动画
                entry.target.classList.add('visible')
                // 一旦动画触发，停止观察该元素
                scrollObserver.unobserve(entry.target)
            }
        })
    }, observerOptions)

    // 获取所有需要动画的元素
    const animateElements = document.querySelectorAll('.animate-on-scroll')

    // 开始观察每个元素
    animateElements.forEach(element => {
        scrollObserver.observe(element)
    })
}

/**
 * 初始化视差效果
 * 为带有parallax-element类的元素添加视差滚动效果
 */
export function initParallaxElements() {
    // 避免重复添加事件监听器
    if (parallaxEnabled) return;

    const parallaxElements = document.querySelectorAll('.parallax-element')

    if (parallaxElements.length === 0) return;

    const handleParallax = () => {
        const scrollTop = window.pageYOffset || document.documentElement.scrollTop

        parallaxElements.forEach(element => {
            const speed = element.dataset.speed || 0.1
            const yPos = -(scrollTop * speed)
            element.style.transform = `translate3d(0, ${yPos}px, 0)`
        })
    }

    window.addEventListener('scroll', handleParallax)
    parallaxEnabled = true;
}

/**
 * 初始化元素旋转效果
 * 为带有rotate-on-scroll类的元素添加随滚动旋转的效果
 */
export function initRotateElements() {
    // 避免重复添加事件监听器
    if (rotateEnabled) return;

    const rotateElements = document.querySelectorAll('.rotate-on-scroll')

    if (rotateElements.length === 0) return;

    const handleRotate = () => {
        const scrollTop = window.pageYOffset || document.documentElement.scrollTop

        rotateElements.forEach(element => {
            const speed = element.dataset.rotateSpeed || 0.01
            const rotation = scrollTop * speed
            element.style.transform = `rotate(${rotation}deg)`
        })
    }

    window.addEventListener('scroll', handleRotate)
    rotateEnabled = true;
}

/**
 * 初始化悬停3D效果
 * 为带有hover-3d类的元素添加鼠标悬停时的3D效果
 */
export function init3DHoverEffects() {
    // 避免重复添加事件监听器
    if (hover3DEnabled) return;

    const hoverElements = document.querySelectorAll('.hover-3d')

    if (hoverElements.length === 0) return;

    hoverElements.forEach(element => {
        const handleMouseMove = (e) => {
            const rect = element.getBoundingClientRect()
            const x = e.clientX - rect.left
            const y = e.clientY - rect.top
            const centerX = rect.width / 2
            const centerY = rect.height / 2

            const rotateX = (y - centerY) / 20
            const rotateY = -(x - centerX) / 20

            element.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) scale3d(1.03, 1.03, 1.03)`
        }

        const handleMouseLeave = () => {
            element.style.transform = 'perspective(1000px) rotateX(0) rotateY(0) scale3d(1, 1, 1)'
        }

        element.addEventListener('mousemove', handleMouseMove)
        element.addEventListener('mouseleave', handleMouseLeave)
    })

    hover3DEnabled = true;
}

// 防抖函数
function debounce(func, wait) {
    let timeout;
    return function () {
        const context = this;
        const args = arguments;
        clearTimeout(timeout);
        timeout = setTimeout(() => {
            func.apply(context, args);
        }, wait);
    };
}

/**
 * 初始化所有动画效果
 */
export function initAllAnimations() {
    // 使用setTimeout让操作更加平滑
    setTimeout(() => {
        initScrollAnimations();
        initParallaxElements();
        initRotateElements();
        init3DHoverEffects();
    }, 0);

    // 处理window resize事件（使用防抖）
    window.removeEventListener('resize', debouncedResize);
    window.addEventListener('resize', debouncedResize);
}

// 创建防抖处理resize事件的函数
const debouncedResize = debounce(() => {
    initScrollAnimations();
}, 150);

// 默认导出初始化函数
export default initAllAnimations 