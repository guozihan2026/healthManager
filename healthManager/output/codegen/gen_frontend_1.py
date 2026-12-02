# -*- coding: utf-8 -*-
"""生成前端工程：脚手架、api、stores、utils、components、全局样式"""
import os

F = r"D:\healthManager\frontend"

def w(path, content):
    p = os.path.join(F, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(content.strip() + "\n")
    print("W", path)

w("package.json", """
{
  "name": "health-manager-web",
  "private": true,
  "version": "1.1.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "axios": "^1.6.8",
    "echarts": "^5.5.0",
    "pinia": "^2.1.7",
    "vue": "^3.4.21",
    "vue-router": "^4.3.0"
  },
  "devDependencies": {
    "@vitejs/plugin-vue": "^5.0.4",
    "vite": "^5.2.8"
  }
}
""")

w("vite.config.js", """
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5173,
    proxy: {
      '/api': { target: 'http://localhost:8080', changeOrigin: true }
    }
  }
})
""")

w("index.html", """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>东软居民健康管理慢病干预平台</title>
</head>
<body>
  <div id="app"></div>
  <script type="module" src="/src/main.js"></script>
</body>
</html>
""")

w("src/main.js", """
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import './assets/style.css'

const app = createApp(App)
app.use(createPinia())
app.use(router)
app.mount('#app')
""")

w("src/App.vue", """
<template>
  <router-view />
</template>
""")

w("src/router/index.js", """
import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user'

const routes = [
  { path: '/', redirect: '/home' },
  { path: '/login', name: 'login', component: () => import('../views/LoginView.vue') },
  {
    path: '/',
    component: () => import('../components/AppShell.vue'),
    children: [
      { path: 'home', name: 'home', component: () => import('../views/HomeView.vue'), meta: { title: '首页' } },
      { path: 'health', name: 'health', component: () => import('../views/HealthView.vue'), meta: { title: '我的健康' } },
      { path: 'report', name: 'report', component: () => import('../views/ReportView.vue'), meta: { title: '健康报告' } },
      { path: 'analysis', name: 'analysis', component: () => import('../views/AnalysisView.vue'), meta: { title: '健康分析' } },
      { path: 'plan', name: 'plan', component: () => import('../views/PlanView.vue'), meta: { title: '干预计划' } },
      { path: 'service', name: 'service', component: () => import('../views/ServiceView.vue'), meta: { title: '健康服务' } },
      { path: 'message', name: 'message', component: () => import('../views/MessageView.vue'), meta: { title: '消息通知' } },
      { path: 'settings', name: 'settings', component: () => import('../views/SettingsView.vue'), meta: { title: '设置' } }
    ]
  },
  { path: '/:pathMatch(.*)*', redirect: '/home' }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 全局前置守卫：未登录访问业务页重定向 /login
router.beforeEach((to) => {
  const userStore = useUserStore()
  if (to.name !== 'login' && !userStore.token) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (to.name === 'login' && userStore.token) {
    return { path: '/home' }
  }
  return true
})

export default router
""")

# ---------- api ----------
w("src/api/request.js", """
import axios from 'axios'
import { useUserStore } from '../stores/user'
import { toast } from '../utils/toast'
import router from '../router'

const request = axios.create({ baseURL: '/api', timeout: 10000 })

// 请求拦截器：统一注入 Bearer token
request.interceptors.request.use((config) => {
  const userStore = useUserStore()
  if (userStore.token) {
    config.headers.Authorization = 'Bearer ' + userStore.token
  }
  return config
})

// 响应拦截器：解包 Result{code,message,data}；401 清登录态跳登录页
request.interceptors.response.use(
  (res) => {
    const body = res.data
    if (body && typeof body.code === 'number') {
      if (body.code === 200) return body.data
      if (body.code === 401) {
        const userStore = useUserStore()
        userStore.clear()
        router.push({ name: 'login' })
        toast(body.message || '登录已过期，请重新登录')
        return Promise.reject(new Error(body.message))
      }
      toast(body.message || '请求失败')
      return Promise.reject(new Error(body.message || '请求失败'))
    }
    return body
  },
  (err) => {
    if (err.response && err.response.status === 401) {
      const userStore = useUserStore()
      userStore.clear()
      router.push({ name: 'login' })
      toast('登录已过期，请重新登录')
    } else {
      toast('网络连接失败，请稍后重试')
    }
    return Promise.reject(err)
  }
)

export default request
""")

w("src/api/auth.js", """
import request from './request'

export const login = (data) => request.post('/auth/login', data)
export const smsLogin = (data) => request.post('/auth/sms-login', data)
export const smsCode = (phone) => request.post('/auth/sms-code', null, { params: { phone } })
export const register = (data) => request.post('/auth/register', data)
export const logout = () => request.post('/auth/logout')
""")

w("src/api/home.js", """
import request from './request'

export const getSummary = () => request.get('/home/summary')
export const punch = () => request.post('/home/punch')
export const punchStatus = () => request.get('/home/punch/status')
""")

w("src/api/sign.js", """
import request from './request'

export const getTrend = (params) => request.get('/signs/trend', { params })
export const getStats = (params) => request.get('/signs/stats', { params })
export const getCompare = () => request.get('/signs/compare')
export const addSign = (data) => request.post('/signs', data)
export const getDevices = () => request.get('/devices')
export const updateDevice = (id, data) => request.put('/devices/' + id, data)
""")

w("src/api/report.js", """
import request from './request'

export const getReports = (params) => request.get('/reports', { params })
export const getReport = (id) => request.get('/reports/' + id)
export const archiveReport = (id, archived) => request.put('/reports/' + id + '/archive', { archived })
export const getAssessmentLatest = () => request.get('/assessment/latest')

/** 报告 PDF 下载：带 token 以 blob 拉取后触发保存 */
export async function downloadReport(id, title) {
  const res = await request.get('/reports/' + id + '/download', { responseType: 'blob' })
  const url = URL.createObjectURL(res)
  const a = document.createElement('a')
  a.href = url
  a.download = (title || '健康报告') + '.pdf'
  a.click()
  URL.revokeObjectURL(url)
}
""")

w("src/api/analysis.js", """
import request from './request'

export const getBpTrend = () => request.get('/analysis/bp-trend')
export const getDiabetesRisk = () => request.get('/analysis/diabetes-risk')
export const getRisks = () => request.get('/analysis/risks')
export const getPortrait = () => request.get('/analysis/portrait')
export const refreshAnalysis = () => request.post('/analysis/refresh')
""")

w("src/api/plan.js", """
import request from './request'

export const getMyPlans = () => request.get('/plans/mine')
export const joinPlan = (data) => request.post('/plans', data)
export const getPlanTasks = (planId) => request.get('/plans/' + planId + '/tasks')
export const toggleTask = (taskId) => request.put('/plans/tasks/' + taskId)
export const updatePlanStatus = (planId, status) => request.put('/plans/' + planId + '/status', { status })
export const getPlanEffect = (planId) => request.get('/plans/' + planId + '/effect')
export const getPlanLibrary = () => request.get('/plan-library')
""")

w("src/api/message.js", """
import request from './request'

export const getMessages = (type) => request.get('/messages', { params: { type } })
export const getUnreadCount = () => request.get('/messages/unread-count')
export const markRead = (id) => request.put('/messages/' + id + '/read')
export const readAll = () => request.put('/messages/read-all')
""")

w("src/api/user.js", """
import request from './request'

export const getProfile = () => request.get('/user/profile')
export const updateProfile = (data) => request.put('/user/profile', data)
export const getPreferences = () => request.get('/user/preferences')
export const savePreferences = (data) => request.put('/user/preferences', data)
export const saveTheme = (theme) => request.put('/user/theme', { theme })
export const getAchievements = () => request.get('/user/achievements')
""")

# ---------- stores ----------
w("src/stores/user.js", """
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import * as authApi from '../api/auth'
import * as userApi from '../api/user'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('hm_token') || '')
  const userId = ref(null)
  const name = ref('')
  const phone = ref('')
  const role = ref('')
  const avatar = ref('')
  const gender = ref('')
  const birthDate = ref('')
  const address = ref('')

  const isLoggedIn = computed(() => !!token.value)

  function setLogin(vo) {
    token.value = vo.token
    userId.value = vo.userId
    name.value = vo.name
    role.value = vo.role
    localStorage.setItem('hm_token', vo.token)
  }

  async function fetchProfile() {
    const p = await userApi.getProfile()
    userId.value = p.userId
    name.value = p.name
    phone.value = p.phone
    role.value = p.role
    avatar.value = p.avatar
    gender.value = p.gender
    birthDate.value = p.birthDate
    address.value = p.address
    return p
  }

  async function logout() {
    try { await authApi.logout() } catch (e) { /* 忽略 */ }
    clear()
  }

  function clear() {
    token.value = ''
    userId.value = null
    name.value = ''
    phone.value = ''
    role.value = ''
    localStorage.removeItem('hm_token')
  }

  return { token, userId, name, phone, role, avatar, gender, birthDate, address,
           isLoggedIn, setLogin, fetchProfile, logout, clear }
})
""")

w("src/stores/message.js", """
import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getUnreadCount } from '../api/message'

export const useMessageStore = defineStore('message', () => {
  const unreadCount = ref(0)
  let timer = null

  async function refreshUnread() {
    try {
      unreadCount.value = await getUnreadCount()
    } catch (e) { /* 静默 */ }
  }

  // 顶栏角标 60 秒轮询
  function startPolling() {
    if (timer) return
    refreshUnread()
    timer = setInterval(refreshUnread, 60000)
  }

  function stopPolling() {
    if (timer) { clearInterval(timer); timer = null }
  }

  return { unreadCount, refreshUnread, startPolling, stopPolling }
})
""")

w("src/stores/preference.js", """
import { defineStore } from 'pinia'
import { ref, watch } from 'vue'
import { getPreferences, savePreferences, saveTheme } from '../api/user'

const THEME_CLASS = { 默认蓝: 'theme-blue', 护眼绿: 'theme-green', 深色: 'theme-dark' }

export const usePreferenceStore = defineStore('preference', () => {
  const theme = ref(localStorage.getItem('hm_theme') || '默认蓝')
  const notify = ref({
    reportNotify: true, alertNotify: true, planNotify: true, achievementNotify: true
  })

  function applyTheme() {
    document.documentElement.dataset.theme = theme.value
  }

  async function fetch() {
    const p = await getPreferences()
    notify.value = {
      reportNotify: !!p.reportNotify,
      alertNotify: !!p.alertNotify,
      planNotify: !!p.planNotify,
      achievementNotify: !!p.achievementNotify
    }
    if (p.theme) {
      theme.value = p.theme
      localStorage.setItem('hm_theme', p.theme)
    }
    applyTheme()
  }

  async function toggle(key, value) {
    notify.value[key] = value
    await savePreferences(notify.value)
  }

  async function setTheme(t) {
    theme.value = t
    localStorage.setItem('hm_theme', t)
    applyTheme()
    await saveTheme(t)
  }

  return { theme, notify, fetch, toggle, setTheme, applyTheme }
})
""")

# ---------- utils ----------
w("src/utils/toast.js", """
let container = null

/** 轻量 toast 提示，替代原型中的 alert */
export function toast(msg, duration = 2500) {
  if (!container) {
    container = document.createElement('div')
    container.style.cssText = 'position:fixed;top:24px;left:50%;transform:translateX(-50%);z-index:9999;display:flex;flex-direction:column;gap:8px;align-items:center;'
    document.body.appendChild(container)
  }
  const el = document.createElement('div')
  el.textContent = msg
  el.style.cssText = 'background:rgba(17,24,39,.92);color:#fff;padding:10px 20px;border-radius:10px;font-size:14px;box-shadow:0 8px 24px rgba(0,0,0,.18);animation:hm-toast-in .2s ease;'
  container.appendChild(el)
  setTimeout(() => {
    el.style.opacity = '0'
    el.style.transition = 'opacity .3s'
    setTimeout(() => el.remove(), 320)
  }, duration)
}
""")

w("src/utils/format.js", """
/** 手机号脱敏：138****1234 */
export function maskPhone(phone) {
  if (!phone || phone.length < 7) return phone || ''
  return phone.slice(0, 3) + '****' + phone.slice(-4)
}

/** 体征类型元数据（与后端 RANGE/UNIT 对齐） */
export const SIGN_META = {
  heart: { name: '心率', unit: '次/分', color: '#ff4d4f' },
  bp: { name: '血压', unit: 'mmHg', color: '#1668ed' },
  glucose: { name: '血糖', unit: 'mmol/L', color: '#fa8c16' },
  weight: { name: '体重', unit: 'kg', color: '#13c2c2' },
  spo2: { name: '血氧', unit: '%', color: '#722ed1' },
  sleep: { name: '睡眠', unit: '小时', color: '#722ed1' },
  steps: { name: '步数', unit: '步', color: '#52c41a' }
}
""")

w("src/utils/chart.js", """
import * as echarts from 'echarts'
import { onMounted, onUnmounted, watch, shallowRef } from 'vue'

/** 统一坐标轴样式 */
export function baseGrid() {
  return {
    left: 40, right: 20, top: 30, bottom: 30,
    axisLine: { lineStyle: { color: '#e5e7eb' } }
  }
}

export function baseAxis(data, name) {
  return {
    type: 'category',
    boundaryGap: false,
    data,
    axisLine: { lineStyle: { color: '#e5e7eb' } },
    axisLabel: { color: '#8a94a6' },
    name
  }
}

export function valueAxis(color) {
  return {
    type: 'value',
    axisLabel: { color: '#8a94a6' },
    splitLine: { lineStyle: { color: '#f1f3f6' } }
  }
}

/** 平滑折线 + 渐变面积 series */
export function areaSeries(name, data, color) {
  return {
    name,
    type: 'line',
    smooth: true,
    symbol: 'circle',
    symbolSize: 6,
    data,
    itemStyle: { color },
    lineStyle: { width: 2.5, color },
    areaStyle: {
      color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
        { offset: 0, color: color + '44' },
        { offset: 1, color: color + '05' }
      ])
    }
  }
}

/**
 * ECharts 组合式函数：挂载初始化、option 响应式更新、resize 监听、卸载释放
 * @param {Ref<HTMLElement>} elRef 容器引用
 * @param {() => object} getOption 返回 option 的函数（响应式依赖会被 watch）
 */
export function useChart(elRef, getOption, deps = []) {
  const chart = shallowRef(null)

  function render() {
    if (chart.value && elRef.value) {
      chart.value.setOption(getOption(), true)
    }
  }

  onMounted(() => {
    if (!elRef.value) return
    chart.value = echarts.init(elRef.value)
    render()
    window.addEventListener('resize', resize)
  })

  function resize() {
    chart.value && chart.value.resize()
  }

  watch(deps.length ? deps : [getOption], render, { deep: true })

  onUnmounted(() => {
    window.removeEventListener('resize', resize)
    if (chart.value) {
      chart.value.dispose()
      chart.value = null
    }
  })

  return chart
}
""")

# ---------- components ----------
w("src/components/BaseIcon.vue", """
<template>
  <svg :viewSize="size" viewBox="0 0 24 24" :width="size" :height="size" fill="none"
       stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
    <g v-html="paths"></g>
  </svg>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  name: { type: String, required: true },
  size: { type: [Number, String], default: 24 }
})

// 原型内联 SVG path 字典，零外部依赖
const ICONS = {
  home:'<path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>',
  heart:'<path d="M20.8 6.6a5.5 5.5 0 0 0-7.8 0L12 7.6l-1-1a5.5 5.5 0 1 0-7.8 7.8l1 1L12 21l7.8-6.6 1-1a5.5 5.5 0 0 0 0-7.8z"/>',
  'heart-pulse':'<path d="M19 14c1.5-1.5 3-3.3 3-5.5A5.5 5.5 0 0 0 12 5 5.5 5.5 0 0 0 2 8.5c0 2.2 1.5 4 3 5.5l7 6 7-6z"/><path d="M3.5 12h3l2-4 3 8 2-4h4"/>',
  'file-text':'<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9l-6-6z"/><path d="M14 3v6h6"/><path d="M9 13h6M9 17h6"/>',
  'bar-chart':'<path d="M3 3v18h18"/><path d="M7 16v4" stroke-width="3"/><path d="M12 10v10" stroke-width="3"/><path d="M17 13v7" stroke-width="3"/>',
  'clipboard-list':'<rect x="6" y="4" width="12" height="17" rx="2"/><path d="M9 4V3a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v1"/><path d="M9 11h6M9 15h6"/>',
  'layout-grid':'<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
  bell:'<path d="M18 8a6 6 0 1 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.7 21a2 2 0 0 1-3.4 0"/>',
  settings:'<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>',
  phone:'<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2 4.2 2 2 0 0 1 4 2h3a2 2 0 0 1 2 1.7c.1.9.3 1.8.6 2.6a2 2 0 0 1-.5 2.1L8 9.6a16 16 0 0 0 6 6l1.2-1.1a2 2 0 0 1 2.1-.5c.8.3 1.7.5 2.6.6a2 2 0 0 1 1.7 2z"/>',
  lock:'<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
  eye:'<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7z"/><circle cx="12" cy="12" r="3"/>',
  'eye-off':'<path d="M17.9 17.9A10.9 10.9 0 0 1 12 20C5.5 20 2 12 2 12a18 18 0 0 1 4.1-5.9"/><path d="M9.9 5.1A10 10 0 0 1 12 4c6.5 0 10 8 10 8a18 18 0 0 1-2.9 4.1"/><path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"/><path d="M2 2l20 20"/>',
  check:'<path d="M20 6L9 17l-5-5"/>',
  'check-circle':'<circle cx="12" cy="12" r="9"/><path d="M8 12l3 3 5-6"/>',
  shield:'<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6l8-3z"/>',
  activity:'<path d="M3 12h4l3-8 4 16 3-8h4"/>',
  droplet:'<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/>',
  stethoscope:'<path d="M6 3v6a4 4 0 0 0 8 0V3"/><path d="M10 13a5 5 0 0 0 5 5 4 4 0 0 0 4-4"/><circle cx="18" cy="11" r="2"/>',
  'trending-up':'<path d="M3 17l6-6 4 4 7-7"/><path d="M17 8h4v4"/>',
  'trending-down':'<path d="M3 7l6 6 4-4 7 7"/><path d="M17 16h4v-4"/>',
  calendar:'<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 9h18M8 3v4M16 3v4"/>',
  edit:'<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4 12.5-12.5z"/>',
  user:'<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
  trophy:'<path d="M8 21h8M12 17v4"/><path d="M7 4h10v4a5 5 0 0 1-10 0V4z"/><path d="M17 5h2a2 2 0 0 1 0 4h-2M7 5H5a2 2 0 0 0 0 4h2"/>',
  lightbulb:'<path d="M9 18h6M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.3 1 2.3h6c0-1 .4-1.8 1-2.3A7 7 0 0 0 12 2z"/>',
  download:'<path d="M12 3v12M7 10l5 5 5-5"/><path d="M5 21h14"/>',
  'chevron-down':'<path d="M6 9l6 6 6-6"/>',
  logout:'<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="M16 17l5-5-5-5M21 12H9"/>',
  file:'<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9l-6-6z"/><path d="M14 3v6h6"/>',
  cross:'<path d="M12 3v18M3 12h18" stroke-width="3"/>',
  moon:'<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
  scale:'<path d="M12 3v18M5 7h14M7 7l-3 6a3 3 0 0 0 6 0L7 7zM17 7l-3 6a3 3 0 0 0 6 0l-3-6z"/>',
  award:'<circle cx="12" cy="9" r="6"/><path d="M8.5 14L7 22l5-3 5 3-1.5-8"/>',
  'plus-circle':'<circle cx="12" cy="12" r="9"/><path d="M12 8v8M8 12h8"/>',
  footprints:'<path d="M7 14c-1.7 0-3-1-3-2.5S5.3 9 7 9s3 1 3 2.5S8.7 14 7 14z"/><path d="M7 9c.6 0 1-.4 1-1s-.4-1-1-1-1 .4-1 1 .4 1 1 1zM9.5 8c.6 0 1-.4 1-1s-.4-1-1-1-1 .4-1 1 .4 1 1 1z"/><path d="M16 20c-1.7 0-3-1-3-2.5S14.3 15 16 15s3 1 3 2.5S17.7 20 16 20z"/><path d="M16 15c.6 0 1-.4 1-1s-.4-1-1-1-1 .4-1 1 .4 1 1 1zM18.5 14c.6 0 1-.4 1-1s-.4-1-1-1-1 .4-1 1 .4 1 1 1z"/>'
}

const paths = computed(() => ICONS[props.name] || '')
</script>
""")

w("src/components/AppShell.vue", """
<template>
  <div class="shell">
    <header class="topbar">
      <div class="brand" @click="$router.push('/home')">
        <span class="brand-logo"><BaseIcon name="cross" :size="18" /></span>
        <span class="brand-name">东软居民健康管理慢病干预平台</span>
      </div>
      <div class="topbar-right">
        <button class="icon-btn" :class="{ 'has-badge': msgStore.unreadCount > 0 }" @click="$router.push('/message')" title="消息通知">
          <BaseIcon name="bell" :size="20" />
          <span v-if="msgStore.unreadCount > 0" class="badge">{{ msgStore.unreadCount > 99 ? '99+' : msgStore.unreadCount }}</span>
        </button>
        <div class="user-chip" @click="$router.push('/service')">
          <span class="avatar">{{ userStore.name ? userStore.name[0] : '客' }}</span>
          <span class="user-name">{{ userStore.name || '用户' }}</span>
          <span class="role-tag">{{ userStore.role || '普通用户' }}</span>
        </div>
        <button class="icon-btn" @click="onLogout" title="退出登录">
          <BaseIcon name="logout" :size="20" />
        </button>
      </div>
    </header>

    <aside class="sidenav">
      <router-link v-for="item in menus" :key="item.path" :to="item.path"
                   class="nav-item" :class="{ active: $route.path === item.path }">
        <BaseIcon :name="item.icon" :size="20" />
        <span>{{ item.label }}</span>
      </router-link>
    </aside>

    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import BaseIcon from './BaseIcon.vue'
import { useUserStore } from '../stores/user'
import { useMessageStore } from '../stores/message'
import { usePreferenceStore } from '../stores/preference'

const router = useRouter()
const userStore = useUserStore()
const msgStore = useMessageStore()
const prefStore = usePreferenceStore()

const menus = [
  { path: '/home', label: '首页', icon: 'home' },
  { path: '/health', label: '我的健康', icon: 'heart-pulse' },
  { path: '/report', label: '健康报告', icon: 'file-text' },
  { path: '/analysis', label: '健康分析', icon: 'bar-chart' },
  { path: '/plan', label: '干预计划', icon: 'clipboard-list' },
  { path: '/service', label: '健康服务', icon: 'layout-grid' },
  { path: '/message', label: '消息通知', icon: 'bell' },
  { path: '/settings', label: '设置', icon: 'settings' }
]

async function onLogout() {
  await userStore.logout()
  msgStore.stopPolling()
  router.push('/login')
}

onMounted(() => {
  msgStore.startPolling()
  prefStore.fetch()
  if (!userStore.name) userStore.fetchProfile().catch(() => {})
})
</script>
""")

w("src/components/MetricCard.vue", """
<template>
  <div class="metric-card card">
    <div class="metric-icon" :style="{ background: color + '1a', color }">
      <BaseIcon :name="icon" :size="22" />
    </div>
    <div class="metric-body">
      <div class="metric-label">{{ label }}</div>
      <div class="metric-value">
        <template v-if="value !== null && value !== undefined">
          {{ value }}<span v-if="value2 !== null && value2 !== undefined" class="metric-sub">/{{ value2 }}</span>
          <span class="metric-unit">{{ unit }}</span>
        </template>
        <template v-else>--</template>
      </div>
      <div class="metric-range">{{ range }}</div>
    </div>
  </div>
</template>

<script setup>
import BaseIcon from './BaseIcon.vue'

defineProps({
  label: String,
  value: [Number, String],
  value2: [Number, String],
  unit: String,
  range: String,
  icon: String,
  color: String
})
</script>
""")

# ---------- style ----------
w("src/assets/style.css", """
:root {
  --primary: #1668ed;
  --primary-light: #e8f0fd;
  --red: #ff4d4f;
  --orange: #fa8c16;
  --green: #52c41a;
  --purple: #722ed1;
  --cyan: #13c2c2;
  --text-1: #1f2937;
  --text-2: #4b5563;
  --text-3: #8a94a6;
  --bg: #f4f6fa;
  --card-bg: #ffffff;
  --border: #e8ecf2;
  --radius: 14px;
  --shadow: 0 2px 12px rgba(31, 41, 55, .06);
}

:root[data-theme='护眼绿'] { --primary: #1a8f4c; --primary-light: #e6f5ec; --bg: #f1f7f2; }
:root[data-theme='深色'] {
  --primary: #3b82f6; --primary-light: #1e293b;
  --text-1: #f1f5f9; --text-2: #cbd5e1; --text-3: #94a3b8;
  --bg: #0f172a; --card-bg: #1e293b; --border: #334155;
  --shadow: 0 2px 12px rgba(0, 0, 0, .35);
}

* { margin: 0; padding: 0; box-sizing: border-box; }
body {
  font-family: 'PingFang SC', 'Microsoft YaHei', -apple-system, sans-serif;
  background: var(--bg); color: var(--text-1); font-size: 14px;
}

@keyframes hm-toast-in { from { opacity: 0; transform: translateY(-8px); } to { opacity: 1; } }

/* ---------- 布局 ---------- */
.shell { min-height: 100vh; }
.topbar {
  position: fixed; top: 0; left: 0; right: 0; height: 60px; z-index: 100;
  display: flex; align-items: center; justify-content: space-between;
  padding: 0 24px; background: var(--card-bg); border-bottom: 1px solid var(--border);
}
.brand { display: flex; align-items: center; gap: 10px; cursor: pointer; }
.brand-logo {
  width: 34px; height: 34px; border-radius: 10px; display: flex; align-items: center; justify-content: center;
  background: var(--primary); color: #fff;
}
.brand-name { font-size: 16px; font-weight: 700; color: var(--text-1); }
.topbar-right { display: flex; align-items: center; gap: 14px; }
.icon-btn {
  position: relative; border: none; background: none; cursor: pointer; color: var(--text-2);
  width: 36px; height: 36px; border-radius: 10px; display: flex; align-items: center; justify-content: center;
}
.icon-btn:hover { background: var(--primary-light); color: var(--primary); }
.badge {
  position: absolute; top: 2px; right: 2px; min-width: 16px; height: 16px; padding: 0 4px;
  background: var(--red); color: #fff; border-radius: 8px; font-size: 11px; line-height: 16px; text-align: center;
}
.user-chip { display: flex; align-items: center; gap: 8px; cursor: pointer; }
.avatar {
  width: 32px; height: 32px; border-radius: 50%; background: var(--primary-light); color: var(--primary);
  display: flex; align-items: center; justify-content: center; font-weight: 700;
}
.user-name { font-weight: 600; color: var(--text-1); }
.role-tag {
  font-size: 12px; padding: 2px 8px; border-radius: 6px;
  background: var(--primary-light); color: var(--primary);
}
.sidenav {
  position: fixed; top: 60px; bottom: 0; left: 0; width: 210px; padding: 16px 12px;
  background: var(--card-bg); border-right: 1px solid var(--border); display: flex; flex-direction: column; gap: 4px;
}
.nav-item {
  display: flex; align-items: center; gap: 12px; padding: 11px 14px; border-radius: 10px;
  color: var(--text-2); text-decoration: none; font-weight: 500; transition: all .15s;
}
.nav-item:hover { background: var(--primary-light); color: var(--primary); }
.nav-item.active { background: var(--primary); color: #fff; }
.main-content { margin: 60px 0 0 210px; padding: 24px; min-height: calc(100vh - 60px); }

/* ---------- 通用组件 ---------- */
.card {
  background: var(--card-bg); border-radius: var(--radius); box-shadow: var(--shadow);
  padding: 20px; border: 1px solid var(--border);
}
.page-title { font-size: 20px; font-weight: 700; margin-bottom: 18px; color: var(--text-1); }
.btn {
  border: none; border-radius: 10px; padding: 10px 20px; font-size: 14px; font-weight: 600;
  cursor: pointer; background: var(--primary); color: #fff; transition: opacity .15s;
}
.btn:hover { opacity: .88; }
.btn:disabled { opacity: .5; cursor: not-allowed; }
.btn-ghost { background: none; color: var(--primary); border: 1px solid var(--primary); }
.btn-sm { padding: 6px 14px; font-size: 13px; border-radius: 8px; }
.tag {
  display: inline-block; padding: 2px 10px; border-radius: 6px; font-size: 12px;
  background: var(--primary-light); color: var(--primary);
}
.input, .select {
  width: 100%; padding: 11px 14px; border: 1px solid var(--border); border-radius: 10px;
  font-size: 14px; color: var(--text-1); background: var(--card-bg); outline: none;
}
.input:focus, .select:focus { border-color: var(--primary); }
.tabs { display: flex; gap: 6px; margin-bottom: 18px; background: var(--card-bg); padding: 6px; border-radius: 12px; border: 1px solid var(--border); width: fit-content; }
.tab {
  border: none; background: none; padding: 8px 18px; border-radius: 8px; cursor: pointer;
  font-size: 14px; font-weight: 600; color: var(--text-2);
}
.tab.active { background: var(--primary); color: #fff; }
.empty { text-align: center; color: var(--text-3); padding: 48px 0; }
.grid { display: grid; gap: 16px; }
.grid-4 { grid-template-columns: repeat(4, 1fr); }
.grid-3 { grid-template-columns: repeat(3, 1fr); }
.grid-2 { grid-template-columns: repeat(2, 1fr); }
@media (max-width: 1200px) { .grid-4 { grid-template-columns: repeat(2, 1fr); } .grid-3 { grid-template-columns: repeat(2, 1fr); } }

/* ---------- 指标卡 ---------- */
.metric-card { display: flex; gap: 14px; align-items: center; }
.metric-icon { width: 48px; height: 48px; border-radius: 12px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.metric-label { color: var(--text-3); font-size: 13px; }
.metric-value { font-size: 24px; font-weight: 700; color: var(--text-1); }
.metric-sub { font-size: 18px; color: var(--text-3); }
.metric-unit { font-size: 13px; color: var(--text-3); margin-left: 4px; font-weight: 400; }
.metric-range { font-size: 12px; color: var(--text-3); margin-top: 2px; }

/* ---------- 登录页 ---------- */
.login-page { min-height: 100vh; display: flex; }
.login-hero {
  flex: 1.1; background: linear-gradient(135deg, #1668ed 0%, #4f8bff 60%, #7aa7ff 100%);
  color: #fff; display: flex; flex-direction: column; justify-content: center; padding: 60px;
}
.login-hero h1 { font-size: 34px; margin: 18px 0 12px; }
.login-hero p { opacity: .85; font-size: 15px; line-height: 1.8; max-width: 420px; }
.login-main { flex: 1; display: flex; align-items: center; justify-content: center; background: var(--bg); }
.login-card { width: 400px; background: var(--card-bg); border-radius: 18px; padding: 36px 32px; box-shadow: 0 10px 40px rgba(31,41,55,.1); }
.login-card h2 { font-size: 22px; margin-bottom: 24px; }
.field { margin-bottom: 16px; }
.field label { display: block; margin-bottom: 6px; font-size: 13px; color: var(--text-2); font-weight: 600; }
.input-wrap { position: relative; }
.input-wrap .icon-eye { position: absolute; right: 12px; top: 50%; transform: translateY(-50%); cursor: pointer; color: var(--text-3); background: none; border: none; }
.sms-row { display: flex; gap: 10px; }
.sms-row .input { flex: 1; }
.login-extra { display: flex; justify-content: space-between; align-items: center; margin: 6px 0 18px; font-size: 13px; color: var(--text-2); }
.login-btn { width: 100%; padding: 12px; font-size: 15px; }
.login-switch { text-align: center; margin-top: 16px; color: var(--text-3); font-size: 13px; }
.login-switch a { color: var(--primary); cursor: pointer; font-weight: 600; }

/* ---------- 表单/列表 ---------- */
.form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.list-item { display: flex; align-items: center; gap: 14px; padding: 14px 0; border-bottom: 1px solid var(--border); cursor: pointer; }
.list-item:last-child { border-bottom: none; }
.item-icon { width: 42px; height: 42px; border-radius: 12px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.item-title { font-weight: 700; color: var(--text-1); }
.item-title.unread { color: var(--primary); }
.item-content { color: var(--text-2); font-size: 13px; margin-top: 3px; }
.item-time { margin-left: auto; color: var(--text-3); font-size: 12px; white-space: nowrap; }

/* ---------- 进度条 ---------- */
.progress { height: 8px; background: var(--border); border-radius: 4px; overflow: hidden; }
.progress-bar { height: 100%; background: var(--primary); border-radius: 4px; transition: width .3s; }

/* ---------- 任务清单 ---------- */
.task-item { display: flex; align-items: center; gap: 10px; padding: 9px 0; }
.task-check {
  width: 20px; height: 20px; border-radius: 50%; border: 2px solid var(--border); cursor: pointer;
  display: flex; align-items: center; justify-content: center; color: #fff; flex-shrink: 0;
}
.task-check.done { background: var(--green); border-color: var(--green); }
.task-text.done { text-decoration: line-through; color: var(--text-3); }

/* ---------- 风险网格 ---------- */
.risk-card { text-align: center; padding: 18px; }
.risk-level { font-size: 15px; font-weight: 700; margin: 8px 0 4px; }
.risk-score { font-size: 26px; font-weight: 700; }
""")
print("DONE frontend part1")
