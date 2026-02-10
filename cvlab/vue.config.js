const { defineConfig } = require('@vue/cli-service')
module.exports = defineConfig({
  transpileDependencies: true,
  devServer: {
    port: 8080,
    client: {
      // 修改 Webpack Dev Server 的 WebSocket 路径，避免与后端 /ws 冲突
      webSocketURL: {
        pathname: '/__webpack_hmr'
      },
      overlay: {
        errors: true,
        warnings: false,
        runtimeErrors: false,
      },
    },
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      // 后端 WebSocket 通知服务 - 只代理 /ws/ 路径（带尾部斜杠）
      '/ws/': {
        target: 'http://localhost:8000',
        ws: true,
        changeOrigin: true
      },
      '/media': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})
