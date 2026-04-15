import App from './App.vue'

import { createSSRApp } from 'vue'
import { initAppStore, pinia } from '@/stores/app'

export function createApp() {
  const app = createSSRApp(App)
  app.use(pinia)
  initAppStore()
  return {
    app,
    pinia
  }
}
