<template>
  <view class="page">
    <view class="kb-card card">
      <text class="kb-title title">{{ currentChild?.nickname || '孩子' }}的训练报告</text>
      <text class="subtitle">对照旧项目保留能力分析、训练日历、熟练度分析和 VIP 建议区块。</text>
    </view>

    <view class="kb-card card">
      <view class="section-head">
        <text class="kb-title section-title">能力分析</text>
        <text class="kb-tag kb-tag--warning vip-tag">{{ appStore.isVip ? 'VIP 已解锁' : 'VIP 专属增强' }}</text>
      </view>
      <view class="radar-grid" :class="{ locked: !appStore.isVip }">
        <view class="metric-box">
          <text class="metric-label">体能</text>
          <text class="metric-score">{{ fitnessAverage }}分</text>
          <text class="metric-desc">移动 / 稳定 / 协调</text>
        </view>
        <view class="metric-box">
          <text class="metric-label">篮球</text>
          <text class="metric-score green">{{ basketballAverage }}分</text>
          <text class="metric-desc">球感 / 控球 / 投篮</text>
        </view>
      </view>
      <button v-if="!appStore.isVip" class="kb-btn kb-btn--primary upgrade-btn" @click="goSettings">
        升级查看完整雷达图
      </button>
    </view>

    <view class="kb-card card">
      <view class="section-head">
        <text class="kb-title section-title">训练日历</text>
        <view class="month-switcher">
          <text class="month-btn" @click="switchMonth(-1)"><</text>
          <text class="month-label">{{ formatMonthLabel(currentMonth) }}</text>
          <text class="month-btn" @click="switchMonth(1)">></text>
        </view>
      </view>
      <view class="week-row">
        <text v-for="day in weekdays" :key="day" class="week-item">{{ day }}</text>
      </view>
      <view class="calendar-grid">
        <view
          v-for="day in calendarCells"
          :key="day.key"
          class="calendar-cell"
          :class="{ active: day.hasTraining }"
          @click="openCalendarDay(day)"
        >
          <text class="calendar-day">{{ day.label }}</text>
          <text v-if="day.hasTraining" class="calendar-mark">{{ day.trainingType === 'fitness' ? '体' : '篮' }}</text>
        </view>
      </view>
      <text v-if="!calendarRecords.length" class="empty-text">当月暂无训练记录</text>
    </view>

    <view class="kb-card card">
      <text class="kb-title section-title">熟练度分析</text>
      <scroll-view class="filter-scroll" scroll-x>
        <view class="filter-row">
          <text
            v-for="filter in filters"
            :key="filter.value"
            class="kb-tag filter-chip"
            :class="{ active: starFilter === filter.value }"
            @click="starFilter = filter.value"
          >
            {{ filter.label }}
          </text>
        </view>
      </scroll-view>
      <view
        v-for="item in filteredProjects"
        :key="item.id"
        class="project-row"
        @click="openProjectDetail(item.id)"
      >
        <view class="project-main">
          <text class="project-name">{{ item.name }}</text>
          <text class="project-meta">训练 {{ item.training_count }} 次 · 最近 {{ item.last_score || 0 }} 分</text>
        </view>
        <text class="project-stars">{{ renderStars(item.star_level) }}</text>
      </view>
    </view>

    <view class="kb-card card">
      <text class="kb-title section-title">后续建议</text>
      <view class="advice-box" :class="{ locked: !appStore.isVip }">
        <text class="advice-title">需要加强</text>
        <text class="advice-text">稳定能力、投篮手感和连续控球节奏还可以继续提升。</text>
      </view>
      <view class="advice-box" :class="{ locked: !appStore.isVip }">
        <text class="advice-title">重点训练</text>
        <text class="advice-text">建议优先练习单脚站立、原地连续拍球和墙面定点投准。</text>
      </view>
      <view class="advice-box" :class="{ locked: !appStore.isVip }">
        <text class="advice-title">鼓励话术</text>
        <text class="advice-text">你今天控球节奏比上次更稳，继续保持，已经越来越像小球员了。</text>
      </view>
      <button v-if="!appStore.isVip" class="kb-btn kb-btn--primary upgrade-btn" @click="goSettings">
        升级解锁完整建议
      </button>
    </view>

    <button class="kb-btn kb-btn--primary share-btn" @click="shareReport">生成分享报告</button>
  </view>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useAppStore } from '@/stores/app'
import { formatMonthLabel } from '@/utils/app-data'
import { getAssessmentRadar, getLessonDetail, listLessons, listTrainingItems } from '@/api/kid-basketball'

const appStore = useAppStore()
const weekdays = ['日', '一', '二', '三', '四', '五', '六']
const filters = [
  { label: '全部', value: null },
  { label: '★★★★★', value: 5 },
  { label: '★★★★☆', value: 4 },
  { label: '★★★☆☆', value: 3 }
]

const currentMonth = ref(new Date())
const starFilter = ref(null)
const radarData = ref({ fitness: [], basketball: [] })
const projectSummaries = ref([])
const calendarRecords = ref([])
const lessonIdByDate = ref({})

const currentChild = computed(() => appStore.currentChild)
const fitnessAverage = computed(() =>
  Math.round(
    radarData.value.fitness.reduce((sum, item) => sum + item.value, 0) /
      Math.max(radarData.value.fitness.length, 1)
  )
)
const basketballAverage = computed(() =>
  Math.round(
    radarData.value.basketball.reduce((sum, item) => sum + item.value, 0) /
      Math.max(radarData.value.basketball.length, 1)
  )
)

const calendarCells = computed(() => {
  const year = currentMonth.value.getFullYear()
  const month = currentMonth.value.getMonth()
  const firstDay = new Date(year, month, 1).getDay()
  const daysInMonth = new Date(year, month + 1, 0).getDate()
  const cells = []
  for (let index = 0; index < firstDay; index += 1) {
    cells.push({ key: `empty-${index}`, label: '', hasTraining: false, trainingType: '' })
  }
  for (let day = 1; day <= daysInMonth; day += 1) {
    const date = `${year}-${String(month + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`
    const matched = calendarRecords.value.find((item) => item.date === date)
    cells.push({
      key: date,
      label: String(day),
      hasTraining: Boolean(matched?.hasTraining),
      trainingType: matched?.trainingType || ''
    })
  }
  return cells
})

const filteredProjects = computed(() => {
  if (!starFilter.value) {
    return projectSummaries.value
  }
  return projectSummaries.value.filter((item) => item.star_level === starFilter.value)
})

const ensureAuth = () => {
  if (!appStore.isAuthenticated) {
    uni.reLaunch({ url: '/pages/login/index' })
    return false
  }
  return true
}

const buildRadarData = (radar) => ({
  fitness: [
    { name: '移动', value: Number(radar?.physical?.speed || 0) },
    { name: '稳定', value: Number(radar?.physical?.balance || 0) },
    { name: '协调', value: Number(radar?.physical?.coordination || 0) }
  ],
  basketball: [
    { name: '球感', value: Number(radar?.basketball?.passing || 0) },
    { name: '控球', value: Number(radar?.basketball?.dribbling || 0) },
    { name: '投篮', value: Number(radar?.basketball?.shooting || 0) }
  ]
})

const refreshPage = async () => {
  if (!ensureAuth()) return

  try {
    await appStore.refreshChildrenFromApi()
  } catch (error) {
    return
  }

  const childId = appStore.currentChildId
  if (!childId) {
    radarData.value = { fitness: [], basketball: [] }
    projectSummaries.value = []
    calendarRecords.value = []
    lessonIdByDate.value = {}
    return
  }

  try {
    const radar = await getAssessmentRadar(childId)
    radarData.value = buildRadarData(radar)
  } catch (error) {
    radarData.value = { fitness: [], basketball: [] }
  }

  let itemsMap = new Map()
  try {
    const items = await listTrainingItems()
    itemsMap = new Map((Array.isArray(items) ? items : []).map((item) => [String(item.item_id), item]))
  } catch (error) {
    itemsMap = new Map()
  }

  let lessons = []
  try {
    const res = await listLessons({ childId, limit: 200, offset: 0 })
    lessons = Array.isArray(res) ? res : []
  } catch (error) {
    lessons = []
  }

  const year = currentMonth.value.getFullYear()
  const month = currentMonth.value.getMonth() + 1
  const monthPrefix = `${year}-${String(month).padStart(2, '0')}-`
  const monthLessons = lessons.filter((lesson) => String(lesson.lesson_date || '').startsWith(monthPrefix))

  const monthDetails = await Promise.all(
    monthLessons.map(async (lesson) => {
      try {
        const detail = await getLessonDetail(lesson.lesson_id)
        return { lesson, detail }
      } catch (error) {
        return { lesson, detail: null }
      }
    })
  )

  const nextLessonIdByDate = {}
  calendarRecords.value = monthDetails.map(({ lesson, detail }) => {
    const sessions = Array.isArray(detail?.items) ? detail.items : []
    const hasPhysical = sessions.some((item) => String(item.category || '').toLowerCase() === 'physical')
    nextLessonIdByDate[lesson.lesson_date] = lesson.lesson_id
    return {
      date: lesson.lesson_date,
      hasTraining: true,
      trainingType: hasPhysical ? 'fitness' : 'basketball'
    }
  })
  lessonIdByDate.value = nextLessonIdByDate

  const summaryTargets = lessons.slice(0, 60)
  const summaryDetails = await Promise.all(
    summaryTargets.map(async (lesson) => {
      try {
        const detail = await getLessonDetail(lesson.lesson_id)
        return { lesson, detail }
      } catch (error) {
        return { lesson, detail: null }
      }
    })
  )

  const projectMap = new Map()
  summaryDetails.forEach(({ detail, lesson }) => {
    const sessions = Array.isArray(detail?.items) ? detail.items : []
    sessions.forEach((session) => {
      const itemId = String(session.item_id)
      if (!projectMap.has(itemId)) {
        const fromCatalog = itemsMap.get(itemId)
        projectMap.set(itemId, {
          id: itemId,
          name: session.item_name || fromCatalog?.name || itemId,
          category: session.category || fromCatalog?.category || '',
          difficulty: Number(String(session.level || fromCatalog?.level || 'L1').replace('L', '')) || 1,
          training_count: 0,
          total_score: 0,
          last_score: 0,
          star_level: 0,
          _last_date: ''
        })
      }

      const summary = projectMap.get(itemId)
      const score = Number(session.score || 0)
      summary.training_count += 1
      summary.total_score += score
      if (String(lesson.lesson_date) >= String(summary._last_date)) {
        summary._last_date = lesson.lesson_date
        summary.last_score = score
      }
      summary.star_level =
        summary.training_count > 0 ? Math.round(summary.total_score / summary.training_count / 20) : 0
    })
  })

  projectSummaries.value = Array.from(projectMap.values())
    .map((item) => {
      const { _last_date, ...rest } = item
      return rest
    })
    .sort((a, b) => b.training_count - a.training_count)
}

onMounted(() => {
  refreshPage()
})

const renderStars = (stars) => '★'.repeat(stars) + '☆'.repeat(Math.max(0, 5 - stars))

const switchMonth = (step) => {
  currentMonth.value = new Date(
    currentMonth.value.getFullYear(),
    currentMonth.value.getMonth() + step,
    1
  )
  refreshPage()
}

const openCalendarDay = (day) => {
  if (!day.hasTraining) {
    return
  }
  const lessonId = lessonIdByDate.value[day.key]
  if (!lessonId) return
  uni.navigateTo({ url: `/pages/day-training/index?lessonId=${lessonId}` })
}

const openProjectDetail = (itemId) => {
  uni.navigateTo({ url: `/pages/project-detail/index?itemId=${itemId}` })
}

const goSettings = () => {
  uni.switchTab({ url: '/pages/settings/index' })
}

const shareReport = () => {
  uni.showToast({ title: '分享报告已生成', icon: 'success' })
}
</script>

<style scoped>
.page {
  min-height: 100vh;
  padding: 24rpx;
  background: var(--kb-color-page-bg);
}

.card {
  margin-bottom: 24rpx;
  padding: 28rpx;
}

.title,
.section-title {
  font-size: 32rpx;
}

.subtitle,
.empty-text,
.metric-desc,
.project-meta,
.advice-text {
  display: block;
  margin-top: 10rpx;
  color: var(--kb-color-subtext);
  line-height: 1.6;
  font-size: 24rpx;
}

.section-head,
.month-switcher,
.project-row {
  display: flex;
  align-items: center;
}

.section-head {
  justify-content: space-between;
  margin-bottom: 16rpx;
}

.vip-tag {
  flex-shrink: 0;
}

.radar-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16rpx;
}

.metric-box,
.advice-box {
  padding: 22rpx;
  border-radius: 22rpx;
  background: #fbf7f2;
}

.metric-label,
.advice-title,
.project-name {
  display: block;
  font-size: 26rpx;
  font-weight: 600;
}

.metric-score {
  display: block;
  margin-top: 12rpx;
  color: var(--kb-color-brand);
  font-size: 42rpx;
  font-weight: 700;
}

.metric-score.green {
  color: #2f9960;
}

.locked {
  opacity: 0.5;
  filter: blur(3rpx);
}

.upgrade-btn,
.share-btn {
  margin-top: 20rpx;
}

.month-switcher {
  gap: 14rpx;
}

.month-btn {
  width: 46rpx;
  height: 46rpx;
  border-radius: 50%;
  background: #f7f1ea;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
}

.month-label {
  min-width: 150rpx;
  text-align: center;
  font-size: 24rpx;
}

.week-row,
.calendar-grid {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  gap: 8rpx;
}

.week-item,
.calendar-day,
.calendar-mark {
  text-align: center;
  font-size: 22rpx;
}

.week-item {
  color: var(--kb-color-subtext);
}

.calendar-grid {
  margin-top: 12rpx;
}

.calendar-cell {
  min-height: 86rpx;
  border-radius: 18rpx;
  background: #faf7f4;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.calendar-cell.active {
  background: #fff1e7;
}

.calendar-mark {
  margin-top: 6rpx;
  color: var(--kb-color-brand);
}

.filter-scroll {
  width: 100%;
  white-space: nowrap;
}

.filter-row {
  display: inline-flex;
  gap: 14rpx;
  margin: 16rpx 0 10rpx;
}

.filter-chip {
  padding: 10rpx 20rpx;
}

.filter-chip.active {
  background: var(--kb-color-brand);
  color: #fff;
}

.project-row {
  justify-content: space-between;
  padding: 20rpx 0;
}

.project-row + .project-row {
  border-top: 1rpx solid var(--kb-color-border);
}

.project-main {
  flex: 1;
}

.project-stars {
  color: #e8ab17;
  font-size: 24rpx;
}
</style>
