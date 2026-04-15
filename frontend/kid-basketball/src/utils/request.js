import { get_settings } from '@/utils/config'
import { getToken, getTraceId } from '@/stores/app'

const buildRequestUrl = (baseUrl, url) => {
  if (/^https?:\/\//.test(url)) {
    return url
  }

  return `${baseUrl}${url.startsWith('/') ? url : `/${url}`}`
}

const request = (options) => {
  const settings = get_settings()
  const traceId = getTraceId()
  const token = getToken()
  const method = options.method || 'GET'
  const headers = {
    'X-App-Id': settings.APP_ID,
    'X-Trace-Id': traceId,
    ...options.header
  }

  if (token) {
    headers.Authorization = `Bearer ${token}`
  }

  if (method !== 'GET' && !headers['Content-Type'] && !headers['content-type']) {
    headers['Content-Type'] = 'application/json'
  }
  
  return new Promise((resolve, reject) => {
    uni.request({
      url: buildRequestUrl(settings.API_BASE_URL, options.url),
      method,
      data: options.data,
      header: headers,
      success: (res) => {
        if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(res.data)
        } else {
          reject(res)
        }
      },
      fail: (err) => {
        reject(err)
      }
    })
  })
}

export default request
