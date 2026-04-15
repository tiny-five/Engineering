export { createApp } from './src/main'

// #ifdef H5
import { computed, createSSRApp, h, reactive } from 'vue'

import DayTrainingPage from './src/pages/day-training/index.vue'
import LessonPage from './src/pages/lesson/index.vue'
import LibraryPage from './src/pages/library/index.vue'
import LoginPage from './src/pages/login/index.vue'
import ProjectDetailPage from './src/pages/project-detail/index.vue'
import ReportsPage from './src/pages/reports/index.vue'
import SettingsPage from './src/pages/settings/index.vue'
import TrainingPage from './src/pages/training/index.vue'
import { initAppStore, pinia, useAppStore } from './src/stores/app'

const routeComponents = {
  '/pages/day-training/index': DayTrainingPage,
  '/pages/lesson/index': LessonPage,
  '/pages/library/index': LibraryPage,
  '/pages/login/index': LoginPage,
  '/pages/project-detail/index': ProjectDetailPage,
  '/pages/reports/index': ReportsPage,
  '/pages/settings/index': SettingsPage,
  '/pages/training/index': TrainingPage
}

const routeState = reactive({
  path: '/pages/login/index',
  query: {}
})

const parseUrl = (url = '') => {
  const input = String(url || '').trim()
  const normalized = input.startsWith('/') ? input : `/${input}`
  const [path, search = ''] = normalized.split('?')
  return {
    path,
    query: Object.fromEntries(new URLSearchParams(search))
  }
}

const syncRoute = (url, mode = 'replace') => {
  const next = parseUrl(url)
  routeState.path = routeComponents[next.path] ? next.path : '/pages/login/index'
  routeState.query = next.query
  const search = new URLSearchParams(routeState.query).toString()
  const href = search ? `${routeState.path}?${search}` : routeState.path
  if (typeof window !== 'undefined' && window.history) {
    window.history[`${mode}State`]({}, '', href)
  }
}

const readStorage = (key) => {
  try {
    return window.localStorage.getItem(key) || ''
  } catch (error) {
    return ''
  }
}

const writeStorage = (key, value) => {
  try {
    window.localStorage.setItem(key, typeof value === 'string' ? value : JSON.stringify(value))
  } catch (error) {
    return
  }
}

const removeStorage = (key) => {
  try {
    window.localStorage.removeItem(key)
  } catch (error) {
    return
  }
}

let toastTimer = null

const showH5Toast = (title = '') => {
  if (typeof document === 'undefined') {
    return
  }

  const text = String(title || '').trim()
  if (!text) {
    return
  }

  let toast = document.getElementById('kb-h5-toast')
  if (!toast) {
    toast = document.createElement('div')
    toast.id = 'kb-h5-toast'
    Object.assign(toast.style, {
      position: 'fixed',
      left: '50%',
      bottom: '88px',
      transform: 'translateX(-50%)',
      maxWidth: '80vw',
      padding: '10px 14px',
      borderRadius: '999px',
      background: 'rgba(34, 26, 18, 0.88)',
      color: '#fff',
      fontSize: '14px',
      lineHeight: '20px',
      textAlign: 'center',
      zIndex: '9999',
      boxShadow: '0 10px 30px rgba(0, 0, 0, 0.16)'
    })
    document.body.appendChild(toast)
  }

  toast.textContent = text
  toast.style.display = 'block'
  window.clearTimeout(toastTimer)
  toastTimer = window.setTimeout(() => {
    if (toast) {
      toast.style.display = 'none'
    }
  }, 1800)
}

const request = async (options = {}) => {
  const method = options.method || 'GET'
  const headers = { ...(options.header || {}) }
  let url = String(options.url || '')

  if (method !== 'GET' && !headers['Content-Type'] && !headers['content-type']) {
    headers['Content-Type'] = 'application/json'
  }

  Object.keys(headers).forEach((key) => {
    if (headers[key] === undefined || headers[key] === null || headers[key] === '') {
      delete headers[key]
    }
  })

  if (options.data && method === 'GET') {
    const query = new URLSearchParams()
    Object.entries(options.data).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== '') {
        query.set(key, String(value))
      }
    })
    const queryString = query.toString()
    if (queryString) {
      url += `${url.includes('?') ? '&' : '?'}${queryString}`
    }
  }

  const response = await fetch(url, {
    method,
    headers,
    body: method === 'GET' ? undefined : JSON.stringify(options.data || {})
  })
  const text = await response.text()
  let data = text
  try {
    data = text ? JSON.parse(text) : null
  } catch (error) {
    data = text
  }
  return {
    statusCode: response.status,
    data
  }
}

const installUniFallback = () => {
  if (typeof window === 'undefined') {
    return
  }

  window.uni = {
    getStorageSync: readStorage,
    setStorageSync: writeStorage,
    removeStorageSync: removeStorage,
    request(options = {}) {
      request(options)
        .then((response) => {
          options.success?.(response)
        })
        .catch((error) => {
          options.fail?.(error)
        })
    },
    showToast({ title = '' } = {}) {
      showH5Toast(title)
      console.info(`[uni.showToast] ${title}`)
    },
    switchTab({ url } = {}) {
      syncRoute(url || '/pages/training/index', 'replace')
    },
    reLaunch({ url } = {}) {
      syncRoute(url || '/pages/login/index', 'replace')
    },
    navigateTo({ url } = {}) {
      syncRoute(url || '/pages/login/index', 'push')
    }
  }
  window.getCurrentPages = () => [{ route: routeState.path.replace(/^\//, '') }]
}

const H5RootPage = {
  name: 'H5RootPage',
  setup() {
    const CurrentPage = computed(() => routeComponents[routeState.path] || LoginPage)
    const key = computed(() => `${routeState.path}?${new URLSearchParams(routeState.query).toString()}`)
    return () => h(CurrentPage.value, { key: key.value })
  }
}

if (typeof window !== 'undefined') {
  installUniFallback()
  const app = createSSRApp(H5RootPage)
  app.use(pinia)
  initAppStore()
  const appStore = useAppStore(pinia)
  const initialPath = window.location.pathname
  if (routeComponents[initialPath]) {
    syncRoute(`${initialPath}${window.location.search}`, 'replace')
  } else {
    syncRoute(appStore.isAuthenticated ? '/pages/training/index' : '/pages/login/index', 'replace')
  }
  app.mount('#app')
}
// #endif
