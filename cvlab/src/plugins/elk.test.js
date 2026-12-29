// @vitest-environment node
import { readFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { createContext, runInContext } from 'node:vm'
import { expect, it, vi } from 'vitest'
import LayoutWorker from './elk'
import elkWorkerLoader from '../../webpack/elk-worker-loader.cjs'

vi.mock('elkjs/lib/elk-worker.min.js', () => ({ default: '/js/worker.js' }))

const require = createRequire(import.meta.url)

// Use a classic worker scope and the same structured clone boundary as postMessage.
function createWorker(scripts, entry) {
  const scope = createContext({ setTimeout, clearTimeout, console })
  scope.self = scope
  scope.importScripts = (...names) => names.forEach(name => {
    runInContext(scripts.get('js/' + name), scope, { filename: name })
  })
  runInContext(scripts.get(entry), scope)
  const worker = {
    postMessage(message) {
      scope.input = JSON.stringify(structuredClone(message))
      runInContext('self.onmessage({ data: JSON.parse(input) })', scope)
    }
  }
  scope.postMessage = data => worker.onmessage({ data: structuredClone(data) })
  return worker
}

it('分片加载 ELK，保留分组、节点和连线的渲染对象', async () => {
  const scripts = new Map()
  const source = readFileSync(require.resolve('elkjs/lib/elk-worker.min.js'), 'utf8')
  const module = elkWorkerLoader.call({ emitFile: (name, code) => scripts.set(name, code) }, source)
  const entry = module.match(/"(.+\.js)"/)[1]
  for (const code of scripts.values()) expect(Buffer.byteLength(code)).toBeLessThan(250000)

  const elk = new LayoutWorker({ workerFactory: () => createWorker(scripts, entry) })
  const el = { attr() {} }
  const labelData = { labelNode: { appendChild() {} } }
  const labelEl = { getBoundingClientRect() {} }
  const edgeData = { curve() {} }
  const graph = {
    id: 'root',
    children: [{
      id: 'group', labelData,
      children: [
        { id: 'a', width: 30, height: 20, el },
        { id: 'b', width: 30, height: 20 }
      ],
      edges: [{ id: 'link', sources: ['a'], targets: ['b'], labelEl, edgeData }]
    }]
  }
  const { children: [group] } = await elk.layout(graph)
  expect(group.labelData).toBe(labelData)
  expect(group.children[0].el).toBe(el)
  expect(group.children[0].x).not.toBe(group.children[1].x)
  expect(group.edges[0].sections).toHaveLength(1)
  expect(group.edges[0].labelEl).toBe(labelEl)
  expect(group.edges[0].edgeData).toBe(edgeData)
  expect(group).not.toHaveProperty('renderIndex')
  expect(graph.children[0]).not.toHaveProperty('renderIndex')
})
