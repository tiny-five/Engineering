<template>
  <view class="page">
    <view class="kb-card card">
      <text class="kb-title title">项目库</text>
      <scroll-view scroll-x class="filter-scroll">
        <view class="filter-row">
          <text
            v-for="filter in filters"
            :key="filter.value"
            class="kb-tag chip"
            :class="{ active: activeFilter === filter.value }"
            @click="activeFilter = filter.value"
          >
            {{ filter.label }}
          </text>
        </view>
      </scroll-view>
    </view>

    <view v-for="item in filteredItems" :key="item.item_id" class="kb-card item-card">
      <view class="item-main" @click="openExample(item)">
        <view class="icon-box">{{ item.icon }}</view>
        <view class="item-meta">
          <text class="item-name">{{ item.name }}</text>
          <text class="item-tags">{{ item.level }} · {{ item.duration_minutes }} 分钟 · {{ item.category }}</text>
          <text class="item-desc">{{ item.description }}</text>
        </view>
      </view>
      <button class="kb-btn kb-btn--secondary select-btn" :class="{ selected: isSelected(item.item_id) }" @click="toggle(item.item_id)">
        {{ isSelected(item.item_id) ? '已选择' : '加入计划' }}
      </button>
    </view>

    <view class="floating-bar" @click="goLesson">
      <text class="floating-text">已选 {{ appStore.selectedItemIds.length }} 项</text>
      <text class="floating-action">开始自定义训练</text>
    </view>

    <view v-if="exampleItem" class="kb-mask mask" @click="exampleItem = null">
      <view class="kb-sheet sheet" @click.stop>
        <text class="kb-title sheet-title">{{ exampleItem.name }}</text>
        <text class="sheet-desc">{{ exampleItem.description }}</text>
        <text class="group-title">动作要点</text>
        <text v-for="point in exampleItem.key_points" :key="point" class="group-item">{{ point }}</text>
        <text class="group-title">常见错误</text>
        <text v-for="mistake in exampleItem.common_mistakes" :key="mistake" class="group-item">{{ mistake }}</text>
        <text class="group-title">安全提醒</text>
        <text v-for="tip in exampleItem.safety_tips" :key="tip" class="group-item">{{ tip }}</text>
        <button class="kb-btn kb-btn--secondary close-btn" @click="exampleItem = null">关闭</button>
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useAppStore } from '@/stores/app'
import { listTrainingItems } from '@/api/kid-basketball'

const appStore = useAppStore()
const filters = [
  { label: '全部', value: 'all' },
  { label: '体能', value: 'physical' },
  { label: '篮球', value: 'ball' },
  { label: '游戏', value: 'game' },
  { label: '放松', value: 'cooldown' }
]

const activeFilter = ref('all')
const exampleItem = ref(null)
const items = ref([])

const filteredItems = computed(() => {
  if (activeFilter.value === 'all') {
    return items.value
  }
  if (activeFilter.value === 'ball') {
    return items.value.filter((item) => ['ball', 'shoot', 'dribble'].includes(item.category))
  }
  return items.value.filter((item) => item.category === activeFilter.value)
})

const ensureAuth = () => {
  if (!appStore.isAuthenticated) {
    uni.reLaunch({ url: '/pages/login/index' })
    return false
  }
  return true
}

onMounted(async () => {
  if (!ensureAuth()) return
  try {
    items.value = await listTrainingItems()
  } catch (error) {
    items.value = []
  }
})

const isSelected = (itemId) => appStore.selectedItemIds.includes(String(itemId))

const toggle = (itemId) => {
  appStore.toggleSelectedItem(itemId)
}

const openExample = (item) => {
  exampleItem.value = item
}

const goLesson = () => {
  if (!appStore.selectedItemIds.length) {
    uni.showToast({ title: '请先选择训练项目', icon: 'none' })
    return
  }
  uni.navigateTo({ url: '/pages/lesson/index?lessonId=selected' })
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
  padding: 28rpx;
}

.item-card {
  padding: 24rpx;
  margin-top: 20rpx;
}

.title,
.sheet-title {
  font-size: 32rpx;
}

.filter-scroll {
  width: 100%;
  margin-top: 18rpx;
  white-space: nowrap;
}

.filter-row {
  display: inline-flex;
  gap: 14rpx;
}

.chip {
  padding: 10rpx 20rpx;
}

.chip.active {
  background: var(--kb-color-brand);
  color: #fff;
}

.item-main {
  display: flex;
  align-items: flex-start;
}

.icon-box {
  width: 86rpx;
  height: 86rpx;
  border-radius: 22rpx;
  background: #fff4ea;
  color: var(--kb-color-brand);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22rpx;
  font-weight: 700;
}

.item-meta {
  flex: 1;
  margin-left: 18rpx;
}

.item-name {
  display: block;
  font-size: 28rpx;
  font-weight: 600;
}

.item-tags,
.item-desc,
.sheet-desc,
.group-item {
  display: block;
  margin-top: 8rpx;
  color: var(--kb-color-subtext);
  line-height: 1.6;
  font-size: 24rpx;
}

.select-btn,
.close-btn {
  margin-top: 18rpx;
}

.select-btn.selected {
  background: var(--kb-color-brand);
  color: #fff;
}

.floating-bar {
  position: fixed;
  right: 24rpx;
  bottom: calc(130rpx + env(safe-area-inset-bottom));
  padding: 20rpx 26rpx;
  border-radius: 999rpx;
  background: linear-gradient(135deg, #d56629, #ef8c49);
  color: #fff;
  box-shadow: 0 16rpx 36rpx rgba(213, 102, 41, 0.28);
  z-index: 15;
}

.floating-text,
.floating-action,
.group-title {
  display: block;
}

.floating-text {
  font-size: 22rpx;
}

.floating-action {
  margin-top: 6rpx;
  font-size: 24rpx;
  font-weight: 600;
}

.sheet {
  width: 100%;
  border-radius: 32rpx 32rpx 0 0;
}

.group-title {
  margin-top: 18rpx;
  font-size: 26rpx;
  font-weight: 600;
}
</style>
