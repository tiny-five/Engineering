<template>
  <view class="page">
    <view class="kb-card card">
      <text class="kb-title title">{{ lessonTitle }}</text>
      <text class="subtitle">已完成 {{ completedCount }} / {{ lessonItems.length }} 个项目</text>
      <view class="progress-bar">
        <view class="progress-inner" :style="{ width: progressWidth }"></view>
      </view>
    </view>

    <view v-if="lessonItems.length === 0" class="kb-card card">
      <text class="kb-title empty-title">当前没有可训练的项目</text>
      <text class="empty-text">去项目库添加项目后，再回来开始自定义训练。</text>
      <button class="kb-btn kb-btn--primary primary-btn" @click="goLibrary">去项目库</button>
    </view>

    <view v-for="item in lessonItems" :key="item.item_id" class="kb-card card">
      <view class="row-head">
        <view>
          <text class="item-name">{{ item.name }}</text>
          <text class="item-meta">{{ item.level }} · {{ item.duration_minutes }} 分钟</text>
        </view>
        <text class="kb-tag kb-tag--brand status-tag" :class="{ done: completedIds.includes(item.item_id) }">
          {{ completedIds.includes(item.item_id) ? '已完成' : '进行中' }}
        </text>
      </view>
      <text class="item-desc">{{ item.description }}</text>
      <text class="group-title">动作要点</text>
      <text v-for="point in item.key_points" :key="point" class="group-item">{{ point }}</text>
      <view class="action-row">
        <button class="kb-btn kb-btn--ghost ghost-btn" @click="toggleComplete(item.item_id)">
          {{ completedIds.includes(item.item_id) ? '取消完成' : '标记完成' }}
        </button>
        <button class="kb-btn kb-btn--primary primary-btn" @click="openExample(item)">查看示例</button>
      </view>
    </view>

    <view class="footer">
      <button class="kb-btn kb-btn--ghost ghost-btn" @click="goLibrary">添加训练项目</button>
      <button class="kb-btn kb-btn--primary primary-btn" @click="finishTraining">完成训练</button>
    </view>

    <view v-if="exampleItem" class="kb-mask mask" @click="exampleItem = null">
      <view class="kb-sheet sheet" @click.stop>
        <text class="kb-title title">{{ exampleItem.name }}</text>
        <text class="subtitle">{{ exampleItem.description }}</text>
        <text class="group-title">常见错误</text>
        <text v-for="mistake in exampleItem.common_mistakes" :key="mistake" class="group-item">{{ mistake }}</text>
        <text class="group-title">安全提醒</text>
        <text v-for="tip in exampleItem.safety_tips" :key="tip" class="group-item">{{ tip }}</text>
        <button class="kb-btn kb-btn--primary primary-btn" @click="exampleItem = null">关闭</button>
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useAppStore } from '@/stores/app'
import { completeLesson, getRecommendedLesson, listTrainingItems } from '@/api/kid-basketball'
import { onPageLoad } from '@/utils/h5-page'

const appStore = useAppStore()
const lessonId = ref('today')
const completedIds = ref([])
const lessonItems = ref([])
const exampleItem = ref(null)
const allItems = ref([])

const lessonTitle = computed(() =>
  lessonId.value === 'selected' ? '自定义训练课程' : '今日训练项目'
)
const completedCount = computed(() => completedIds.value.length)
const progressWidth = computed(() => {
  if (!lessonItems.value.length) {
    return '0%'
  }
  return `${Math.round((completedIds.value.length / lessonItems.value.length) * 100)}%`
})

onPageLoad(async (options) => {
  if (!appStore.isAuthenticated) {
    uni.reLaunch({ url: '/pages/login/index' })
    return
  }

  try {
    await appStore.refreshChildrenFromApi()
  } catch (error) {
    return
  }

  lessonId.value = options?.lessonId || 'today'

  try {
    allItems.value = await listTrainingItems()
  } catch (error) {
    allItems.value = []
  }

  if (lessonId.value === 'selected') {
    const selected = new Set(appStore.selectedItemIds.map((id) => String(id)))
    lessonItems.value = allItems.value.filter((item) => selected.has(String(item.item_id)))
    return
  }

  if (options?.itemId) {
    const matched = allItems.value.find((item) => String(item.item_id) === String(options.itemId))
    lessonItems.value = matched ? [matched] : []
    return
  }

  const childId = appStore.currentChildId
  if (!childId) {
    lessonItems.value = []
    return
  }

  try {
    const recommended = await getRecommendedLesson(childId)
    lessonItems.value = Array.isArray(recommended?.items) ? recommended.items : []
  } catch (error) {
    lessonItems.value = []
  }
})

const toggleComplete = (itemId) => {
  if (completedIds.value.includes(itemId)) {
    completedIds.value = completedIds.value.filter((id) => id !== itemId)
    return
  }
  completedIds.value = [...completedIds.value, itemId]
}

const openExample = (item) => {
  exampleItem.value = item
}

const goLibrary = () => {
  uni.switchTab({ url: '/pages/library/index' })
}

const finishTraining = async () => {
  if (!lessonItems.value.length) {
    uni.showToast({ title: '暂无训练项目', icon: 'none' })
    return
  }

  const childId = appStore.currentChildId
  if (!childId) {
    uni.showToast({ title: '请先选择孩子', icon: 'none' })
    return
  }

  const items = lessonItems.value.map((item) => {
    const done = completedIds.value.includes(item.item_id)
    const target = 10
    const actual = done ? 10 : 6
    const durationSeconds = Math.max(60, Number(item.duration_minutes || 5) * 60)
    return {
      item_id: item.item_id,
      target_count: target,
      actual_count: actual,
      duration_seconds: durationSeconds
    }
  })
  const totalDurationSeconds = items.reduce((sum, item) => sum + (item.duration_seconds || 0), 0)

  try {
    const res = await completeLesson({
      child_id: childId,
      total_duration_seconds: totalDurationSeconds,
      items
    })
    if (lessonId.value === 'selected') {
      appStore.clearSelectedItems()
    }
    uni.showToast({ title: '训练已完成', icon: 'success' })
    uni.redirectTo({ url: `/pages/day-training/index?lessonId=${res.lesson_id}` })
  } catch (error) {
    uni.showToast({ title: '提交训练失败', icon: 'none' })
  }
}
</script>

<style scoped>
.page {
  min-height: 100vh;
  padding: 24rpx 24rpx 180rpx;
  background: var(--kb-color-page-bg);
}

.card,
.sheet {
  margin-bottom: 24rpx;
  padding: 28rpx;
}

.title,
.item-name,
.empty-title {
  font-size: 32rpx;
}

.subtitle,
.item-meta,
.item-desc,
.group-item,
.empty-text {
  display: block;
  margin-top: 10rpx;
  color: var(--kb-color-subtext);
  line-height: 1.6;
  font-size: 24rpx;
}

.progress-bar {
  height: 12rpx;
  margin-top: 18rpx;
  border-radius: 999rpx;
  background: #efe8df;
  overflow: hidden;
}

.progress-inner {
  height: 100%;
  background: linear-gradient(135deg, #d56629, #ef8c49);
}

.row-head,
.action-row,
.footer {
  display: flex;
  align-items: center;
}

.row-head {
  justify-content: space-between;
}

.status-tag {
  flex-shrink: 0;
}

.status-tag.done {
  background: var(--kb-color-success-soft);
  color: var(--kb-color-success);
}

.group-title {
  display: block;
  margin-top: 18rpx;
  font-size: 26rpx;
  font-weight: 600;
}

.action-row,
.footer {
  gap: 16rpx;
  margin-top: 20rpx;
}

.action-row button,
.footer button {
  flex: 1;
}

.footer {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  padding: 20rpx 24rpx calc(20rpx + env(safe-area-inset-bottom));
  background: rgba(246, 243, 238, 0.98);
}

.sheet {
  width: 100%;
  margin-bottom: 0;
}
</style>
