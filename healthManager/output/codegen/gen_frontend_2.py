# -*- coding: utf-8 -*-
"""生成 9 个视图页面"""
import os

F = r"D:\healthManager\frontend"

def w(path, content):
    p = os.path.join(F, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(content.strip() + "\n")
    print("W", path)

# ================= LoginView =================
w("src/views/LoginView.vue", """
<template>
  <div class="login-page">
    <div class="login-hero">
      <span class="brand-logo" style="width:48px;height:48px;background:rgba(255,255,255,.2)">
        <BaseIcon name="cross" :size="26" />
      </span>
      <h1>科学管理健康<br />享受品质生活</h1>
      <p>东软居民健康管理慢病干预平台，为您提供健康数据采集、体征趋势分析、慢病风险评估与个性化干预计划，陪伴您的每一次健康改变。</p>
    </div>
    <div class="login-main">
      <div class="login-card">
        <h2>{{ mode === 'register' ? '注册账号' : '欢迎登录' }}</h2>

        <div v-if="mode !== 'register'" class="tabs" style="width:100%">
          <button class="tab" :class="{ active: loginType === 'pwd' }" @click="loginType = 'pwd'">账号登录</button>
          <button class="tab" :class="{ active: loginType === 'sms' }" @click="loginType = 'sms'">验证码登录</button>
        </div>

        <div class="field">
          <label>手机号</label>
          <input class="input" v-model.trim="phone" maxlength="11" placeholder="请输入 11 位手机号" />
        </div>

        <div class="field" v-if="mode === 'register' || loginType === 'pwd'">
          <label>密码</label>
          <div class="input-wrap">
            <input class="input" v-model="password" :type="showPwd ? 'text' : 'password'" placeholder="请输入密码" @keyup.enter="submit" />
            <button class="icon-eye" type="button" @click="showPwd = !showPwd">
              <BaseIcon :name="showPwd ? 'eye-off' : 'eye'" :size="18" />
            </button>
          </div>
        </div>

        <div class="field" v-if="mode !== 'register' && loginType === 'sms'">
          <label>短信验证码</label>
          <div class="sms-row">
            <input class="input" v-model.trim="smsCode" maxlength="6" placeholder="6 位验证码" />
            <button class="btn btn-ghost" style="white-space:nowrap" :disabled="countdown > 0" @click="sendCode">
              {{ countdown > 0 ? countdown + 's 后重发' : '获取验证码' }}
            </button>
          </div>
        </div>

        <div class="field" v-if="mode === 'register'">
          <label>姓名</label>
          <input class="input" v-model.trim="name" placeholder="请输入真实姓名" />
        </div>

        <div v-if="mode === 'login' && loginType === 'pwd'" class="login-extra">
          <label style="cursor:pointer">
            <input type="checkbox" v-model="remember" /> 记住账号
          </label>
          <span>忘记密码请联系管理员</span>
        </div>

        <button class="btn login-btn" :disabled="loading" @click="submit">
          {{ loading ? '处理中...' : (mode === 'register' ? '立即注册' : '登 录') }}
        </button>

        <div class="login-switch">
          <template v-if="mode !== 'register'">
            还没有账号？<a @click="mode = 'register'">立即注册</a>
          </template>
          <template v-else>
            已有账号？<a @click="mode = 'login'">返回登录</a>
          </template>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import BaseIcon from '../components/BaseIcon.vue'
import { login, smsLogin, smsCode, register } from '../api/auth'
import { useUserStore } from '../stores/user'
import { toast } from '../utils/toast'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const mode = ref('login')        // login | register
const loginType = ref('pwd')     // pwd | sms
const phone = ref('')
const password = ref('')
const smsCode = ref('')
const name = ref('')
const remember = ref(true)
const showPwd = ref(false)
const loading = ref(false)
const countdown = ref(0)
let timer = null

onMounted(() => {
  const saved = localStorage.getItem('hm_phone')
  if (saved) phone.value = saved
})

function validatePhone() {
  if (!/^1\\d{10}$/.test(phone.value)) {
    toast('请输入正确的 11 位手机号')
    return false
  }
  return true
}

async function sendCode() {
  if (!validatePhone()) return
  try {
    const devCode = await smsCode(phone.value)
    toast('验证码已发送：' + devCode + '（开发环境直接返回）', 4000)
    countdown.value = 60
    timer = setInterval(() => {
      countdown.value--
      if (countdown.value <= 0) clearInterval(timer)
    }, 1000)
  } catch (e) { /* 拦截器已提示 */ }
}

async function submit() {
  if (!validatePhone()) return
  loading.value = true
  try {
    if (mode.value === 'register') {
      if (!password.value) { toast('请输入密码'); return }
      if (!name.value) { toast('请输入姓名'); return }
      await register({ phone: phone.value, password: password.value, name: name.value })
      toast('注册成功，请登录')
      mode.value = 'login'
      return
    }
    if (remember.value) localStorage.setItem('hm_phone', phone.value)
    else localStorage.removeItem('hm_phone')

    let vo
    if (loginType.value === 'pwd') {
      if (!password.value) { toast('请输入密码'); return }
      vo = await login({ phone: phone.value, password: password.value })
    } else {
      if (!/^\\d{6}$/.test(smsCode.value)) { toast('请输入 6 位验证码'); return }
      vo = await smsLogin({ phone: phone.value, code: smsCode.value })
    }
    userStore.setLogin(vo)
    await userStore.fetchProfile()
    router.push(route.query.redirect || '/home')
  } catch (e) { /* 拦截器已提示 */ }
  finally { loading.value = false }
}
</script>
""")

# ================= HomeView =================
w("src/views/HomeView.vue", """
<template>
  <div>
    <div class="card" style="margin-bottom:18px;background:linear-gradient(135deg,#1668ed,#4f8bff);color:#fff;border:none">
      <div style="display:flex;align-items:center;justify-content:space-between">
        <div>
          <div style="font-size:20px;font-weight:700">{{ greeting }}，{{ userStore.name || '用户' }}</div>
          <div style="opacity:.85;margin-top:6px">{{ todayText }}，坚持记录体征，健康看得见。</div>
        </div>
        <div style="text-align:center">
          <button class="btn" style="background:#fff;color:#1668ed" :disabled="punched" @click="doPunch">
            {{ punched ? '今日已打卡' : '立即打卡' }}
          </button>
          <div style="margin-top:8px;font-size:13px;opacity:.9">
            <BaseIcon name="footprints" :size="14" style="vertical-align:-2px" />
            连续打卡 {{ streak }} 天
          </div>
        </div>
      </div>
    </div>

    <div class="grid grid-4">
      <MetricCard v-for="c in summary" :key="c.type" :label="c.name" :value="fmt(c.value)"
        :value2="fmt(c.value2)" :unit="c.unit" :range="c.range" :icon="iconOf(c.type)" :color="colorOf(c.type)" />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import MetricCard from '../components/MetricCard.vue'
import BaseIcon from '../components/BaseIcon.vue'
import { getSummary, punch, punchStatus } from '../api/home'
import { useUserStore } from '../stores/user'
import { SIGN_META } from '../utils/format'
import { toast } from '../utils/toast'

const userStore = useUserStore()
const summary = ref([])
const punched = ref(false)
const streak = ref(0)

const greeting = computed(() => {
  const h = new Date().getHours()
  if (h < 6) return '凌晨好'
  if (h < 12) return '上午好'
  if (h < 14) return '中午好'
  if (h < 18) return '下午好'
  return '晚上好'
})
const todayText = computed(() => {
  const d = new Date()
  const week = ['日', '一', '二', '三', '四', '五', '六'][d.getDay()]
  return d.getMonth() + 1 + ' 月 ' + d.getDate() + ' 日 星期' + week
})

function iconOf(type) {
  return { heart: 'heart-pulse', bp: 'activity', glucose: 'droplet', steps: 'footprints' }[type] || 'heart'
}
function colorOf(type) {
  return SIGN_META[type] ? SIGN_META[type].color : '#1668ed'
}
function fmt(v) {
  if (v === null || v === undefined) return null
  return Number(v)
}

async function load() {
  summary.value = await getSummary()
  punched.value = await punchStatus()
}

async function doPunch() {
  try {
    const r = await punch()
    punched.value = r.punched
    streak.value = r.streak
    toast(r.punched ? '今日已打过卡啦，明天再来～' : '打卡成功！已连续打卡 ' + r.streak + ' 天')
  } catch (e) { /* 已提示 */ }
}

onMounted(load)
</script>
""")

# ================= HealthView =================
w("src/views/HealthView.vue", """
<template>
  <div>
    <h1 class="page-title">我的健康</h1>
    <div class="tabs">
      <button class="tab" :class="{ active: tab === 'data' }" @click="tab = 'data'">体征数据</button>
      <button class="tab" :class="{ active: tab === 'trend' }" @click="tab = 'trend'">趋势分析</button>
      <button class="tab" :class="{ active: tab === 'device' }" @click="tab = 'device'">设备管理</button>
    </div>

    <!-- 体征数据 -->
    <div v-if="tab === 'data'" class="grid" style="grid-template-columns:200px 1fr;align-items:start">
      <div class="card" style="padding:10px">
        <div v-for="(m, t) in signNav" :key="t" class="nav-item"
             :class="{ active: current === t }" :style="navStyle(t)" @click="switchType(t)">
          <span class="dot" :style="{ background: m.color }"></span>
          <span>{{ m.name }}</span>
        </div>
      </div>
      <div>
        <div class="card" style="margin-bottom:16px">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px">
            <b>{{ signNav[current].name }}趋势</b>
            <div class="tabs" style="margin:0">
              <button v-for="r in ['7d', '30d', '90d']" :key="r" class="tab btn-sm"
                      :class="{ active: range === r }" @click="switchRange(r)">
                {{ { '7d': '近 7 天', '30d': '近 30 天', '90d': '近 90 天' }[r] }}
              </button>
            </div>
          </div>
          <div ref="trendEl" style="height:300px"></div>
        </div>
        <div class="grid grid-3" style="margin-bottom:16px">
          <div class="card" style="text-align:center"><div class="metric-label">平均{{ signNav[current].name }}</div><div class="metric-value">{{ stats.avg ?? '--' }}<span class="metric-unit">{{ stats.unit }}</span></div></div>
          <div class="card" style="text-align:center"><div class="metric-label">最高</div><div class="metric-value">{{ stats.max ?? '--' }}<span class="metric-unit">{{ stats.unit }}</span></div></div>
          <div class="card" style="text-align:center"><div class="metric-label">最低</div><div class="metric-value">{{ stats.min ?? '--' }}<span class="metric-unit">{{ stats.unit }}</span></div></div>
        </div>
        <div class="card">
          <b style="display:block;margin-bottom:12px"><BaseIcon name="plus-circle" :size="16" style="vertical-align:-3px" /> 手动录入{{ signNav[current].name }}</b>
          <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap">
            <input class="input" style="width:140px" v-model="form.value" :placeholder="current === 'bp' ? '收缩压' : '测量值'" />
            <input v-if="current === 'bp'" class="input" style="width:140px" v-model="form.value2" placeholder="舒张压" />
            <button class="btn btn-sm" @click="submitSign">录入</button>
          </div>
        </div>
      </div>
    </div>

    <!-- 趋势分析 -->
    <div v-else-if="tab === 'trend'" class="card">
      <b style="display:block;margin-bottom:12px">近 7 天综合趋势对比（血糖 ×10 归一化）</b>
      <div ref="compareEl" style="height:360px"></div>
    </div>

    <!-- 设备管理 -->
    <div v-else class="card">
      <b style="display:block;margin-bottom:8px">我的设备</b>
      <div v-if="!devices.length" class="empty">暂无绑定设备</div>
      <div v-for="d in devices" :key="d.deviceId" class="list-item">
        <div class="item-icon" style="background:var(--primary-light);color:var(--primary)"><BaseIcon name="stethoscope" :size="20" /></div>
        <div>
          <div class="item-title">{{ d.deviceName }}</div>
          <div class="item-content">{{ d.deviceType }} · 电量 {{ d.battery }}% · 绑定于 {{ d.bindTime }}</div>
        </div>
        <span class="tag" :style="{ background: d.status === '已连接' ? 'var(--primary-light)' : 'var(--border)', marginLeft: 'auto' }">{{ d.status }}</span>
        <button class="btn btn-sm" :class="d.status === '已连接' ? 'btn-ghost' : ''" @click="toggleDevice(d)">
          {{ d.status === '已连接' ? '断开' : '连接' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, watch, nextTick } from 'vue'
import BaseIcon from '../components/BaseIcon.vue'
import { getTrend, getStats, getCompare, addSign, getDevices, updateDevice } from '../api/sign'
import { useChart, baseGrid, baseAxis, valueAxis, areaSeries } from '../utils/chart'
import { SIGN_META } from '../utils/format'
import { toast } from '../utils/toast'

const tab = ref('data')
const current = ref('heart')
const range = ref('7d')
const trendEl = ref(null)
const compareEl = ref(null)
const stats = reactive({ avg: null, max: null, min: null, unit: '' })
const devices = ref([])
const form = reactive({ value: '', value2: '' })

const signNav = {
  heart: { name: '心率', color: '#ff4d4f' },
  bp: { name: '血压', color: '#1668ed' },
  glucose: { name: '血糖', color: '#fa8c16' },
  weight: { name: '体重', color: '#13c2c2' },
  spo2: { name: '血氧', color: '#722ed1' },
  sleep: { name: '睡眠', color: '#722ed1' }
}

function navStyle(t) {
  return current.value === t ? { background: signNav[t].color + '14', color: signNav[t].color, fontWeight: 700 } : {}
}

const trendChart = useChart(trendEl, () => {
  const meta = SIGN_META[current.value]
  const series = [areaSeries(meta.name, trendData.values, meta.color)]
  if (current.value === 'bp' && trendData.values2) {
    series.push(areaSeries('舒张压', trendData.values2, '#52c41a'))
  }
  const min = Math.min(...(trendData.values.length ? trendData.values : [0]))
  const max = Math.max(...(trendData.values.length ? trendData.values : [1]))
  return {
    grid: baseGrid(),
    legend: { top: 0, textStyle: { color: '#8a94a6' } },
    tooltip: { trigger: 'axis' },
    xAxis: baseAxis(trendData.dates),
    yAxis: { ...valueAxis(), min: Math.floor(min - 5), max: Math.ceil(max + 5) },
    series
  }
}, [range, current])

const compareChart = useChart(compareEl, () => ({
  grid: baseGrid(),
  legend: { top: 0, textStyle: { color: '#8a94a6' } },
  tooltip: { trigger: 'axis' },
  xAxis: baseAxis(compareData.dates),
  yAxis: valueAxis(),
  series: [
    areaSeries('心率', compareData.heart, '#ff4d4f'),
    areaSeries('收缩压', compareData.bp, '#1668ed'),
    areaSeries('血糖×10', compareData.glucose, '#fa8c16')
  ]
}), [tab])

const trendData = reactive({ dates: [], values: [], values2: null })
const compareData = reactive({ dates: [], heart: [], bp: [], glucose: [] })

async function loadTrend() {
  const [t, s] = await Promise.all([
    getTrend({ signType: current.value, range: range.value }),
    getStats({ signType: current.value, range: range.value })
  ])
  trendData.dates = t.dates || []
  trendData.values = t.values || []
  trendData.values2 = t.values2 || null
  Object.assign(stats, s)
}

async function loadCompare() {
  const c = await getCompare()
  Object.assign(compareData, c)
}

async function loadDevices() {
  devices.value = await getDevices()
}

function switchType(t) {
  current.value = t
  loadTrend()
}
function switchRange(r) {
  range.value = r
  loadTrend()
}

async function submitSign() {
  if (form.value === '' || isNaN(Number(form.value))) { toast('请输入有效测量值'); return }
  const body = { signType: current.value, value: Number(form.value) }
  if (current.value === 'bp') {
    if (form.value2 === '' || isNaN(Number(form.value2))) { toast('请输入舒张压'); return }
    body.value2 = Number(form.value2)
  }
  try {
    await addSign(body)
    toast('录入成功')
    form.value = ''
    form.value2 = ''
    loadTrend()
  } catch (e) { /* 已提示 */ }
}

async function toggleDevice(d) {
  const next = d.status === '已连接' ? '未连接' : '已连接'
  await updateDevice(d.deviceId, { status: next })
  d.status = next
}

watch(tab, async (v) => {
  await nextTick()
  if (v === 'data') loadTrend()
  if (v === 'trend') loadCompare()
  if (v === 'device') loadDevices()
})

onMounted(loadTrend)
</script>
""")

print("DONE frontend part2a")
