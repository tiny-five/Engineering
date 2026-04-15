import { onMounted } from 'vue'

export const getPageQuery = () => {
  if (typeof window === 'undefined') {
    return {}
  }
  return Object.fromEntries(new URLSearchParams(window.location.search))
}

export const onPageLoad = (hook) => {
  onMounted(() => {
    hook?.(getPageQuery())
  })
}
