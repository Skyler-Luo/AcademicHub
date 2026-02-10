import { apiClient, parsePaginatedResponse, buildQueryParams } from './api'

const defaultLocale = process.env.VUE_APP_CMS_LOCALE || 'zh-Hans'

const normalizeMediaUrl = (url) => {
  if (!url) return ''
  if (/^https?:\/\//i.test(url)) return url
  if (url.startsWith('/')) return url
  return `/${url}`
}

const publicGetList = async (path, params) => {
  try {
    const res = await apiClient.get(path, { params })
    const { results } = parsePaginatedResponse(res)
    return Array.isArray(results) ? results : []
  } catch {
    return []
  }
}

export async function getNewsList({ page = 1, pageSize = 20, locale = defaultLocale, category, q, year } = {}) {
  const params = buildQueryParams({
    page,
    page_size: pageSize,
    locale,
    category,
    q,
    year
  })
  const list = await publicGetList('/public/news-items/', params)
  return list.map(x => ({
    ...x,
    coverImage: normalizeMediaUrl(x.coverImage),
    cover: normalizeMediaUrl(x.coverImage),
    link: '/news'
  }))
}

export async function getLatestNews({ pageSize = 8, locale = defaultLocale } = {}) {
  return getNewsList({ page: 1, pageSize, locale })
}

export async function incrementNewsViews({ id, locale = defaultLocale } = {}) {
  if (!id) return null
  try {
    const res = await apiClient.post(`/public/news-items/${id}/view/`, null, { params: buildQueryParams({ locale }) })
    return res.data || null
  } catch {
    return null
  }
}

export async function getPeopleList({ role, degreeType, featured, page = 1, pageSize = 200, locale = defaultLocale } = {}) {
  const params = buildQueryParams({
    page,
    page_size: pageSize,
    locale,
    role,
    degreeType,
    featured: typeof featured === 'boolean' ? featured : undefined
  })
  const list = await publicGetList('/public/people/', params)
  return list.map(x => ({ ...x, avatar: normalizeMediaUrl(x.avatar) }))
}

export async function getPublications({ year, q, page = 1, pageSize = 20, locale = defaultLocale } = {}) {
  const params = buildQueryParams({
    page,
    page_size: pageSize,
    locale,
    year,
    q
  })
  const list = await publicGetList('/public/publications/', params)
  return list.map(x => ({ ...x, pdfLink: normalizeMediaUrl(x.pdfLink) }))
}

export async function getProjects({ status, featured, page = 1, pageSize = 12, locale = defaultLocale } = {}) {
  const params = buildQueryParams({
    page,
    page_size: pageSize,
    locale,
    status,
    featured: typeof featured === 'boolean' ? featured : undefined
  })
  const list = await publicGetList('/public/projects/', params)
  return list.map(x => ({ ...x, image: normalizeMediaUrl(x.image) }))
}

export async function getPatents({ status, page = 1, pageSize = 20, locale = defaultLocale } = {}) {
  const params = buildQueryParams({
    page,
    page_size: pageSize,
    locale,
    status
  })
  return publicGetList('/public/patents/', params)
}

export async function getAbout({ locale = defaultLocale } = {}) {
  try {
    const res = await apiClient.get('/public/about/', { params: buildQueryParams({ locale }) })
    const data = res.data || {}
    if (Array.isArray(data?.milestones)) data.milestones = data.milestones.map(m => ({ ...m, image: normalizeMediaUrl(m.image) }))
    if (Array.isArray(data?.facilities)) data.facilities = data.facilities.map(f => ({ ...f, image: normalizeMediaUrl(f.image) }))
    if (data?.intro?.image) data.intro = { ...data.intro, image: normalizeMediaUrl(data.intro.image) }
    return data
  } catch {
    return null
  }
}

export async function getHomeConfig({ locale = defaultLocale } = {}) {
  try {
    const res = await apiClient.get('/public/home/', { params: buildQueryParams({ locale }) })
    const data = res.data || {}
    if (Array.isArray(data?.slides)) data.slides = data.slides.map(s => ({ ...s, image: normalizeMediaUrl(s.image) }))
    if (Array.isArray(data?.directions)) data.directions = data.directions.map(d => ({ ...d, image: normalizeMediaUrl(d.image) }))
    if (Array.isArray(data?.featuredProjects)) data.featuredProjects = data.featuredProjects.map(p => ({ ...p, image: normalizeMediaUrl(p.image) }))
    return data
  } catch {
    return null
  }
}
