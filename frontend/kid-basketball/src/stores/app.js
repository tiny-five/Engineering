import { createPinia, defineStore, getActivePinia } from 'pinia'
import { authMe, getVipStatus, listChildren, createChild, updateChild, deleteChild } from '@/api/kid-basketball'

const TOKEN_KEY = 'token'
const TRACE_ID_KEY = 'trace_id'
const USER_TYPE_KEY = 'kb_user_type_v1'
const CHILDREN_KEY = 'kb_children_v1'
const CURRENT_CHILD_ID_KEY = 'kb_current_child_id_v1'
const SELECTED_ITEM_IDS_KEY = 'kb_selected_item_ids_v1'
const PREFERENCES_KEY = 'kb_preferences_v1'

const defaultPreferences = {
  guardianOnly: false,
  retentionDays: '30',
  trainingReminder: true,
  animationEffect: true
}

const readStorageString = (key) => {
  const value = uni.getStorageSync(key)
  return typeof value === 'string' ? value : ''
}

const readStorageJson = (key, fallback) => {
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

const writeStorageJson = (key, value) => {
  uni.setStorageSync(key, JSON.stringify(value))
}

const createTraceId = () => `trace_${Date.now()}`

export const pinia = createPinia()

export const useAppStore = defineStore('app', {
  state: () => ({
    token: '',
    traceId: '',
    userType: 'normal',
    children: [],
    currentChildId: 0,
    selectedItemIds: [],
    preferences: { ...defaultPreferences }
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.token),
    isVip: (state) => state.userType === 'vip',
    currentChild: (state) =>
      state.children.find((child) => Number(child.id) === Number(state.currentChildId)) || null
  },
  actions: {
    init() {
      this.token = readStorageString(TOKEN_KEY)
      this.traceId = readStorageString(TRACE_ID_KEY)
      this.userType = readStorageString(USER_TYPE_KEY) || 'normal'
      this.children = readStorageJson(CHILDREN_KEY, [])
      this.currentChildId =
        Number(readStorageString(CURRENT_CHILD_ID_KEY) || this.children[0]?.id || 0) || 0
      this.selectedItemIds = readStorageJson(SELECTED_ITEM_IDS_KEY, [])
      this.preferences = {
        ...defaultPreferences,
        ...readStorageJson(PREFERENCES_KEY, {})
      }
      if (!this.currentChildId && this.children[0]?.id) {
        this.currentChildId = this.children[0].id
      }
      this.persistChildren()
      this.persistCurrentChild()
      this.persistSelectedItems()
      this.persistPreferences()
      this.ensureTraceId()
      if (this.isAuthenticated) {
        this.refreshFromApi()
      }
    },
    setToken(token) {
      this.token = token || ''
      if (this.token) {
        uni.setStorageSync(TOKEN_KEY, this.token)
        return
      }

      uni.removeStorageSync(TOKEN_KEY)
    },
    clearToken() {
      this.setToken('')
    },
    ensureTraceId() {
      if (!this.traceId) {
        this.traceId = createTraceId()
      }

      uni.setStorageSync(TRACE_ID_KEY, this.traceId)
      return this.traceId
    },
    setUserType(userType) {
      this.userType = userType === 'vip' ? 'vip' : 'normal'
      uni.setStorageSync(USER_TYPE_KEY, this.userType)
    },
    async refreshFromApi() {
      try {
        await Promise.all([this.refreshProfileFromApi(), this.refreshChildrenFromApi()])
      } catch (error) {
        return
      }
    },
    async refreshProfileFromApi() {
      try {
        const me = await authMe()
        const vip = me?.vip_status || ''
        this.setUserType(vip === 'active' ? 'vip' : 'normal')
      } catch (error) {
        try {
          const status = await getVipStatus()
          this.setUserType(status?.vip_status === 'active' ? 'vip' : 'normal')
        } catch (innerError) {
          return
        }
      }
    },
    async refreshChildrenFromApi() {
      const children = await listChildren()
      this.children = Array.isArray(children) ? children : []
      if (!this.children.find((child) => Number(child.id) === Number(this.currentChildId))) {
        this.currentChildId = this.children[0]?.id || 0
      }
      this.persistChildren()
      this.persistCurrentChild()
      return this.children
    },
    persistChildren() {
      writeStorageJson(CHILDREN_KEY, this.children)
    },
    persistCurrentChild() {
      uni.setStorageSync(CURRENT_CHILD_ID_KEY, String(this.currentChildId || ''))
    },
    persistSelectedItems() {
      writeStorageJson(SELECTED_ITEM_IDS_KEY, this.selectedItemIds)
    },
    persistPreferences() {
      writeStorageJson(PREFERENCES_KEY, this.preferences)
    },
    setCurrentChildId(childId) {
      this.currentChildId = Number(childId) || 0
      this.persistCurrentChild()
    },
    async addChild(child) {
      const nextChild = await createChild({
        nickname: child.nickname,
        birthday: child.birthday || null,
        gender: child.gender || null,
        height_cm: child.height_cm || null,
        level: child.level || null
      })
      this.children = [nextChild, ...this.children]
      this.currentChildId = nextChild.id
      this.persistChildren()
      this.persistCurrentChild()
    },
    async updateChild(childId, payload) {
      const updated = await updateChild(childId, {
        nickname: payload.nickname,
        birthday: payload.birthday || null,
        gender: payload.gender || null,
        height_cm: payload.height_cm || null,
        level: payload.level || null
      })
      this.children = this.children.map((child) => (Number(child.id) === Number(childId) ? updated : child))
      this.persistChildren()
    },
    async removeChild(childId) {
      await deleteChild(childId)
      this.children = this.children.filter((child) => Number(child.id) !== Number(childId))
      if (!this.children.find((child) => Number(child.id) === Number(this.currentChildId))) {
        this.currentChildId = this.children[0]?.id || 0
      }
      this.persistChildren()
      this.persistCurrentChild()
    },
    toggleSelectedItem(itemId) {
      const id = String(itemId)
      if (this.selectedItemIds.includes(id)) {
        this.selectedItemIds = this.selectedItemIds.filter((currentId) => currentId !== id)
      } else {
        this.selectedItemIds = [...this.selectedItemIds, id]
      }
      this.persistSelectedItems()
    },
    removeSelectedItem(itemId) {
      const id = String(itemId)
      this.selectedItemIds = this.selectedItemIds.filter((currentId) => currentId !== id)
      this.persistSelectedItems()
    },
    clearSelectedItems() {
      this.selectedItemIds = []
      this.persistSelectedItems()
    },
    updatePreference(key, value) {
      this.preferences = {
        ...this.preferences,
        [key]: value
      }
      this.persistPreferences()
    }
  }
})

export const initAppStore = () => {
  const appStore = useAppStore(pinia)
  appStore.init()
  return appStore
}

const getAppStore = () => {
  const activePinia = getActivePinia()
  return activePinia ? useAppStore(activePinia) : null
}

export const getToken = () => {
  const appStore = getAppStore()
  return appStore ? appStore.token : readStorageString(TOKEN_KEY)
}

export const getTraceId = () => {
  const appStore = getAppStore()

  if (appStore) {
    return appStore.ensureTraceId()
  }

  const traceId = readStorageString(TRACE_ID_KEY) || createTraceId()
  uni.setStorageSync(TRACE_ID_KEY, traceId)
  return traceId
}
