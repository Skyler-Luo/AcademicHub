import { h } from 'vue'
import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import HighlightedText from './HighlightedText'

describe('搜索高亮', () => {
  it.each(['C++', '[', 'a.b', 'x?', '$'])('按字面匹配 %s 并保留原文', keyword => {
    const text = `<b>${keyword}</b> ${keyword.toLowerCase()}`
    const wrapper = mount({ render: () => h('div', [h(HighlightedText, { text, keyword })]) })
    expect(wrapper.text()).toBe(text)
    expect(wrapper.find('b').exists()).toBe(false)
    expect(wrapper.findAll('mark')).toHaveLength(2)
  })
})
