// 需要完整列表的月历和本地筛选页按页取数，始终沿用原接口及筛选条件。
export async function fetchAllPages(loadPage) {
  const first = await loadPage(1)
  if (!first.next) return first

  const results = [...first.results]
  let page = 1
  let current = first
  while (current.next && current.results.length && results.length < first.count) {
    current = await loadPage(++page)
    results.push(...current.results)
  }
  return { ...first, results, next: null }
}
