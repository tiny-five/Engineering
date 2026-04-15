import request from '@/utils/request'

let trainingItemsCache = null
let trainingItemsCacheAt = 0

const CACHE_TTL_MS = 60 * 1000

const now = () => Date.now()

const getInitialAvatar = (nickname) => {
  const text = String(nickname || '').trim()
  if (!text) {
    return 'U'
  }
  return text.slice(0, 1).toUpperCase()
}

const normalizeChild = (child) => ({
  ...child,
  avatar: child.avatar || getInitialAvatar(child.nickname),
  level: child.level || 'L0'
})

const categoryToIcon = (category) => {
  const value = String(category || '').toLowerCase()
  if (value === 'warmup') return '热身'
  if (value === 'physical') return '体能'
  if (value === 'ball') return '球感'
  if (value === 'shoot') return '投篮'
  if (value === 'game') return '游戏'
  if (value === 'cooldown') return '放松'
  return '训练'
}

const estimateDurationMinutes = (level, category) => {
  const base = category === 'cooldown' ? 2 : category === 'warmup' ? 3 : 5
  const numeric = Number(String(level || '').replace('L', '')) || 1
  return Math.min(8, Math.max(2, base + Math.max(0, numeric - 1)))
}

const normalizeTrainingItem = (item) => {
  const durationMinutes = estimateDurationMinutes(item.level, item.category)
  return {
    ...item,
    duration_minutes: item.duration_minutes || durationMinutes,
    icon: item.icon || categoryToIcon(item.category),
    description: item.intro_script || item.description || '点击查看训练说明',
    key_points: item.key_points || [],
    common_mistakes: item.common_mistakes || [],
    safety_tips: item.safety_tip ? [item.safety_tip] : item.safety_tips || []
  }
}

export const authLogin = async ({ phone, password }) =>
  request({
    url: '/api/v1/auth/login',
    method: 'POST',
    data: { phone, password }
  })

export const authMe = async () =>
  request({
    url: '/api/v1/auth/me',
    method: 'GET'
  })

export const getVipStatus = async () =>
  request({
    url: '/api/v1/vip/status',
    method: 'GET'
  })

export const listChildren = async () => {
  const items = await request({
    url: '/api/v1/children',
    method: 'GET'
  })
  return Array.isArray(items) ? items.map(normalizeChild) : []
}

export const createChild = async (payload) => {
  const res = await request({
    url: '/api/v1/children',
    method: 'POST',
    data: payload
  })
  return normalizeChild(res)
}

export const updateChild = async (childId, payload) => {
  const res = await request({
    url: `/api/v1/children/${childId}`,
    method: 'PUT',
    data: payload
  })
  return normalizeChild(res)
}

export const deleteChild = async (childId) =>
  request({
    url: `/api/v1/children/${childId}`,
    method: 'DELETE'
  })

export const listTrainingItems = async ({ category, level } = {}) => {
  const useCache = trainingItemsCache && now() - trainingItemsCacheAt < CACHE_TTL_MS
  if (useCache && !category && !level) {
    return trainingItemsCache
  }
  const params = {}
  if (category) params.category = category
  if (level) params.level = level
  const items = await request({
    url: '/api/v1/training/items',
    method: 'GET',
    data: params
  })
  const normalized = Array.isArray(items) ? items.map(normalizeTrainingItem) : []
  if (!category && !level) {
    trainingItemsCache = normalized
    trainingItemsCacheAt = now()
  }
  return normalized
}

export const getRecommendedLesson = async (childId) => {
  const res = await request({
    url: '/api/v1/training/lessons/recommended',
    method: 'GET',
    data: { child_id: childId }
  })
  const items = Array.isArray(res?.items) ? res.items.map(normalizeTrainingItem) : []
  return { ...res, items }
}

export const completeLesson = async (payload) =>
  request({
    url: '/api/v1/training/lessons/complete',
    method: 'POST',
    data: payload
  })

export const listLessons = async ({ childId, limit = 20, offset = 0 } = {}) =>
  request({
    url: '/api/v1/training/lessons',
    method: 'GET',
    data: { child_id: childId, limit, offset }
  })

export const getLessonDetail = async (lessonId) =>
  request({
    url: `/api/v1/training/lessons/${lessonId}`,
    method: 'GET'
  })

export const getDailyReport = async ({ childId, targetDate }) =>
  request({
    url: '/api/v1/reports/daily',
    method: 'GET',
    data: { child_id: childId, target_date: targetDate }
  })

export const getReportSummary = async (childId) =>
  request({
    url: '/api/v1/reports/summary',
    method: 'GET',
    data: { child_id: childId }
  })

export const getAssessmentRadar = async (childId) =>
  request({
    url: '/api/v1/assessment/radar',
    method: 'GET',
    data: { child_id: childId }
  })

export const listVisitRecords = async () => {
  const res = await request({
    url: '/api/v1/family/visit-records',
    method: 'GET'
  })
  const records = Array.isArray(res?.records) ? res.records : []
  return records
}

