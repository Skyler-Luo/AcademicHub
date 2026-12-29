import { h } from 'vue'

// 仅匹配字面关键词，所有搜索结果均作为文本节点渲染。
export default function HighlightedText({ text = '', keyword = '' }) {
  if (!text || !keyword) return text
  const literal = keyword.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
  return text.split(new RegExp(`(${literal})`, 'gi'))
    .map((part, index) => index % 2 ? h('mark', part) : part)
}
