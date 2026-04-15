const DEFAULT_APP_ID = 'kid_basketball'
const DEFAULT_API_BASE_URL = 'http://127.0.0.1:8000/kid_basketball'

const trimTrailingSlash = (value = '') => value.replace(/\/+$/, '')

export const get_settings = () => {
  const env = import.meta.env || {}

  return {
    APP_ID: env.VITE_APP_ID || DEFAULT_APP_ID,
    API_BASE_URL: trimTrailingSlash(env.VITE_API_BASE_URL || DEFAULT_API_BASE_URL)
  }
}
