<template>
  <view class="page">
    <view class="card" v-if="record">
      <text class="title">{{ formatDisplayDate(record.date) }}</text>
      <text class="subtitle">{{ record.title }}</text>
      <view class="stats-row">
        <view class="stat-box">
          <text class="stat-value">{{ record.total_rating }}</text>
          <text class="stat-label">总评分</text>
        </view>
        <view class="stat-box">
          <text class="stat-value">{{ record.duration_minutes }}</text>
          <text class="stat-label">分钟</text>
        </view>
        <view class="stat-box">
          <text class="stat-value">{{ record.items.length }}</text>
          <text class="stat-label">训练项</text>
        </view>
      </view>
    </view>

    <view v-if="record" class="card">
      <text class="section-title">训练项目</text>
      <view v-for="item in record.items" :key="item.item_id" class="item-row">
        <view>
          <text class="item-name">{{ item.name }}</text>
          <text class="item-meta">{{ item.result }}</text>
          <text class="item-meta">{{ item.category }} · {{ Math.round((item.duration_seconds || 0) / 60) }} 分钟</text>
        </view>
        <text class="item-stars">{{ renderStars(item.rating) }}</text>
      </view>
    </view>

    <view v-if="record" class="card">
      <text class="section-title">训练集锦</text>
      <text class="item-meta">H5 与小程序共用相同流程占位，后续可接入真实视频上传和集锦生成接口。</text>
      <button class="primary-btn" @click="generateHighlight">生成训练集锦</button>
    </view>

    <view v-if="!record" class="card">
      <text class="title">未找到训练记录</text>
      <text class="subtitle">请从训练页的历史记录列表重新进入。</text>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { formatDisplayDate } from '@/utils/app-data'
import { onPageLoad } from '@/utils/h5-page'
import { getLessonDetail } from '@/api/kid-basketball'

const record = ref(null)

const buildRecord = (lesson) => {
  const items = Array.isArray(lesson?.items) ? lesson.items : []
  const durationMinutes = Math.max(1, Math.round(Number(lesson?.total_duration_seconds || 0) / 60) || 0)
  const ratings = items.map((item) => Number(item.star_level || 0)).filter((value) => value > 0)
  const totalRating =
    ratings.length > 0 ? Math.round(ratings.reduce((sum, value) => sum + value, 0) / ratings.length) : 0
  return {
    lessonId: lesson.lesson_id,
    date: lesson.lesson_date,
    title: '训练详情',
    total_rating: totalRating,
    duration_minutes: durationMinutes,
    items: items.map((item) => ({
      item_id: item.item_id,
      name: item.item_name || item.item_id,
      category: item.category || 'training',
      duration_seconds: item.duration_seconds || 0,
      rating: Number(item.star_level || 0),
      result: `完成 ${item.repeat_completed}/${item.repeat_target}`
    }))
  }
}

onPageLoad(async (options) => {
  const lessonId = options?.lessonId || options?.recordId
  if (!lessonId) return
  try {
    const lesson = await getLessonDetail(lessonId)
    record.value = buildRecord(lesson)
  } catch (error) {
    record.value = null
  }
})

const renderStars = (stars) => '★'.repeat(stars) + '☆'.repeat(Math.max(0, 5 - stars))

const generateHighlight = () => {
  uni.showToast({ title: '已生成训练集锦', icon: 'success' })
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
  background: #fff;
  border-radius: 28rpx;
  box-shadow: 0 12rpx 36rpx rgba(50, 35, 18, 0.06);
}

.title,
.section-title,
.item-name {
  display: block;
  font-size: 32rpx;
  font-weight: 700;
}

.subtitle,
.item-meta,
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

.item-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  padding: 18rpx 0;
}

.item-row + .item-row {
  border-top: 1rpx solid var(--kb-color-border);
}

.item-stars {
  color: #e8ab17;
  font-size: 24rpx;
}

.primary-btn {
  margin-top: 20rpx;
  border-radius: 18rpx;
  background: linear-gradient(135deg, #d56629, #ef8c49);
  color: #fff;
}
</style>
