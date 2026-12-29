import ELK from 'elkjs/lib/elk-api.js'
import workerUrl from 'elkjs/lib/elk-worker.min.js'

// Mermaid only loads this module for diagrams that use the ELK renderer.
export default class LayoutWorker extends ELK {
  constructor(options) {
    super({ workerUrl, ...options })
  }

  async layout(graph, options) {
    // Mermaid stores SVG nodes and D3 selections alongside the layout data.
    // Keep them on the main thread, including labels of nested subgraphs.
    const rendering = []
    const prepare = ({ el, labelData, labelEl, edgeData, ...item }) => {
      item.renderIndex = rendering.push({ el, labelData, labelEl, edgeData }) - 1
      if (item.children) item.children = item.children.map(prepare)
      if (item.edges) item.edges = item.edges.map(prepare)
      return item
    }
    const restore = item => {
      Object.assign(item, rendering[item.renderIndex])
      delete item.renderIndex
      item.children?.forEach(restore)
      item.edges?.forEach(restore)
    }

    const layout = await super.layout(prepare(graph), options)
    restore(layout)
    return layout
  }
}
