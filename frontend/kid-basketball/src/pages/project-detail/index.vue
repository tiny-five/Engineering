<template>
  <view class="page">
    <view class="card">
      <text class="title">{{ project.name }}</text>
      <text class="subtitle">训练 {{ project.total_training_count }} 次 · 平均 {{ project.avg_score }} 分</text>
      <view class="stats-row">
        <view class="stat-box">
          <text class="stat-value">{{ project.difficulty }}</text>
          <text class="stat-label">难度</text>
        </view>
        <view class="stat-box">
          <text class="stat-value">{{ project.star_level }}</text>
          <text class="stat-label">星级</text>
        </view>
        <view class="stat-box">
          <text class="stat-value">{{ project.total_training_count }}</text>
          <text class="stat-label">次数</text>
        </view>
      </view>
    </view>

    <view class="card">
      <text class="section-title">时间轴分析</text>
      <view v-if="project.history.length" class="timeline">
        <view v-for="item in project.history" :key="item.id" class="timeline-row">
          <view class="timeline-dot"></view>
          <view class="timeline-main">
            <text class="timeline-date">{{ formatDisplayDate(item.date) }}</text>
            <text class="timeline-score">评分 {{ item.score }} 分 · {{ renderStars(item.rating) }}</text>
          </view>
        </view>
      </view>
      <text v-else class="empty-text">暂无历史评分数据</text>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { useAppStore } from '@/stores/app'
import { formatDisplayDate } from '@/utils/app-data'
import { onPageLoad } from '@/utils/h5-page'
import { getLessonDetail, listLessons, listTrainingItems } from '@/api/kid-basketball'

const appStore = useAppStore()
const project = ref({
  name: '训练项目',
  total_training_count: 0,
  avg_score: 0,
  difficulty: 1,
  star_level: 0,
  history: []
})

const ensureAuth = () => {
  if (!appStore.isAuthenticated) {
    uni.reLaunch({ url: '/pages/login/index' })
    return false
  }
  return true
}

onPageLoad(async (options) => {
  if (!ensureAuth()) return

  const itemId = options?.itemId
  if (!itemId) return

  try {
    await appStore.refreshChildrenFromApi()
  } catch (error) {
    return
  }

  const childId = appStore.currentChildId
  if (!childId) return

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

  const details = await Promise.all(
    lessons.map(async (lesson) => {
      try {
        const detail = await getLessonDetail(lesson.lesson_id)
        return { lesson, detail }
      } catch (error) {
        return { lesson, detail: null }
      }
    })
  )

  const history = []
  let totalScore = 0
  let totalCount = 0
  let lastScore = 0
  let lastDate = ''
  let difficulty = 1
  let name = itemsMap.get(String(itemId))?.name || '训练项目'

  details.forEach(({ lesson, detail }) => {
    const sessions = Array.isArray(detail?.items) ? detail.items : []
    sessions
      .filter((session) => String(session.item_id) === String(itemId))
      .forEach((session) => {
        const score = Number(session.score || 0)
        const date = lesson.lesson_date
        history.push({
          id: `${lesson.lesson_id}-${itemId}-${session.session_id}`,
          date,
          score,
          rating: Number(session.star_level || 0)
        })
        totalScore += score
        totalCount += 1
        if (String(date) >= String(lastDate)) {
          lastDate = date
          lastScore = score
        }
        if (session.item_name) {
          name = session.item_name
        }
        const level = session.level || itemsMap.get(String(itemId))?.level || 'L1'
        difficulty = Number(String(level).replace('L', '')) || difficulty
      })
  })

  history.sort((a, b) => String(b.date).localeCompare(String(a.date)))
  const avgScore = totalCount > 0 ? Math.round(totalScore / totalCount) : 0
  const starLevel = totalCount > 0 ? Math.round(avgScore / 20) : 0

  project.value = {
    name,
    total_training_count: totalCount,
    avg_score: avgScore,
    difficulty,
    star_level: starLevel,
    history
  }
})

const renderStars = (stars) => '★'.repeat(stars) + '☆'.repeat(Math.max(0, 5 - stars))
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
  background: #fff;
  border-radius: 28rpx;
  box-shadow: 0 12rpx 36rpx rgba(50, 35, 18, 0.06);
}

.title,
.section-title {
  display: block;
  font-size: 32rpx;
  font-weight: 700;
}

.subtitle,
.timeline-date,
.timeline-score,
.empty-text,
.stat-label {
  display: block;
  margin-top: 10rpx;
  color: var(--kb-color-subtext);
  line-height: 1.6;
  font-size: 24rpx;
}

.stats-row {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16rpx;
  margin-top: 20rpx;
}

.stat-box {
  padding: 20rpx;
  border-radius: 22rpx;
  background: #fbf6f1;
  text-align: center;
}

.stat-value {
  display: block;
  font-size: 38rpx;
  font-weight: 700;
  color: var(--kb-color-brand);
}

.timeline {
  margin-top: 18rpx;
}

.timeline-row {
  display: flex;
  align-items: flex-start;
}

.timeline-row + .timeline-row {
  margin-top: 18rpx;
}

.timeline-dot {
  width: 20rpx;
  height: 20rpx;
  margin-top: 10rpx;
  border-radius: 50%;
  background: var(--kb-color-brand);
}

.timeline-main {
  flex: 1;
  margin-left: 18rpx;
  padding-bottom: 18rpx;
  border-bottom: 1rpx solid var(--kb-color-border);
}
</style>
