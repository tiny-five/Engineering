<template>
  <view class="page">
    <view class="kb-card child-switcher" @click="showChildPicker = true">
      <view class="avatar">{{ currentChild?.avatar || 'U' }}</view>
      <view class="child-meta">
        <text class="child-name">{{ currentChild?.nickname || '选择孩子' }}</text>
        <text class="child-tip">点击切换孩子</text>
      </view>
      <text class="child-arrow">></text>
    </view>

    <view class="kb-card vip-banner">
      <view>
        <text class="kb-title vip-title">{{ appStore.isVip ? 'VIP 已开通' : '升级 VIP 解锁完整训练建议' }}</text>
        <text class="kb-subtitle vip-subtitle">
          {{ appStore.isVip ? '已解锁能力分析、自动生成训练和集锦能力' : '可查看雷达图、个性化建议与自动生成训练计划' }}
        </text>
      </view>
      <button class="kb-btn kb-btn--primary vip-btn" @click.stop="goSettings">
        {{ appStore.isVip ? '查看权益' : '立即升级' }}
      </button>
    </view>

    <view class="kb-card plan-card">
      <text class="kb-title section-title">今日训练</text>
      <view class="plan-grid">
        <view v-for="item in todayPlan" :key="item.item_id" class="plan-item">
          <text class="plan-icon">{{ item.icon }}</text>
          <text class="plan-name">{{ item.name }}</text>
          <text class="plan-meta">{{ item.duration_minutes }} 分钟</text>
        </view>
      </view>
      <button class="kb-btn kb-btn--primary start-btn" @click="startTodayTraining">开始今日训练</button>
      <button v-if="selectedPlan.length" class="kb-btn kb-btn--secondary secondary-btn" @click="startSelectedTraining">
        已选 {{ selectedPlan.length }} 个项目，按自定义计划开始
      </button>
    </view>

    <view class="kb-card quick-card">
      <view class="quick-item" @click="goLibrary">
        <text class="quick-title">项目库</text>
        <text class="quick-desc">添加项目并预览动作示例</text>
      </view>
      <view class="quick-item" @click="goReports">
        <text class="quick-title">训练日历</text>
        <text class="quick-desc">查看每次训练记录与得分</text>
      </view>
      <view class="quick-item" @click="goSettings">
        <text class="quick-title">设置</text>
        <text class="quick-desc">管理孩子、家庭成员和隐私设置</text>
      </view>
    </view>

    <view class="history-header">
      <text class="kb-title section-title">历史训练</text>
      <text class="section-link" @click="goReports">查看全部</text>
    </view>

    <view v-if="historyCards.length === 0" class="kb-card empty-card">
      <text class="kb-title empty-title">还没有训练记录</text>
      <text class="empty-text">先开始一次训练，报告和趋势会自动沉淀到这里。</text>
      <button class="kb-btn kb-btn--secondary outline-btn" @click="startTodayTraining">立即开始</button>
    </view>

    <view
      v-for="record in historyCards"
      v-else
      :key="record.lessonId"
      class="kb-card history-card"
      @click="openDayTraining(record.lessonId)"
    >
      <view class="history-top">
        <view>
          <text class="history-date">{{ formatDisplayDate(record.date) }}</text>
          <text class="history-title">{{ record.title }}</text>
        </view>
        <text class="history-link">详情 ></text>
      </view>
      <view v-for="exercise in record.exercises" :key="`${record.lessonId}-${exercise.name}`" class="exercise-row">
        <text class="exercise-icon">{{ exercise.icon }}</text>
        <text class="exercise-name">{{ exercise.name }}</text>
        <text class="exercise-score">{{ exercise.bestScore }}</text>
      </view>
    </view>

    <view v-if="showChildPicker" class="kb-mask mask" @click="showChildPicker = false">
      <view class="kb-sheet sheet" @click.stop>
        <text class="kb-title sheet-title">选择孩子</text>
        <view
          v-for="child in appStore.children"
          :key="child.id"
          class="sheet-row"
          :class="{ active: child.id === currentChild?.id }"
          @click="selectChild(child.id)"
        >
          <view class="sheet-avatar">{{ child.avatar }}</view>
          <view class="sheet-meta">
            <text class="sheet-name">{{ child.nickname }}</text>
            <text class="sheet-sub">{{ getAgeLabel(child.birthday) }} · {{ child.level || '未评级' }}</text>
          </view>
          <text v-if="child.id === currentChild?.id" class="sheet-check">已选</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useAppStore } from '@/stores/app'
import { getAgeLabel, formatDisplayDate } from '@/utils/app-data'
import { getRecommendedLesson, getLessonDetail, listLessons, listTrainingItems } from '@/api/kid-basketball'

const appStore = useAppStore()
const showChildPicker = ref(false)
const historyCards = ref([])
const trainingItems = ref([])
const todayPlan = ref([])

const currentChild = computed(() => appStore.currentChild)
const selectedPlan = computed(() => {
  const selected = new Set(appStore.selectedItemIds.map((id) => String(id)))
  return trainingItems.value.filter((item) => selected.has(String(item.item_id)))
})

const ensureAuth = () => {
  if (!appStore.isAuthenticated) {
    uni.reLaunch({ url: '/pages/login/index' })
    return false
  }
  return true
}

const renderStars = (stars) => `${'★'.repeat(stars)}${'☆'.repeat(Math.max(0, 5 - stars))}`

const refreshPage = async () => {
  if (!ensureAuth()) return

  try {
    await appStore.refreshChildrenFromApi()
    trainingItems.value = await listTrainingItems()

    const childId = appStore.currentChildId
    if (!childId) return

    const recommended = await getRecommendedLesson(childId)
    todayPlan.value = Array.isArray(recommended?.items) ? recommended.items : []

    const lessons = await listLessons({ childId, limit: 5, offset: 0 })
    const details = await Promise.all(
      (Array.isArray(lessons) ? lessons : []).map(async (lesson) => {
        try {
          const detail = await getLessonDetail(lesson.lesson_id)
          return { lesson, detail }
        } catch (error) {
          return { lesson, detail: null }
        }
      })
    )

    historyCards.value = details.map(({ lesson, detail }) => {
      const sessions = Array.isArray(detail?.items) ? detail.items : []
      const exercises = sessions.slice(0, 4).map((session) => ({
        name: session.item_name || session.item_id,
        icon: '训练',
        bestScore: `完成 ${session.repeat_completed}/${session.repeat_target}`,
        rating: renderStars(session.star_level || 0)
      }))
      return {
        lessonId: lesson.lesson_id,
        date: lesson.lesson_date,
        title: '训练记录',
        exercises
      }
    })
  } catch (error) {
    historyCards.value = []
  }
}

onMounted(() => {
  refreshPage()
})

const selectChild = (childId) => {
  appStore.setCurrentChildId(childId)
  showChildPicker.value = false
  refreshPage()
}

const startTodayTraining = () => {
  uni.navigateTo({ url: '/pages/lesson/index?lessonId=today' })
}

const startSelectedTraining = () => {
  uni.navigateTo({ url: '/pages/lesson/index?lessonId=selected' })
}

const goLibrary = () => {
  uni.switchTab({ url: '/pages/library/index' })
}

const goReports = () => {
  uni.switchTab({ url: '/pages/reports/index' })
}

const goSettings = () => {
  uni.switchTab({ url: '/pages/settings/index' })
}

const openDayTraining = (lessonId) => {
  uni.navigateTo({ url: `/pages/day-training/index?lessonId=${lessonId}` })
}
</script>

<style scoped>
.page {
  min-height: 100vh;
  padding: 24rpx;
  background: var(--kb-color-page-bg);
}

.child-switcher {
  display: flex;
  align-items: center;
  padding: 24rpx;
  margin-bottom: 24rpx;
}

.avatar,
.sheet-avatar {
  width: 84rpx;
  height: 84rpx;
  border-radius: 50%;
  background: #fff3e0;
  color: #d56629;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 34rpx;
  font-weight: 700;
}

.child-meta,
.sheet-meta {
  flex: 1;
  margin-left: 20rpx;
}

.child-name,
.sheet-name {
  display: block;
  font-size: 32rpx;
  font-weight: 600;
}

.child-tip,
.sheet-sub {
  display: block;
  margin-top: 6rpx;
  color: var(--kb-color-subtext);
  font-size: 24rpx;
}

.child-arrow,
.sheet-check,
.history-link,
.section-link {
  color: var(--kb-color-brand);
  font-size: 24rpx;
}

.vip-banner,
.plan-card,
.quick-card,
.empty-card,
.history-card {
  padding: 26rpx;
  margin-bottom: 24rpx;
}

.vip-title,
.section-title,
.history-date,
.empty-title {
  font-size: 30rpx;
}

.vip-subtitle,
.history-title,
.empty-text {
  font-size: 24rpx;
}

.vip-btn,
.start-btn,
.secondary-btn,
.outline-btn {
  margin-top: 20rpx;
}

.plan-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16rpx;
  margin-top: 18rpx;
}

.plan-item {
  padding: 22rpx;
  border-radius: 22rpx;
  background: #fbf6f1;
}

.plan-icon,
.exercise-icon {
  color: var(--kb-color-brand);
  font-size: 24rpx;
}

.plan-name,
.quick-title,
.history-title,
.exercise-name {
  display: block;
  font-size: 26rpx;
  font-weight: 600;
}

.plan-meta,
.quick-desc,
.exercise-score {
  display: block;
  margin-top: 8rpx;
  color: var(--kb-color-subtext);
  font-size: 22rpx;
}

.quick-item + .quick-item {
  margin-top: 18rpx;
  padding-top: 18rpx;
  border-top: 1rpx solid var(--kb-color-border);
}

.history-header,
.history-top,
.exercise-row,
.sheet-row {
  display: flex;
  align-items: center;
}

.history-header {
  justify-content: space-between;
  margin-bottom: 16rpx;
}

.history-top {
  justify-content: space-between;
  margin-bottom: 18rpx;
}

.exercise-row + .exercise-row,
.sheet-row + .sheet-row {
  margin-top: 12rpx;
}

.exercise-name {
  flex: 1;
  margin-left: 12rpx;
  font-size: 24rpx;
  font-weight: 500;
}

.exercise-score {
  margin-top: 0;
  text-align: right;
}

.sheet {
  width: 100%;
  padding: 28rpx;
  border-radius: 32rpx 32rpx 0 0;
}

.sheet-title {
  margin-bottom: 18rpx;
  font-size: 30rpx;
}

.sheet-row {
  padding: 18rpx 0;
}

.sheet-row.active {
  color: var(--kb-color-brand);
}
</style>
