<template>
  <div>
    <h1 class="page-title">我的健康</h1>
    <div class="tabs">
      <button class="tab" :class="{ active: tab === 'data' }" @click="tab = 'data'">
        <BaseIcon name="heart-pulse" :size="15" style="vertical-align:-3px" /> 体征数据
      </button>
      <button class="tab" :class="{ active: tab === 'trend' }" @click="tab = 'trend'">
        <BaseIcon name="bar-chart" :size="15" style="vertical-align:-3px" /> 趋势分析
      </button>
      <button class="tab" :class="{ active: tab === 'device' }" @click="tab = 'device'">
        <BaseIcon name="stethoscope" :size="15" style="vertical-align:-3px" /> 设备管理
      </button>
    </div>

    <!-- 体征数据 -->
    <div v-show="tab === 'data'" class="grid" style="grid-template-columns:200px 1fr;align-items:start">
      <div class="card" style="padding:10px">
        <div v-for="(m, t) in signNav" :key="t" class="nav-item"
             :class="{ active: current === t }" :style="navStyle(t)" @click="switchType(t)">
          <BaseIcon :name="m.icon" :size="16" style="vertical-align:-3px" />
          <span style="margin-left:8px">{{ m.name }}</span>
        </div>
      </div>
      <div>
        <div class="card" style="margin-bottom:16px">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;flex-wrap:wrap;gap:8px">
            <b>{{ signNav[current].name }}趋势</b>
            <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
              <div class="tabs" style="margin:0">
                <button v-for="r in ranges" :key="r.value" class="tab btn-sm"
                        :class="{ active: range === r.value }" @click="switchRange(r.value)">
                  {{ r.label }}
                </button>
              </div>
              <template v-if="range === 'custom'">
                <input class="input" type="date" style="width:150px" v-model="custom.begin" />
                <span style="color:var(--text-3)">至</span>
                <input class="input" type="date" style="width:150px" v-model="custom.end" />
                <button class="btn btn-sm" @click="loadTrend">查询</button>
              </template>
            </div>
          </div>
          <div v-if="!trendData.dates.length" class="empty" style="height:300px;display:flex;align-items:center;justify-content:center">
            {{ range === 'custom' && !custom.begin ? '请选择起止日期' : '该时间段暂无数据' }}
          </div>
          <div v-show="trendData.dates.length" ref="trendEl" style="height:300px"></div>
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
    <div v-show="tab === 'trend'" class="card">
      <b style="display:block;margin-bottom:12px">近 7 天综合趋势对比（血糖 ×10 归一化）</b>
      <div v-if="!compareData.dates.length" class="empty" style="height:360px;display:flex;align-items:center;justify-content:center">暂无对比数据</div>
      <div v-show="compareData.dates.length" ref="compareEl" style="height:360px"></div>
    </div>

    <!-- 设备管理 -->
    <div v-show="tab === 'device'" class="card">
      <b style="display:block;margin-bottom:8px">我的设备</b>
      <div v-if="!devices.length" class="empty">暂无绑定设备</div>
      <div v-for="d in devices" :key="d.deviceId" class="list-item">
        <div class="item-icon" style="background:var(--primary-light);color:var(--primary)"><BaseIcon name="stethoscope" :size="20" /></div>
        <div>
          <div class="item-title">{{ d.deviceName }}</div>
          <div class="item-content">{{ d.deviceType }} · 电量 {{ d.battery }}% · 绑定于 {{ fmtDateTime(d.bindTime) }}</div>
        </div>
        <span class="tag" :style="{ background: d.status === '已连接' ? 'var(--primary-light)' : 'var(--border)', marginLeft: 'auto' }">{{ d.status }}</span>
        <button class="btn btn-sm" :class="d.status === '已连接' ? 'btn-ghost' : ''" :disabled="d._busy" @click="toggleDevice(d)">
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
import { SIGN_META, fmtDateTime } from '../utils/format'
import { toast } from '../utils/toast'

const tab = ref('data')
const current = ref('heart')
const range = ref('7d')
const trendEl = ref(null)
const compareEl = ref(null)
const stats = reactive({ avg: null, max: null, min: null, unit: '' })
const devices = ref([])
const form = reactive({ value: '', value2: '' })
const custom = reactive({ begin: '', end: '' })

const ranges = [
  { value: '7d', label: '近 7 天' },
  { value: '30d', label: '近 30 天' },
  { value: '90d', label: '近 90 天' },
  { value: 'custom', label: '自定义' }
]

const signNav = {
  heart: { name: '心率', color: '#ff4d4f', icon: 'heart-pulse' },
  bp: { name: '血压', color: '#1668ed', icon: 'activity' },
  glucose: { name: '血糖', color: '#fa8c16', icon: 'droplet' },
  weight: { name: '体重', color: '#13c2c2', icon: 'activity' },
  spo2: { name: '血氧', color: '#722ed1', icon: 'droplet' },
  sleep: { name: '睡眠', color: '#722ed1', icon: 'moon' }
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
  // 纵轴范围必须覆盖全部序列（血压的收缩压/舒张压数值差一倍，只看 values 会把舒张压挤到轴外）
  const all = [...trendData.values, ...(trendData.values2 || [])]
  const min = all.length ? Math.min(...all) : 0
  const max = all.length ? Math.max(...all) : 1
  return {
    grid: baseGrid(),
    legend: { top: 0, textStyle: { color: '#8a94a6' } },
    tooltip: { trigger: 'axis' },
    xAxis: baseAxis(trendData.dates),
    yAxis: { ...valueAxis(), min: Math.floor(min - 5), max: Math.ceil(max + 5) },
    series
  }
})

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
}))

const trendData = reactive({ dates: [], values: [], values2: null })
const compareData = reactive({ dates: [], heart: [], bp: [], glucose: [] })

function signParams() {
  const params = { signType: current.value, range: range.value }
  if (range.value === 'custom') {
    params.begin = custom.begin || undefined
    params.end = custom.end || undefined
  }
  return params
}

async function loadTrend() {
  if (range.value === 'custom' && (!custom.begin || !custom.end)) {
    trendData.dates = []
    trendData.values = []
    trendData.values2 = null
    Object.assign(stats, { avg: null, max: null, min: null })
    return
  }
  try {
    const [t, s] = await Promise.all([getTrend(signParams()), getStats(signParams())])
    trendData.dates = t.dates || []
    trendData.values = t.values || []
    trendData.values2 = t.values2 || null
    Object.assign(stats, { avg: null, max: null, min: null, unit: '' }, s)
    await nextTick()
    trendChart.refresh()
  } catch (e) { /* 已提示 */ }
}

async function loadCompare() {
  try {
    Object.assign(compareData, await getCompare())
    await nextTick()
    compareChart.refresh()
  } catch (e) { /* 已提示 */ }
}

async function loadDevices() {
  try {
    devices.value = await getDevices()
  } catch (e) { /* 已提示 */ }
}

function switchType(t) {
  current.value = t
  loadTrend()
}
function switchRange(r) {
  range.value = r
  if (r !== 'custom') {
    loadTrend()
  }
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
  const prev = d.status
  const next = prev === '已连接' ? '未连接' : '已连接'
  d._busy = true
  d.status = next
  try {
    await updateDevice(d.deviceId, { status: next })
  } catch (e) {
    d.status = prev // 失败回滚，避免界面与后端不一致
  } finally {
    d._busy = false
  }
}

watch(tab, async (v) => {
  await nextTick()
  if (v === 'data') loadTrend()
  if (v === 'trend') loadCompare()
  if (v === 'device') loadDevices()
})

onMounted(loadTrend)
</script>
