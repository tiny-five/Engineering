<template>
  <view class="page">
    <view class="hero">
      <text class="eyebrow">Kid Basketball</text>
      <text class="title">给 4-6 岁孩子的篮球启蒙训练</text>
      <text class="subtitle">先登录，再进入训练、项目库、报告和设置页。</text>
    </view>

    <view class="kb-card panel">
      <text class="kb-title panel-title">登录</text>
      <input v-model="form.phone" class="input" type="number" placeholder="请输入手机号" />
      <input v-model="form.password" class="input" password placeholder="请输入密码" />
      <button class="kb-btn kb-btn--primary primary" @click="handleLogin">登录</button>
      <text class="hint">普通账号：13800138000 / password123</text>
      <text class="hint">VIP 账号：13800138001 / password123</text>
    </view>
  </view>
</template>

<script setup>
import { onMounted, reactive } from 'vue'
import { useAppStore } from '@/stores/app'
import { authLogin } from '@/api/kid-basketball'

const appStore = useAppStore()
const form = reactive({
  phone: '13800138000',
  password: 'password123'
})

const goTraining = () => {
  uni.switchTab({ url: '/pages/training/index' })
}

onMounted(() => {
  if (appStore.isAuthenticated) {
    goTraining()
  }
})

const handleLogin = async () => {
  if (!form.phone || !form.password) {
    uni.showToast({ title: '请输入手机号和密码', icon: 'none' })
    return
  }
  try {
    const res = await authLogin(form)
    appStore.setToken(res.access_token)
    await appStore.refreshFromApi()
    uni.showToast({ title: '登录成功', icon: 'success' })
    goTraining()
  } catch (error) {
    uni.showToast({ title: '登录失败，请检查账号密码', icon: 'none' })
  }
}
</script>

<style scoped>
.page {
  min-height: 100vh;
  padding: 48rpx;
  background: linear-gradient(180deg, #fffaf2 0%, #f1e7db 100%);
  color: var(--kb-color-text);
}

.hero {
  margin-top: 120rpx;
}

.eyebrow {
  color: var(--kb-color-brand);
  font-size: 24rpx;
  letter-spacing: 2rpx;
}

.title {
  display: block;
  margin-top: 20rpx;
  font-size: 56rpx;
  font-weight: 700;
  line-height: 1.28;
}

.subtitle {
  display: block;
  margin-top: 20rpx;
  color: var(--kb-color-subtext);
  line-height: 1.6;
}

.panel {
  margin-top: 72rpx;
  padding: 36rpx 32rpx;
  background: rgba(255, 255, 255, 0.94);
}

.panel-title {
  margin-bottom: 24rpx;
  font-size: 34rpx;
  font-weight: 600;
}

.input {
  width: 100%;
  height: 92rpx;
  margin-bottom: 20rpx;
  padding: 0 24rpx;
  border-radius: 20rpx;
  background: #f7f1ea;
  font-size: 28rpx;
  box-sizing: border-box;
}

.primary {
  margin-top: 12rpx;
}

.hint {
  display: block;
  margin-top: 16rpx;
  color: var(--kb-color-subtext);
  font-size: 22rpx;
}
</style>
