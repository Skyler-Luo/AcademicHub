import { apiClient, parsePaginatedResponse, buildQueryParams } from './api'
import { fetchAllPages } from './pagination'

const defaultLocale = () => process.env.VUE_APP_CMS_LOCALE || (localStorage.getItem('locale') === 'en' ? 'en' : 'zh-Hans')

const normalizeMediaUrl = (url) => {
  if (!url) return ''
  if (/^https?:\/\//i.test(url)) return url
  if (url.startsWith('/')) return url
  return `/${url}`
}

const publicGetList = async (path, params, allPages) => {
  const loadPage = async page => parsePaginatedResponse(await apiClient.get(path, { params: { ...params, page } }))
  const readList = async () => allPages ? fetchAllPages(loadPage) : loadPage(params.page)
  let data = await readList()
  if (params.locale === 'en' && params.page === 1 && !data.count) {
    params = { ...params, locale: 'zh-Hans' }
    data = await readList()
  }
  return data.results
}

const publicGetPage = async (path, locale) => {
  const { data } = await apiClient.get(path, { params: { locale } })
  if (locale === 'en' && !Object.values(data).some(value => Array.isArray(value) ? value.length : value)) {
    return publicGetPage(path, 'zh-Hans')
  }
  return data
}

const mapNews = item => ({
  ...item,
  coverImage: normalizeMediaUrl(item.coverImage),
  cover: normalizeMediaUrl(item.coverImage),
  link: { name: 'news', query: { id: item.id } }
})

export async function getNewsItem(id) {
  const { data } = await apiClient.get(`/public/news-items/${id}/`)
  return mapNews(data)
}

export async function getNewsList({ allPages = false, page = 1, pageSize = 20, locale = defaultLocale(), category, q, year } = {}) {
  const params = buildQueryParams({
    page,
    page_size: pageSize,
    locale,
    category,
    q,
    year
  })
  const list = await publicGetList('/public/news-items/', params, allPages)
  return list.map(mapNews)
}

export async function getLatestNews({ pageSize = 8, locale = defaultLocale() } = {}) {
  return getNewsList({ page: 1, pageSize, locale })
}

export async function incrementNewsViews({ id, locale = defaultLocale() } = {}) {
  if (!id) return null
  try {
    const res = await apiClient.post(`/public/news-items/${id}/view/`, null, { params: buildQueryParams({ locale }) })
    return res.data || null
  } catch {
    return null
  }
}

export async function getPeopleList({ allPages = false, role, degreeType, featured, page = 1, pageSize = 200, locale = defaultLocale() } = {}) {
  const params = buildQueryParams({
    page,
    page_size: pageSize,
    locale,
    role,
    degreeType,
    featured: typeof featured === 'boolean' ? featured : undefined
  })
  const list = await publicGetList('/public/people/', params, allPages)
  return list.map(x => ({ ...x, avatar: normalizeMediaUrl(x.avatar) }))
}

export async function getPublications({ allPages = false, year, q, page = 1, pageSize = 20, locale = defaultLocale() } = {}) {
  const params = buildQueryParams({
    page,
    page_size: pageSize,
    locale,
    year,
    q
  })
  const list = await publicGetList('/public/publications/', params, allPages)
  return list.map(x => ({ ...x, pdfLink: normalizeMediaUrl(x.pdfLink) }))
}

export async function getProjects({ allPages = false, status, featured, page = 1, pageSize = 12, locale = defaultLocale() } = {}) {
  const params = buildQueryParams({
    page,
    page_size: pageSize,
    locale,
    status,
    featured: typeof featured === 'boolean' ? featured : undefined
  })
  const list = await publicGetList('/public/projects/', params, allPages)
  return list.map(x => ({ ...x, image: normalizeMediaUrl(x.image) }))
}

export async function getPatents({ allPages = false, status, page = 1, pageSize = 20, locale = defaultLocale() } = {}) {
  const params = buildQueryParams({
    page,
    page_size: pageSize,
    locale,
    status
  })
  return publicGetList('/public/patents/', params, allPages)
}

export async function getAbout({ locale = defaultLocale() } = {}) {
  try {
    const data = await publicGetPage('/public/about/', locale)
    if (Array.isArray(data?.milestones)) data.milestones = data.milestones.map(m => ({ ...m, image: normalizeMediaUrl(m.image) }))
    if (Array.isArray(data?.facilities)) data.facilities = data.facilities.map(f => ({ ...f, image: normalizeMediaUrl(f.image) }))
    if (data?.intro?.image) data.intro = { ...data.intro, image: normalizeMediaUrl(data.intro.image) }
    return data
  } catch {
    return null
  }
}

export async function getHomeConfig({ locale = defaultLocale() } = {}) {
  try {
    const data = await publicGetPage('/public/home/', locale)
    if (Array.isArray(data?.slides)) data.slides = data.slides.map(s => ({ ...s, image: normalizeMediaUrl(s.image) }))
    if (Array.isArray(data?.directions)) data.directions = data.directions.map(d => ({ ...d, image: normalizeMediaUrl(d.image) }))
    if (Array.isArray(data?.featuredProjects)) data.featuredProjects = data.featuredProjects.map(p => ({ ...p, image: normalizeMediaUrl(p.image) }))
    return data
  } catch {
    return null
  }
}
