<template>
  <Viewer :value="props.content" :plugins="plugins" />
</template>

<script setup>
import { Viewer } from '@bytemd/vue-next'
import gfm from '@bytemd/plugin-gfm'
import highlight from '@bytemd/plugin-highlight'
import math from '@bytemd/plugin-math'
import mermaid from '@bytemd/plugin-mermaid'
import 'bytemd/dist/index.css'
import 'highlight.js/styles/github.css'
import 'katex/dist/katex.css'

const props = defineProps({
  content: {
    type: String,
    default: ''
  }
})

const plugins = [
  gfm(),
  highlight(),
  math(),
  mermaid()
]

</script>

<style lang="scss">
.bytemd {
  font-size: 16px;
  line-height: 1.8;
  color: #333;
}

.markdown-body {
  font-size: 16px;
  line-height: 1.8;
  color: #333;
  word-wrap: break-word;

  h1, h2, h3, h4, h5, h6 {
    margin-top: 24px;
    margin-bottom: 16px;
    font-weight: 600;
    line-height: 1.25;
    color: #1a1a1a;
  }

  h1 {
    font-size: 2em;
    border-bottom: 1px solid #eaecef;
    padding-bottom: 0.3em;
  }

  h2 {
    font-size: 1.5em;
    border-bottom: 1px solid #eaecef;
    padding-bottom: 0.3em;
  }

  h3 { font-size: 1.25em; }
  h4 { font-size: 1em; }
  h5 { font-size: 0.875em; }
  h6 { font-size: 0.85em; color: #6a737d; }

  p {
    margin-top: 0;
    margin-bottom: 16px;
  }

  a {
    color: var(--primary-color, #409eff);
    text-decoration: none;
    &:hover { text-decoration: underline; }
  }

  strong { font-weight: 600; }
  em { font-style: italic; }
  del { text-decoration: line-through; }

  code {
    background-color: rgba(27, 31, 35, 0.05);
    border-radius: 3px;
    font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
    font-size: 85%;
    padding: 0.2em 0.4em;
  }

  pre {
    background-color: #f6f8fa;
    border-radius: 6px;
    font-size: 85%;
    line-height: 1.45;
    overflow: auto;
    padding: 16px;
    margin-bottom: 16px;

    code {
      background-color: transparent;
      border-radius: 0;
      font-size: 100%;
      padding: 0;
      white-space: pre;
    }
  }

  blockquote {
    border-left: 4px solid #dfe2e5;
    color: #6a737d;
    margin: 0 0 16px 0;
    padding: 0 1em;
    > :first-child { margin-top: 0; }
    > :last-child { margin-bottom: 0; }
  }

  ul, ol {
    padding-left: 2em;
    margin-top: 0;
    margin-bottom: 16px;
    li { margin-bottom: 4px; }
    ul, ol { margin-top: 4px; margin-bottom: 0; }
  }

  ul { list-style-type: disc; }
  ol { list-style-type: decimal; }

  table {
    border-collapse: collapse;
    border-spacing: 0;
    display: block;
    margin-bottom: 16px;
    overflow: auto;
    width: 100%;

    th, td {
      border: 1px solid #dfe2e5;
      padding: 6px 13px;
    }

    th {
      background-color: #f6f8fa;
      font-weight: 600;
    }

    tr {
      background-color: #fff;
      border-top: 1px solid #c6cbd1;
      &:nth-child(2n) { background-color: #f6f8fa; }
    }
  }

  img {
    max-width: 100%;
    height: auto;
    border-radius: 4px;
    margin: 8px 0;
  }

  hr {
    background-color: #e1e4e8;
    border: 0;
    height: 0.25em;
    margin: 24px 0;
  }

  .katex-display {
    margin: 16px 0;
    overflow-x: auto;
    overflow-y: hidden;
  }

  .mermaid {
    text-align: center;
    margin: 16px 0;
    svg { max-width: 100%; height: auto; }
  }
}

@media (max-width: 768px) {
  .markdown-body {
    font-size: 15px;
    h1 { font-size: 1.75em; }
    h2 { font-size: 1.35em; }
    h3 { font-size: 1.15em; }
    pre { padding: 12px; font-size: 13px; }
    table { font-size: 14px; th, td { padding: 4px 8px; } }
  }
}
</style>
