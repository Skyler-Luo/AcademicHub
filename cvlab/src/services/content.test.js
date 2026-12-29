import { afterEach, describe, expect, it, vi } from 'vitest'
import { apiClient } from './api'
import { canEditArticle, getArticle, removeFavorite } from './articles'
import { getComments, toggleCommentLike } from './comments'
import { getDocuments, getFileName } from './documents'
import { getMonthEvents, eventsOnDate } from './calendar'
import { getNewsList, getLatestNews, incrementNewsViews, getPeopleList } from './publicContent'

vi.mock('@/router', () => ({ default: {} }))

const page = (results, count = results.length, next = null) => ({ data: { results, count, next } })

afterEach(() => {
  vi.restoreAllMocks()
  localStorage.clear()
})

describe('分页和筛选', () => {
  it('多种图片格式在后台一起筛选，保留完整条数和下一页', async () => {
    const get = vi.spyOn(apiClient, 'get').mockResolvedValue(page([{ id: 1 }], 14, '/next/'))
    const response = await getDocuments({ fileTypes: ['image/jpeg', 'image/png'], pageSize: 1 })
    expect(get.mock.calls[0][1].params).toMatchObject({ file_type__in: 'image/jpeg,image/png', page_size: 1 })
    expect(response).toMatchObject({ count: 14, next: '/next/' })
    await getDocuments({ fileTypes: ['application/pdf'] })
    expect(get.mock.calls[1][1].params.file_type).toEqual('application/pdf')
  })

  it('恢复下载文件名并兼容未编码的百分号', () => {
    expect(getFileName('/media/%E8%AE%BA%E6%96%87%20A.pdf?version=1')).toBe('论文 A.pdf')
    expect(getFileName('/media/100%.txt')).toBe('100%.txt')
  })

  it('月历加载后续页并维持闰年二月的查询范围', async () => {
    const get = vi.spyOn(apiClient, 'get').mockResolvedValueOnce(page([{ id: 1 }], 2, 'next'))
      .mockResolvedValueOnce(page([{ id: 2 }], 2))
    const data = await getMonthEvents(2028, 2)
    expect(data.results.map(row => row.id)).toEqual([1, 2])
    expect(data.next).toBeNull()
    expect(get.mock.calls[1][1].params).toMatchObject({
      start_date: '2028-02-01', end_date: '2028-02-29', overlap: true, page: 2
    })
  })

  it('显示跨月日程，排除上月已结束的日程及恰好在零点结束的日程', () => {
    const events = [
      { id: 1, start_time: '2026-09-30T23:00:00', end_time: '2026-10-01T01:00:00' },
      { id: 2, start_time: '2026-09-30T23:00:00', end_time: '2026-10-01T00:00:00' },
      { id: 3, start_time: '2026-10-01T00:00:00', end_time: null },
      { id: 4, start_time: '2026-09-30T12:00:00', end_time: null }
    ]
    expect(eventsOnDate(events, new Date(2026, 9, 1)).map(row => row.id)).toEqual([1, 3])
  })

  it('编辑文章不增加访问量，通知通过评论编号定位到实际页码', async () => {
    const get = vi.spyOn(apiClient, 'get').mockResolvedValueOnce({ data: { id: 7 } })
      .mockResolvedValueOnce({ data: { page: 3, count: 44, results: [] } })
    await getArticle(7, { countView: false })
    expect(get).toHaveBeenCalledWith('/articles/7/info/', { params: { include_comments: false } })
    const comments = await getComments({ article: 7, focus: 99 })
    expect(get.mock.calls[1][1].params).toEqual({ article_id: 7, focus: 99, page_size: 20 })
    expect(comments.page).toBe(3)
    const remove = vi.spyOn(apiClient, 'delete').mockResolvedValue({ data: { favorited: false } })
    await removeFavorite(7)
    expect(remove).toHaveBeenCalledWith('/articles/7/favorite/')
  })
})

it('文章编辑入口仅对作者和超级用户显示', () => {
  const article = { author: { id: 8 } }
  expect(canEditArticle(article, { id: 8 })).toBe(true)
  expect(canEditArticle(article, { id: 9, is_superuser: true })).toBe(true)
  expect(canEditArticle(article, { id: 9, is_staff: true, role: 'admin' })).toBe(false)
  expect(canEditArticle(article, null)).toBe(false)
  expect(canEditArticle(null, { id: 8 })).toBe(false)
})

it('同一条评论只发送一次点赞请求，失败后仍可重试', async () => {
  const post = vi.spyOn(apiClient, 'post')
    .mockResolvedValueOnce({ data: { liked: true, like_count: 1 } })
    .mockRejectedValueOnce(new Error('timeout'))
    .mockResolvedValueOnce({ data: { liked: false, like_count: 0 } })
  const comment = { id: 7, is_liked: false, like_count: 0 }
  await Promise.all([toggleCommentLike(comment), toggleCommentLike(comment)])
  expect(post).toHaveBeenCalledTimes(1)
  expect(comment).toMatchObject({ is_liked: true, like_count: 1, likePending: false })
  await expect(toggleCommentLike(comment)).rejects.toThrow('timeout')
  expect(comment).toMatchObject({ is_liked: true, like_count: 1, likePending: false })
  await toggleCommentLike(comment)
  expect(comment).toMatchObject({ is_liked: false, like_count: 0, likePending: false })
})

describe('公开内容', () => {
  it('新闻列表翻页，首页只取第一批，详情链接保留编号', async () => {
    const get = vi.spyOn(apiClient, 'get')
      .mockResolvedValueOnce(page([{ id: 1 }], 2, 'next'))
      .mockResolvedValueOnce(page([{ id: 2 }], 2))
      .mockResolvedValueOnce(page([{ id: 1 }], 2, 'next'))
    const rows = await getNewsList({ allPages: true, pageSize: 1 })
    expect(rows).toHaveLength(2)
    expect(rows[1].link).toEqual({ name: 'news', query: { id: 2 } })
    expect(await getLatestNews({ pageSize: 1 })).toHaveLength(1)
    expect(get.mock.calls.map(call => call[1].params.page)).toEqual([1, 2, 1])
  })

  it('切换英文后请求英文内容，尚无英文内容时回退到中文', async () => {
    localStorage.setItem('locale', 'en')
    const get = vi.spyOn(apiClient, 'get').mockResolvedValueOnce(page([]))
      .mockResolvedValueOnce(page([{ id: 2, locale: 'zh-Hans' }]))
      .mockResolvedValueOnce(page([{ id: 3, locale: 'en' }]))
    const [news] = await getNewsList()
    await getPeopleList()
    expect(get.mock.calls.map(call => call[1].params.locale)).toEqual(['en', 'zh-Hans', 'en'])
    const post = vi.spyOn(apiClient, 'post').mockResolvedValue({ data: {} })
    await incrementNewsViews(news)
    expect(post).toHaveBeenCalledWith('/public/news-items/2/view/', null, { params: { locale: 'zh-Hans' } })
  })
})
