// 全局样式文件 - 将在main.js中导入
import { createApp } from 'vue'

// 创建一个空的样式组件
const styleApp = createApp({
    render() {
        return null
    }
})

// 导出一个函数来应用全局样式
export const applyGlobalStyles = () => {
    // 这个函数会在main.js中调用
    // 实际样式已在main.js中通过导入CSS文件方式应用
}

export default styleApp 