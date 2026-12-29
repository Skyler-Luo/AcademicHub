const path = require('node:path')
const { defineConfig } = require('@vue/cli-service')
const Components = require('unplugin-vue-components/webpack')
const { ElementPlusResolver } = require('unplugin-vue-components/resolvers')
const webpack = require('webpack')

const packageRoot = name => path.resolve(path.dirname(require.resolve(name)), '..')
const katex = packageRoot('katex')
const cytoscape = packageRoot('cytoscape')

module.exports = defineConfig({
  configureWebpack(config) {
    config.plugins.push(
      Components({ dirs: [], dts: false, resolvers: [ElementPlusResolver()] }),
      new webpack.DefinePlugin({
        __VERSION__: JSON.stringify(require(path.join(katex, 'package.json')).version),
        'process.env.VERSION': JSON.stringify(require(path.join(cytoscape, 'package.json')).version)
      })
    )

    // Use the modular sources so webpack can split the large prebuilt bundles.
    Object.assign(config.resolve.alias, {
      'katex$': path.join(katex, 'katex.js'),
      'cytoscape$': path.join(cytoscape, 'src/index.mjs'),
      'elkjs/lib/elk.bundled.js$': path.resolve(__dirname, 'src/plugins/elk.js')
    })
    config.module.rules.push({
      test: /\.js$/,
      include: katex,
      loader: 'babel-loader',
      options: {
        configFile: false,
        babelrc: false,
        plugins: ['@babel/plugin-transform-flow-strip-types']
      }
    }, {
      test: /elk-worker\.min\.js$/,
      loader: path.resolve(__dirname, 'webpack/elk-worker-loader.cjs')
    })
    if (config.mode === 'production') {
      config.optimization.splitChunks = {
        chunks: 'all',
        maxAsyncSize: 390000,
        minSize: 16000,
        maxAsyncRequests: 32,
        cacheGroups: {
          // Group the initial runtime dependencies into one long-lived asset.
          framework: {
            test: /[\\/]node_modules[\\/]/,
            chunks: 'initial',
            name: 'framework',
            priority: 10
          },
          languages: {
            test: /[\\/]highlight\.js[\\/]lib[\\/]languages[\\/]/,
            maxSize: 270000,
            priority: 10
          },
          // Extract shared styles by the exact set of routes that need them.
          elementStyles: {
            type: 'css/mini-extract',
            test: /[\\/]element-plus[\\/]theme-chalk[\\/]/,
            minChunks: 2,
            priority: 20,
            enforce: true,
            reuseExistingChunk: true
          }
        }
      }
    }
  },
  devServer: {
    port: 8080,
    client: {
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
