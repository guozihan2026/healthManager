import axios from 'axios'
import { useUserStore } from '../stores/user'
import { toast } from '../utils/toast'
import router from '../router'

const request = axios.create({ baseURL: '/api', timeout: 10000 })

function isAuthUrl(url) {
  return typeof url === 'string' && /(^|\/)auth\//.test(url)
}

function handleExpired(message) {
  const userStore = useUserStore()
  userStore.clear()
  router.push({ name: 'login' })
  toast(message || '登录已过期，请重新登录')
}

// 请求拦截器：统一注入 Bearer token
request.interceptors.request.use((config) => {
  const userStore = useUserStore()
  if (userStore.token) {
    config.headers.Authorization = 'Bearer ' + userStore.token
  }
  return config
})

// 响应拦截器：解包 Result{code,message,data}
// - config.silent = true 时不由拦截器弹提示（页面自行处理空态/错误）
// - 只有非 /auth/** 的 401 才按「登录过期」处理，避免密码输错被误判并强制跳转
request.interceptors.response.use(
  (res) => {
    const body = res.data
    const silent = res.config && res.config.silent
    if (body && typeof body.code === 'number') {
      if (body.code === 200) return body.data
      const err = new Error(body.message || '请求失败')
      err.code = body.code
      if (!silent) {
        if (body.code === 401 && !isAuthUrl(res.config && res.config.url)) {
          handleExpired(body.message)
        } else {
          toast(body.message || '请求失败')
        }
      }
      return Promise.reject(err)
    }
    return body
  },
  (err) => {
    const cfg = err.config || {}
    const status = err.response && err.response.status
    const body = err.response && err.response.data
    const message = (body && (body.message || body.error)) || ''
    if (!cfg.silent) {
      if (status === 401 && !isAuthUrl(cfg.url)) {
        handleExpired(message)
      } else if (message) {
        toast(message)
      } else if (status) {
        toast('请求失败（' + status + '）')
      } else {
        toast('网络连接失败，请稍后重试')
      }
    }
    return Promise.reject(err)
  }
)

export default request
