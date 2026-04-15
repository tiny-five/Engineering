<template>
  <view class="page">
    <view class="kb-card section">
      <text class="kb-title kb-title--lg title">设置</text>
      <view class="setting-row" @click="upgradeVip">
        <text class="row-label">VIP 会员</text>
        <text class="row-value">{{ appStore.isVip ? '已开通' : '未开通' }}</text>
      </view>
    </view>

    <view class="kb-card section">
      <text class="kb-title section-title">家庭管理</text>
      <view class="setting-row" @click="showChildPicker = true">
        <text class="row-label">当前孩子</text>
        <text class="row-value">
          {{ currentChild ? `${currentChild.nickname} ${getAgeLabel(currentChild.birthday)}` : '未选择' }}
        </text>
      </view>
      <view class="setting-row" @click="showAddChild = true">
        <text class="row-label">添加孩子</text>
        <text class="row-value">+</text>
      </view>
      <view class="setting-row" @click="showVisitRecords = true">
        <text class="row-label">访问记录</text>
        <text class="row-value">{{ visitRecords.length }} 条</text>
      </view>
    </view>

    <view class="kb-card section">
      <text class="kb-title section-title">隐私与必要设置</text>
      <view class="setting-row">
        <text class="row-label">视频仅监护人可见</text>
        <switch
          :checked="appStore.preferences.guardianOnly"
          color="#d56629"
          @change="updatePreference('guardianOnly', $event.detail.value)"
        />
      </view>
      <view class="setting-row" @click="cycleRetentionDays">
        <text class="row-label">视频留存天数</text>
        <text class="row-value">{{ appStore.preferences.retentionDays }} 天</text>
      </view>
      <view class="setting-row">
        <text class="row-label">训练提醒</text>
        <switch
          :checked="appStore.preferences.trainingReminder"
          color="#d56629"
          @change="updatePreference('trainingReminder', $event.detail.value)"
        />
      </view>
      <view class="setting-row">
        <text class="row-label">动画效果</text>
        <switch
          :checked="appStore.preferences.animationEffect"
          color="#d56629"
          @change="updatePreference('animationEffect', $event.detail.value)"
        />
      </view>
    </view>

    <view class="kb-card section">
      <text class="kb-title section-title">协议与环境</text>
      <view class="setting-row" @click="openLink(PROTOCOL_LINKS.privacy)">
        <text class="row-label">隐私政策</text>
        <text class="row-value">查看</text>
      </view>
      <view class="setting-row" @click="openLink(PROTOCOL_LINKS.user)">
        <text class="row-label">用户协议</text>
        <text class="row-value">查看</text>
      </view>
      <view class="setting-row" @click="openLink(PROTOCOL_LINKS.guardian)">
        <text class="row-label">监护人协议</text>
        <text class="row-value">查看</text>
      </view>
      <view class="setting-row">
        <text class="row-label">当前 App</text>
        <text class="row-value">{{ settings.APP_ID }}</text>
      </view>
      <view class="setting-row">
        <text class="row-label">接口地址</text>
        <text class="row-value small">{{ settings.API_BASE_URL }}</text>
      </view>
    </view>

    <button class="kb-btn kb-btn--dark logout" @click="logout">退出登录</button>

    <view v-if="showChildPicker" class="kb-mask mask" @click="showChildPicker = false">
      <view class="kb-sheet sheet" @click.stop>
        <text class="kb-title sheet-title">选择孩子</text>
        <view
          v-for="child in appStore.children"
          :key="child.id"
          class="sheet-row"
          @click="chooseChild(child.id)"
        >
          <view class="avatar">{{ child.avatar }}</view>
          <view class="sheet-meta">
            <text class="sheet-name">{{ child.nickname }}</text>
            <text class="sheet-sub">{{ getAgeLabel(child.birthday) }} · {{ child.level || '未评级' }}</text>
          </view>
          <text class="kb-tag kb-tag--brand sheet-action" @click.stop="startEditChild(child)">编辑</text>
        </view>
      </view>
    </view>

    <view v-if="showAddChild || editingChild" class="kb-mask kb-mask--center mask center" @click="closeEditor">
      <view class="kb-dialog dialog" @click.stop>
        <text class="kb-title sheet-title">{{ editingChild ? '编辑孩子' : '添加孩子' }}</text>
        <input v-model="childForm.nickname" class="input" placeholder="昵称" />
        <input v-model="childForm.birthday" class="input" placeholder="生日，如 2020-01-01" />
        <input v-model="childForm.level" class="input" placeholder="等级，如 L1" />
        <view class="dialog-actions">
          <button class="kb-btn kb-btn--ghost ghost-btn" @click="closeEditor">取消</button>
          <button class="kb-btn kb-btn--dark primary-btn" @click="saveChild">保存</button>
        </view>
        <button v-if="editingChild" class="kb-btn kb-btn--danger danger-btn" @click="removeChild">删除当前孩子</button>
      </view>
    </view>

    <view v-if="showVisitRecords" class="kb-mask mask" @click="showVisitRecords = false">
      <view class="kb-sheet sheet" @click.stop>
        <text class="kb-title sheet-title">访问记录</text>
        <view v-for="record in visitRecords" :key="record.id" class="record-row">
          <text class="record-date">{{ record.date }}</text>
          <text class="record-main">{{ record.actor }}</text>
          <text class="record-sub">{{ record.action }}</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { get_settings } from '@/utils/config'
import { useAppStore } from '@/stores/app'
import { listVisitRecords } from '@/api/kid-basketball'
import { PROTOCOL_LINKS, VIP_BENEFITS, getAgeLabel } from '@/utils/app-data'

const settings = get_settings()
const appStore = useAppStore()
const showChildPicker = ref(false)
const showAddChild = ref(false)
const showVisitRecords = ref(false)
const editingChild = ref(null)
const visitRecords = ref([])

const childForm = reactive({
  nickname: '',
  birthday: '',
  level: 'L1'
})

const currentChild = computed(() => appStore.currentChild)

const ensureAuth = () => {
  if (!appStore.isAuthenticated) {
    uni.reLaunch({ url: '/pages/login/index' })
    return false
  }
  return true
}

onMounted(() => {
  if (!ensureAuth()) return
  appStore.refreshProfileFromApi()
  appStore.refreshChildrenFromApi()
  refreshVisitRecords()
})

const chooseChild = (childId) => {
  appStore.setCurrentChildId(childId)
  showChildPicker.value = false
}

const updatePreference = (key, value) => {
  appStore.updatePreference(key, value)
}

const cycleRetentionDays = () => {
  const options = ['7', '30', '90', '180', '365']
  const currentIndex = options.indexOf(appStore.preferences.retentionDays)
  const nextValue = options[(currentIndex + 1) % options.length]
  updatePreference('retentionDays', nextValue)
}

const upgradeVip = () => {
  uni.showModal({
    title: 'VIP 权益',
    content: VIP_BENEFITS.join('\n'),
    showCancel: false
  })
}

const openLink = (url) => {
  uni.setClipboardData({
    data: url,
    success: () => {
      uni.showToast({ title: '链接已复制', icon: 'none' })
    }
  })
}

const resetForm = () => {
  childForm.nickname = ''
  childForm.birthday = ''
  childForm.level = 'L1'
}

const startEditChild = (child) => {
  editingChild.value = child
  childForm.nickname = child.nickname
  childForm.birthday = child.birthday || ''
  childForm.level = child.level || 'L1'
}

const closeEditor = () => {
  showAddChild.value = false
  editingChild.value = null
  resetForm()
}

const saveChild = async () => {
  if (!childForm.nickname) {
    uni.showToast({ title: '请输入昵称', icon: 'none' })
    return
  }
  try {
    if (editingChild.value) {
      await appStore.updateChild(editingChild.value.id, { ...childForm })
    } else {
      await appStore.addChild({ ...childForm })
    }
    closeEditor()
    uni.showToast({ title: '已保存', icon: 'success' })
  } catch (error) {
    uni.showToast({ title: '保存失败', icon: 'none' })
  }
}

const removeChild = async () => {
  if (!editingChild.value) {
    return
  }
  try {
    await appStore.removeChild(editingChild.value.id)
    closeEditor()
    uni.showToast({ title: '已删除', icon: 'success' })
  } catch (error) {
    uni.showToast({ title: '删除失败', icon: 'none' })
  }
}

const logout = () => {
  appStore.clearToken()
  appStore.clearSelectedItems()
  uni.reLaunch({ url: '/pages/login/index' })
}

async function refreshVisitRecords() {
  try {
    const records = await listVisitRecords()
    visitRecords.value = (Array.isArray(records) ? records : []).map((record) => ({
      id: record.id,
      date: String(record.created_at || '').replace('T', ' ').slice(0, 16),
      actor: '家庭成员',
      action: record.action
    }))
  } catch (error) {
    visitRecords.value = []
  }
}
</script>

<style scoped>
.page {
  min-height: 100vh;
  padding: 24rpx;
  background: var(--kb-color-page-bg);
}

.section,
.sheet,
.dialog {
  margin-bottom: 24rpx;
  padding: 28rpx;
}

.title {
  margin-bottom: 12rpx;
  font-size: 40rpx;
}

.section-title,
.sheet-title {
  margin-bottom: 18rpx;
  font-size: 30rpx;
}

.setting-row,
.sheet-row {
  display: flex;
  align-items: center;
  padding: 20rpx 0;
}

.setting-row + .setting-row,
.sheet-row + .sheet-row,
.record-row + .record-row {
  border-top: 1rpx solid var(--kb-color-border);
}

.row-label,
.sheet-name,
.record-main {
  flex: 1;
  font-size: 28rpx;
}

.row-value,
.sheet-sub,
.record-date,
.record-sub {
  color: var(--kb-color-subtext);
  font-size: 24rpx;
  text-align: right;
}

.row-value.small {
  max-width: 360rpx;
  word-break: break-all;
}

.danger-btn {
  margin-top: 14rpx;
}

.sheet {
  width: 100%;
  margin-bottom: 0;
}

.dialog {
  width: 100%;
  margin-bottom: 0;
}

.avatar {
  width: 72rpx;
  height: 72rpx;
  border-radius: 50%;
  background: #fff3e0;
  color: var(--kb-color-brand);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
}

.sheet-meta {
  flex: 1;
  margin-left: 18rpx;
}

.sheet-sub {
  display: block;
  margin-top: 6rpx;
  text-align: left;
}

.sheet-action {
  flex-shrink: 0;
}

.input {
  width: 100%;
  height: 86rpx;
  margin-bottom: 16rpx;
  padding: 0 24rpx;
  border-radius: 18rpx;
  background: #f7f1ea;
  box-sizing: border-box;
}

.dialog-actions {
  display: flex;
  gap: 16rpx;
}

.dialog-actions button {
  flex: 1;
}

.record-row {
  padding: 20rpx 0;
}

.record-date,
.record-main,
.record-sub {
  display: block;
  text-align: left;
}

.record-main {
  margin-top: 8rpx;
  font-weight: 600;
}

.record-sub {
  margin-top: 8rpx;
}
</style>
