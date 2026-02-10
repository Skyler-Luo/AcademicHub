<template>
  <div class="markdown-editor-wrapper">
    <Editor
      :value="modelValue"
      :plugins="plugins"
      :locale="locale"
      :uploadImages="handleUploadImages"
      @change="handleChange"
    />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { Editor } from '@bytemd/vue-next'
import gfm from '@bytemd/plugin-gfm'
import highlight from '@bytemd/plugin-highlight'
import math from '@bytemd/plugin-math'
import mermaid from '@bytemd/plugin-mermaid'
import { ElMessage } from 'element-plus'
import { getToken } from '@/services/api'
import 'bytemd/dist/index.css'
import 'highlight.js/styles/github.css'
import 'katex/dist/katex.css'

// Props
const props = defineProps({
  modelValue: {
    type: String,
    default: ''
  },
  uploadUrl: {
    type: String,
    default: '/api/articles/upload-image/'
  },
  placeholder: {
    type: String,
    default: '请输入 Markdown 内容...'
  }
})

// Emits
const emit = defineEmits(['update:modelValue'])

// 插件配置
const plugins = computed(() => [
  gfm(),
  highlight(),
  math(),
  mermaid()
])

// 中文本地化
const locale = {
  write: '编辑',
  preview: '预览',
  writeOnly: '仅编辑',
  exitWriteOnly: '退出仅编辑',
  previewOnly: '仅预览',
  exitPreviewOnly: '退出仅预览',
  fullscreen: '全屏',
  exitFullscreen: '退出全屏',
  help: '帮助',
  closeHelp: '关闭帮助',
  toc: '目录',
  closeToc: '关闭目录',
  bold: '粗体',
  italic: '斜体',
  heading: '标题',
  quote: '引用',
  link: '链接',
  image: '图片',
  code: '代码',
  codeBlock: '代码块',
  unorderedList: '无序列表',
  orderedList: '有序列表',
  hr: '分割线',
  undo: '撤销',
  redo: '重做'
}

// 处理内容变化
const handleChange = (value) => {
  emit('update:modelValue', value)
}

// 处理图片上传
const handleUploadImages = async (files) => {
  const uploadedUrls = []
  
  // 获取认证 token
  const token = getToken()
  
  if (!token) {
    ElMessage.error('请先登录后再上传图片')
    return uploadedUrls
  }
  
  for (const file of files) {
    try {
      const formData = new FormData()
      formData.append('image', file)
      
      const response = await fetch(props.uploadUrl, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`
        },
        body: formData
      })
      
      if (response.ok) {
        const data = await response.json()
        uploadedUrls.push({
          url: data.url,
          alt: file.name,
          title: file.name
        })
        ElMessage.success(`图片 ${file.name} 上传成功`)
      } else {
        const errorData = await response.json().catch(() => ({}))
        const errorMsg = errorData.detail || `上传失败 (${response.status})`
        ElMessage.error(`图片 ${file.name} ${errorMsg}`)
      }
    } catch (error) {
      ElMessage.error(`图片 ${file.name} 上传出错`)
    }
  }
  
  return uploadedUrls
}
</script>

<style lang="scss">
.markdown-editor-wrapper {
  width: 100%;
  
  .bytemd {
    height: 500px;
    border-radius: 8px;
    border: 1px solid #dcdfe6;
    
    &:focus-within {
      border-color: var(--primary-color, #409eff);
    }
  }
  
  .bytemd-toolbar {
    background-color: #f5f7fa;
    border-bottom: 1px solid #e4e7ed;
    border-radius: 8px 8px 0 0;
  }
  
  .bytemd-toolbar-icon {
    &:hover {
      background-color: #e6e8eb;
    }
    
    &.bytemd-tippy-right {
      color: var(--primary-color, #409eff);
    }
  }
  
  .bytemd-editor {
    font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
    font-size: 14px;
    line-height: 1.6;
  }
  
  .bytemd-preview {
    padding: 20px;
    
    h1, h2, h3, h4, h5, h6 {
      margin-top: 24px;
      margin-bottom: 16px;
      font-weight: 600;
      line-height: 1.25;
    }
    
    h1 { font-size: 2em; border-bottom: 1px solid #eaecef; padding-bottom: 0.3em; }
    h2 { font-size: 1.5em; border-bottom: 1px solid #eaecef; padding-bottom: 0.3em; }
    h3 { font-size: 1.25em; }
    h4 { font-size: 1em; }
    
    p {
      margin-bottom: 16px;
      line-height: 1.8;
    }
    
    code {
      background-color: rgba(27, 31, 35, 0.05);
      border-radius: 3px;
      font-size: 85%;
      padding: 0.2em 0.4em;
    }
    
    pre {
      background-color: #f6f8fa;
      border-radius: 6px;
      padding: 16px;
      overflow: auto;
      
      code {
        background-color: transparent;
        padding: 0;
      }
    }
    
    blockquote {
      border-left: 4px solid #dfe2e5;
      color: #6a737d;
      margin: 0;
      padding: 0 1em;
    }
    
    ul, ol {
      padding-left: 2em;
      margin-bottom: 16px;
    }
    
    table {
      border-collapse: collapse;
      width: 100%;
      margin-bottom: 16px;
      
      th, td {
        border: 1px solid #dfe2e5;
        padding: 6px 13px;
      }
      
      th {
        background-color: #f6f8fa;
        font-weight: 600;
      }
      
      tr:nth-child(2n) {
        background-color: #f6f8fa;
      }
    }
    
    img {
      max-width: 100%;
      height: auto;
      border-radius: 4px;
    }
    
    a {
      color: var(--primary-color, #409eff);
      text-decoration: none;
      
      &:hover {
        text-decoration: underline;
      }
    }
  }

  /* 底部状态栏优化：左右分栏、增加留白、提高可读性 */
  .bytemd-status {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    padding: 10px 14px;
    background: #f8f9fb;
    border-top: 1px solid #e4e7ed;
    border-radius: 0 0 8px 8px;
    color: #606266;
    font-size: 12.5px;
    line-height: 1.4;
  }

  .bytemd-status-left {
    display: flex;
    align-items: center;
    gap: 12px;

    span {
      display: inline-flex;
      align-items: center;
      gap: 4px;
    }
  }

  .bytemd-status-right {
    display: flex;
    align-items: center;
    gap: 8px;
    font-weight: 500;
  }
}

// 全屏模式样式
.bytemd-fullscreen {
  // 避免被顶部导航遮挡：向下偏移并缩短高度（默认留 96px，可按需覆盖 --layout-header-height）
  --bytemd-fullscreen-offset: var(--layout-header-height, 96px);

  padding-top: var(--bytemd-fullscreen-offset);

  .bytemd {
    border-radius: 0;
    position: fixed !important;
    top: var(--bytemd-fullscreen-offset) !important;
    left: 0;
    right: 0;
    bottom: 0;
    height: calc(100vh - var(--bytemd-fullscreen-offset)) !important;
    max-height: calc(100vh - var(--bytemd-fullscreen-offset));
    z-index: 900; // 在主体之上、顶栏之下
  }

  .bytemd-body {
    height: calc(100vh - var(--bytemd-fullscreen-offset) - 42px);
  }
}
</style>
