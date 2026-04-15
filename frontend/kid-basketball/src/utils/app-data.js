const HISTORY_KEY = 'kb_history_records_v1'

export const DEFAULT_CHILDREN = [
  {
    id: 1,
    nickname: '小宇',
    birthday: '2019-06-12',
    gender: 'male',
    level: 'L2',
    avatar: 'U'
  },
  {
    id: 2,
    nickname: '朵朵',
    birthday: '2020-01-08',
    gender: 'female',
    level: 'L1',
    avatar: 'D'
  }
]

export const VISIT_RECORDS = [
  { date: '2026-04-12 19:20', member_name: '妈妈', action: '查看训练报告并分享给家人' },
  { date: '2026-04-11 20:03', member_name: '爸爸', action: '完成今日训练并上传练习视频' },
  { date: '2026-04-10 18:44', member_name: '外公', action: '浏览项目库，查看动作示例' }
]

export const VIP_BENEFITS = [
  '完整能力雷达图',
  '个性化训练建议',
  '一键生成今日训练计划',
  '训练集锦与分享能力'
]

export const PROTOCOL_LINKS = {
  privacy: 'https://kid-basketball.com/legal/privacy-policy',
  user: 'https://kid-basketball.com/legal/user-agreement',
  guardian: 'https://kid-basketball.com/legal/guardian-agreement'
}

const TRAINING_CATALOG = [
  {
    item_id: 'warmup-balance-run',
    name: '小步跑热身',
    category: 'warmup',
    sub_category: 'warmup',
    icon: 'RUN',
    level: 'L1',
    duration_minutes: 3,
    stars: 3,
    description: '用轻快节奏唤醒身体，准备进入训练状态。',
    key_points: ['膝盖轻抬', '手脚协调摆动', '保持轻松呼吸'],
    common_mistakes: ['起步太快', '低头看地面'],
    safety_tips: ['前方留出活动空间', '避免地面湿滑'],
    abilities: ['协调性', '节奏感']
  },
  {
    item_id: 'physical-single-leg',
    name: '单脚站立挑战',
    category: 'physical',
    sub_category: 'physical',
    icon: 'FIT',
    level: 'L2',
    duration_minutes: 4,
    stars: 4,
    description: '提升稳定性和平衡能力。',
    key_points: ['核心收紧', '双手打开帮助平衡', '目视前方'],
    common_mistakes: ['身体左右晃动过大', '脚尖用力过猛'],
    safety_tips: ['旁边可放软垫', '家长在一侧保护'],
    abilities: ['平衡力', '稳定性']
  },
  {
    item_id: 'ball-pound-dribble',
    name: '原地连续拍球',
    category: 'ball',
    sub_category: 'dribble',
    icon: 'BALL',
    level: 'L2',
    duration_minutes: 6,
    stars: 4,
    description: '培养基础球感和手部控制。',
    key_points: ['手腕发力', '眼睛看前方', '控制拍球高度'],
    common_mistakes: ['大力砸球', '身体过度前倾'],
    safety_tips: ['使用儿童篮球', '远离易碎物品'],
    abilities: ['球感', '控球']
  },
  {
    item_id: 'shoot-wall-target',
    name: '墙面定点投准',
    category: 'shoot',
    sub_category: 'shoot',
    icon: 'SHOT',
    level: 'L2',
    duration_minutes: 5,
    stars: 3,
    description: '建立基础出手手感和目标意识。',
    key_points: ['肘部对准目标', '轻轻拨球', '投后保持手型'],
    common_mistakes: ['用力过猛', '出手方向偏斜'],
    safety_tips: ['与墙面保持安全距离', '避免旁人经过'],
    abilities: ['投篮手感', '专注力']
  },
  {
    item_id: 'game-color-react',
    name: '颜色反应游戏',
    category: 'game',
    sub_category: 'game',
    icon: 'GAME',
    level: 'L1',
    duration_minutes: 4,
    stars: 3,
    description: '在游戏中训练反应和听指令。',
    key_points: ['听清口令再启动', '快速找到目标颜色'],
    common_mistakes: ['抢跑', '动作过大失去平衡'],
    safety_tips: ['障碍物提前清理', '动作结束后及时站稳'],
    abilities: ['反应力', '听觉专注']
  },
  {
    item_id: 'cooldown-breathing',
    name: '抱球深呼吸',
    category: 'cooldown',
    sub_category: 'cooldown',
    icon: 'COOL',
    level: 'L1',
    duration_minutes: 2,
    stars: 2,
    description: '帮助训练后平稳呼吸、放松身体。',
    key_points: ['慢慢吸气', '肩膀放松', '动作柔和'],
    common_mistakes: ['呼吸太急', '含胸驼背'],
    safety_tips: ['动作舒缓即可', '感到不适立即停止'],
    abilities: ['放松恢复']
  }
]

const DEFAULT_HISTORY = [
  {
    recordId: '401',
    date: '2026-04-12',
    title: '今日综合训练',
    total_rating: 4,
    duration_minutes: 18,
    items: [
      { item_id: 'warmup-balance-run', result: '完成 3 轮', rating: 4, duration_seconds: 180 },
      { item_id: 'physical-single-leg', result: '单脚保持 12 秒', rating: 4, duration_seconds: 240 },
      { item_id: 'ball-pound-dribble', result: '连续拍球 16 次', rating: 5, duration_seconds: 360 },
      { item_id: 'cooldown-breathing', result: '完成放松', rating: 3, duration_seconds: 120 }
    ]
  },
  {
    recordId: '395',
    date: '2026-04-10',
    title: '球感加强训练',
    total_rating: 4,
    duration_minutes: 16,
    items: [
      { item_id: 'warmup-balance-run', result: '完成 2 轮', rating: 3, duration_seconds: 180 },
      { item_id: 'ball-pound-dribble', result: '连续拍球 12 次', rating: 4, duration_seconds: 360 },
      { item_id: 'shoot-wall-target', result: '命中 6 次', rating: 3, duration_seconds: 300 },
      { item_id: 'cooldown-breathing', result: '完成放松', rating: 3, duration_seconds: 120 }
    ]
  },
  {
    recordId: '388',
    date: '2026-04-07',
    title: '体能与反应训练',
    total_rating: 3,
    duration_minutes: 15,
    items: [
      { item_id: 'warmup-balance-run', result: '完成 2 轮', rating: 3, duration_seconds: 180 },
      { item_id: 'physical-single-leg', result: '单脚保持 8 秒', rating: 3, duration_seconds: 240 },
      { item_id: 'game-color-react', result: '完成 5 轮指令', rating: 4, duration_seconds: 240 },
      { item_id: 'cooldown-breathing', result: '完成放松', rating: 3, duration_seconds: 120 }
    ]
  }
]

const iconLabelMap = {
  RUN: '热身',
  FIT: '体能',
  BALL: '球感',
  SHOT: '投篮',
  GAME: '游戏',
  COOL: '放松'
}

const readJson = (key, fallback) => {
  try {
    const value = uni.getStorageSync(key)
    if (!value) {
      return fallback
    }
    if (typeof value === 'string') {
      return JSON.parse(value)
    }
    return value
  } catch (error) {
    return fallback
  }
}

const writeJson = (key, value) => {
  uni.setStorageSync(key, JSON.stringify(value))
}

const withCatalogData = (recordItem) => {
  const catalogItem = TRAINING_CATALOG.find((item) => item.item_id === recordItem.item_id)
  return {
    ...catalogItem,
    ...recordItem,
    name: catalogItem?.name || '训练项目',
    category: catalogItem?.category || recordItem.category || 'training',
    icon: catalogItem?.icon || 'BALL'
  }
}

export const getTrainingCatalog = () => TRAINING_CATALOG.map((item) => ({ ...item }))

export const getTrainingItem = (itemId) =>
  TRAINING_CATALOG.find((item) => item.item_id === itemId) || null

export const getDefaultPlanItems = () => {
  const itemIds = [
    'warmup-balance-run',
    'physical-single-leg',
    'ball-pound-dribble',
    'cooldown-breathing'
  ]
  return itemIds.map((itemId) => getTrainingItem(itemId)).filter(Boolean)
}

export const getSelectedPlanItems = (selectedItemIds = []) => {
  if (!Array.isArray(selectedItemIds) || selectedItemIds.length === 0) {
    return []
  }
  return selectedItemIds
    .map((itemId) => getTrainingItem(itemId))
    .filter(Boolean)
}

export const getHistoryRecords = () => {
  const stored = readJson(HISTORY_KEY, null)
  if (Array.isArray(stored) && stored.length) {
    return stored
  }
  writeJson(HISTORY_KEY, DEFAULT_HISTORY)
  return DEFAULT_HISTORY
}

export const saveHistoryRecords = (records) => {
  writeJson(HISTORY_KEY, records)
}

export const appendHistoryRecord = ({ title, items }) => {
  const enrichedItems = items.map((item, index) => {
    const catalogItem = getTrainingItem(item.item_id || item.id)
    const durationMinutes = Number(item.duration_minutes || catalogItem?.duration_minutes || 3)
    return {
      item_id: catalogItem?.item_id || item.item_id || item.id,
      result: item.result || `完成 ${Math.max(6, 8 + index * 2)} 次`,
      rating: item.rating || Math.max(3, Math.min(5, catalogItem?.stars || 4)),
      duration_seconds: durationMinutes * 60
    }
  })
  const totalRating = Math.round(
    enrichedItems.reduce((sum, item) => sum + item.rating, 0) / Math.max(enrichedItems.length, 1)
  )
  const durationMinutes = Math.max(
    1,
    Math.round(enrichedItems.reduce((sum, item) => sum + item.duration_seconds, 0) / 60)
  )
  const nextRecord = {
    recordId: String(Date.now()),
    date: new Date().toISOString().slice(0, 10),
    title: title || '今日训练项目',
    total_rating: totalRating,
    duration_minutes: durationMinutes,
    items: enrichedItems
  }
  const nextRecords = [nextRecord, ...getHistoryRecords()]
  saveHistoryRecords(nextRecords)
  return nextRecord
}

export const getTrainingHistoryCards = () =>
  getHistoryRecords().map((record) => ({
    recordId: record.recordId,
    date: record.date,
    title: record.title,
    total_rating: record.total_rating,
    exercises: record.items.map((item) => {
      const catalogItem = withCatalogData(item)
      return {
        name: catalogItem.name,
        icon: iconLabelMap[catalogItem.icon] || '训练',
        bestScore: item.result,
        rating: `${'★'.repeat(item.rating)}${'☆'.repeat(Math.max(0, 5 - item.rating))}`
      }
    })
  }))

export const getDayTrainingDetail = (recordId) => {
  const record = getHistoryRecords().find((item) => String(item.recordId) === String(recordId))
  if (!record) {
    return null
  }
  return {
    ...record,
    items: record.items.map((item) => withCatalogData(item))
  }
}

export const getCalendarRecords = (year, month) =>
  getHistoryRecords()
    .filter((record) => {
      const date = new Date(record.date)
      return date.getFullYear() === year && date.getMonth() + 1 === month
    })
    .map((record) => ({
      date: record.date,
      hasTraining: true,
      trainingType: record.items.some((item) => ['physical', 'game'].includes(withCatalogData(item).category))
        ? 'fitness'
        : 'basketball'
    }))

export const getRadarData = () => ({
  fitness: [
    { name: '移动', value: 78 },
    { name: '稳定', value: 74 },
    { name: '协调', value: 81 }
  ],
  basketball: [
    { name: '球感', value: 84 },
    { name: '控球', value: 79 },
    { name: '投篮', value: 72 }
  ]
})

export const getProjectSummaries = () => {
  const projectMap = new Map()
  getHistoryRecords().forEach((record) => {
    record.items.forEach((item) => {
      const enriched = withCatalogData(item)
      if (!projectMap.has(enriched.item_id)) {
        projectMap.set(enriched.item_id, {
          id: enriched.item_id,
          name: enriched.name,
          category: enriched.category,
          difficulty: Number(String(enriched.level || 'L1').replace('L', '')) || 1,
          training_count: 0,
          total_score: 0,
          last_score: 0,
          star_level: 0
        })
      }
      const summary = projectMap.get(enriched.item_id)
      const score = enriched.rating * 20
      summary.training_count += 1
      summary.total_score += score
      summary.last_score = score
      summary.star_level = Math.round(summary.total_score / summary.training_count / 20)
    })
  })
  return Array.from(projectMap.values()).sort((a, b) => b.training_count - a.training_count)
}

export const getProjectDetail = (itemId) => {
  const summary =
    getProjectSummaries().find((item) => item.id === itemId) || {
      id: itemId,
      name: getTrainingItem(itemId)?.name || '训练项目',
      difficulty: 1,
      star_level: 0,
      training_count: 0,
      last_score: 0
    }
  const history = getHistoryRecords()
    .map((record) => {
      const matchedItem = record.items.find((item) => item.item_id === itemId)
      if (!matchedItem) {
        return null
      }
      return {
        id: `${record.recordId}-${itemId}`,
        date: record.date,
        score: matchedItem.rating * 20,
        rating: matchedItem.rating
      }
    })
    .filter(Boolean)
  const avgScore =
    history.length > 0
      ? Math.round(history.reduce((sum, item) => sum + item.score, 0) / history.length)
      : 0
  return {
    id: summary.id,
    name: summary.name,
    difficulty: summary.difficulty,
    star_level: summary.star_level,
    total_training_count: summary.training_count,
    avg_score: avgScore,
    history
  }
}

export const getAgeLabel = (birthday) => {
  if (!birthday) {
    return ''
  }
  const birth = new Date(birthday)
  const now = new Date()
  let age = now.getFullYear() - birth.getFullYear()
  const monthDiff = now.getMonth() - birth.getMonth()
  if (monthDiff < 0 || (monthDiff === 0 && now.getDate() < birth.getDate())) {
    age -= 1
  }
  return age > 0 ? `${age}岁` : '不满1岁'
}

export const formatDisplayDate = (dateString) => {
  const date = new Date(dateString)
  if (Number.isNaN(date.getTime())) {
    return dateString
  }
  const weekdays = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
  return `${date.getMonth() + 1}月${date.getDate()}日 ${weekdays[date.getDay()]}`
}

export const formatMonthLabel = (date) => `${date.getFullYear()}年${date.getMonth() + 1}月`
