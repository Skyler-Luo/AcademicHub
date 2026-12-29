// elkjs ships a single pre-minified classic worker. Keep its global scope and
// statement order while allowing the browser to cache separate scripts.
const { parse } = require('acorn')
const { createHash } = require('node:crypto')

module.exports = function elkWorkerLoader(source) {
  const emit = code => {
    const hash = createHash('sha256').update(code).digest('hex').slice(0, 16)
    const name = 'elk-' + hash + '.js'
    this.emitFile('js/' + name, code, null, { immutable: true, minimized: true })
    return name
  }
  const scripts = []
  const header = '/*! elkjs | EPL-2.0 */\n"use strict";\n'
  let part = header
  let size = Buffer.byteLength(header)
  for (const statement of parse(source, { ecmaVersion: 'latest' }).body) {
    const code = source.slice(statement.start, statement.end) + '\n'
    const length = Buffer.byteLength(code)
    if (size + length > 220 * 1024) {
      scripts.push(emit(part))
      part = header
      size = Buffer.byteLength(header)
    }
    size += length
    part += code
  }
  scripts.push(emit(part))
  const entry = emit('importScripts(' + scripts.map(file => JSON.stringify(file)).join(',') + ');')
  return 'export default __webpack_public_path__ + ' + JSON.stringify('js/' + entry)
}
