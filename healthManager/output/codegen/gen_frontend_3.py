# -*- coding: utf-8 -*-
"""生成剩余视图：Report / Analysis / Plan / Service / Message / Settings"""
import os

F = r"D:\healthManager\frontend"

def w(path, content):
    p = os.path.join(F, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(content.strip() + "\n")
    print("W", path)

# ================= ReportView =================
w("src/views/ReportView.vue", """
<template>
  <div>
    <h1 class="page-title">健康报告</h1>
    <div class="tabs">
      <button class="tab" :class="{ active: tab === 'list' }" @click="tab = 'list'">体检报告</button>
      <button class="tab" :class="{ active: tab === 'assess' }" @click="tab = 'assess'">健康评估</button>
      <button class="tab" :class="{ active: tab === 'archive' }" @click="tab = 'archive'">报告归档</button>
    </div>

    <div v-if="tab === 'list' || tab === 'archive'" class="card">
      <div v-if="!reports.length" class="empty">暂无报告</div>
      <div v-for="r in reports" :key="r.reportId" class="list-item">
        <div class="item-icon" :style="{ background: bgOf(r.status), color: colorOf(r.status) }">
          <BaseIcon name="file-text" :size="20" />
        </div>
        <div>
          <div class="item-title">{{ r.title }}</div>
          <div class="item-content">{{ r.reportType }} · {{ r.reportDate }} · 结论：{{ r.status }}
            <span v-if="r.score !== null"> · 评分 {{ r.score }}</span></div>
        </div>
        <div style="margin-left:auto;display:flex;gap:8px">
          <button class="btn btn-sm" :disabled="!r.fileUrl" @click="download(r)">
            <BaseIcon name="download" :size="14" style="vertical-align:-2px" /> 下载
          </button>
          <button class="btn btn-sm btn-ghost" @click="archive(r)">
            {{ r.isArchived === 1 ? '取消归档' : '归档' }}
          </button>
        </div>
      </div>
    </div>

    <div v-else class="grid grid-2">
      <div class="card">
        <b style="display:block;margin-bottom:12px">健康评分趋势</b>
        <div ref="scoreEl" style="height:300px"></div>
      </div>
      <div class="card" style="text-align:center">
        <b style="display:block;margin-bottom:12px">当前健康评分</b>
        <div ref="gaugeEl" style="height:300px"></div>
        <div style="color:var(--text-3)">{{ assess.title || '暂无评估数据' }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import BaseIcon from '../components/BaseIcon.vue'
import { getReports, archiveReport, getAssessmentLatest, downloadReport } from '../api/report'
import { useChart, baseGrid, baseAxis, valueAxis, areaSeries } from '../utils/chart'
import { toast } from '../utils/toast'

const tab = ref('list')
const reports = ref([])
const assess = ref({})

const scoreEl = ref(null)
const gaugeEl = ref(null)

const scoreChart = useChart(scoreEl, () => ({
  grid: baseGrid(),
  tooltip: { trigger: 'axis' },
  xAxis: baseAxis(assess.value.dates || []),
  yAxis: { ...valueAxis(), min: 0, max: 100 },
  series: [areaSeries('健康评分', assess.value.scores || [], '#1668ed')]
}), [tab])

const gaugeChart = useChart(gaugeEl, () => {
  const score = assess.value.score == null ? 0 : assess.value.score
  return {
    series: [{
      type: 'gauge', min: 0, max: 100, startAngle: 210, endAngle: -30,
      progress: { show: true, width: 16, itemStyle: { color: score >= 80 ? '#52c41a' : score >= 60 ? '#fa8c16' : '#ff4d4f' } },
      axisLine: { lineStyle: { width: 16, color: [[1, '#f1f3f6']] } },
      axisTick: { show: false }, splitLine: { show: false }, axisLabel: { show: false },
      pointer: { show: false }, detail: {
        valueAnimation: true, fontSize: 36, offsetCenter: [0, 0],
        formatter: '{value}', color: '#1f2937'
      },
      data: [{ value: score }]
    }]
  }
}, [tab])

function bgOf(status) {
  return { 正常: '#eef9ec', 良好: '#e8f0fd', 异常: '#ffefe8' }[status] || '#e8f0fd'
}
function colorOf(status) {
  return { 正常: '#52c41a', 良好: '#1668ed', 异常: '#ff4d4f' }[status] || '#1668ed'
}

async function load() {
  const type = tab.value === 'list' ? '体检报告' : undefined
  const params = tab.value === 'archive' ? { archived: 1 } : { type }
  reports.value = await getReports(params)
}

async function loadAssess() {
  assess.value = await getAssessmentLatest()
}

async function archive(r) {
  await archiveReport(r.reportId, r.isArchived === 1 ? 0 : 1)
  toast(r.isArchived === 1 ? '已取消归档' : '已归档')
  load()
}

async function download(r) {
  try {
    await downloadReport(r.reportId, r.title)
    toast('开始下载')
  } catch (e) { /* 已提示 */ }
}

watch(tab, async (v) => {
  await nextTick()
  if (v === 'assess') loadAssess()
  else load()
})

onMounted(load)
</script>
""")

# ================= AnalysisView =================
w("src/views/AnalysisView.vue", """
<template>
  <div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:18px">
      <h1 class="page-title" style="margin:0">健康分析</h1>
      <button class="btn btn-sm" :disabled="refreshing" @click="doRefresh">
        {{ refreshing ? '分析中...' : '重新分析' }}
      </button>
    </div>
    <div class="tabs">
      <button class="tab" :class="{ active: tab === 'trend' }" @click="tab = 'trend'">健康趋势</button>
      <button class="tab" :class="{ active: tab === 'risk' }" @click="tab = 'risk'">风险评估</button>
      <button class="tab" :class="{ active: tab === 'portrait' }" @click="tab = 'portrait'">健康画像</button>
    </div>

    <div v-if="tab === 'trend'" class="grid grid-2">
      <div class="card">
        <b style="display:block;margin-bottom:12px">近 7 天血压趋势</b>
        <div ref="bpEl" style="height:300px"></div>
      </div>
      <div class="card" style="text-align:center">
        <b style="display:block;margin-bottom:12px">糖尿病风险</b>
        <div ref="diaEl" style="height:260px"></div>
        <div style="font-size:13px;color:var(--text-3)">
          {{ diaDeltaText }} · {{ dia.riskLevel || '暂无数据' }}
        </div>
      </div>
      <div class="card grid-2" style="grid-column:1/-1;display:flex;gap:14px;align-items:flex-start">
        <div class="item-icon" style="background:#fff8e6;color:#fa8c16"><BaseIcon name="lightbulb" :size="22" /></div>
        <div style="color:var(--text-2);line-height:1.8">{{ dia.advice || '完成体征记录后点击「重新分析」获取个性化建议。' }}</div>
      </div>
    </div>

    <div v-else-if="tab === 'risk'" class="grid grid-4">
      <div v-if="!risks.length" class="empty" style="grid-column:1/-1">暂无风险评估，请先「重新分析」</div>
      <div v-for="r in risks" :key="r.disease" class="card risk-card">
        <div style="font-weight:700">{{ r.disease }}</div>
        <div class="risk-score" :style="{ color: riskColor(r.riskLevel) }">{{ r.score }}</div>
        <div class="risk-level" :style="{ color: riskColor(r.riskLevel) }">{{ r.riskLevel }}</div>
        <div style="font-size:12px;color:var(--text-3);margin-top:6px">{{ r.advice }}</div>
      </div>
    </div>

    <div v-else class="grid grid-2">
      <div class="card">
        <b style="display:block;margin-bottom:12px">健康画像（六维评分）</b>
        <div ref="radarEl" style="height:360px"></div>
      </div>
      <div class="card">
        <b style="display:block;margin-bottom:12px">分析结论</b>
        <div style="color:var(--text-2);line-height:2">{{ portrait.conclusion || '暂无画像数据，请先「重新分析」。' }}</div>
        <div v-if="portrait.analysisDate" style="margin-top:16px;color:var(--text-3);font-size:12px">分析日期：{{ portrait.analysisDate }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch, nextTick } from 'vue'
import BaseIcon from '../components/BaseIcon.vue'
import { getBpTrend, getDiabetesRisk, getRisks, getPortrait, refreshAnalysis } from '../api/analysis'
import { useChart, baseGrid, baseAxis, valueAxis, areaSeries } from '../utils/chart'
import { toast } from '../utils/toast'

const tab = ref('trend')
const refreshing = ref(false)
const bp = reactive({ dates: [], sys: [], dia: [] })
const dia = ref({})
const risks = ref([])
const portrait = ref({})

const bpEl = ref(null)
const diaEl = ref(null)
const radarEl = ref(null)

const diaDeltaText = computed(() => {
  const d = dia.value.delta
  if (d === null || d === undefined) return '暂无对比'
  if (d === 0) return '较上次无变化'
  return d > 0 ? '较上次上升 ' + d + ' 分' : '较上次下降 ' + Math.abs(d) + ' 分'
})

function riskColor(level) {
  return { 低风险: '#52c41a', 中风险: '#fa8c16', 高风险: '#ff4d4f' }[level] || '#8a94a6'
}

const bpChart = useChart(bpEl, () => ({
  grid: baseGrid(),
  legend: { top: 0, textStyle: { color: '#8a94a6' } },
  tooltip: { trigger: 'axis' },
  xAxis: baseAxis(bp.dates),
  yAxis: valueAxis(),
  series: [
    areaSeries('收缩压', bp.sys, '#1668ed'),
    areaSeries('舒张压', bp.dia, '#52c41a')
  ]
}), [tab])

const diaChart = useChart(diaEl, () => {
  const score = dia.value.score == null ? 0 : dia.value.score
  const color = score >= 70 ? '#ff4d4f' : score >= 30 ? '#fa8c16' : '#52c41a'
  return {
    series: [{
      type: 'gauge', min: 0, max: 100, startAngle: 210, endAngle: -30, radius: '95%',
      axisLine: { lineStyle: { width: 14, color: [[0.3, '#52c41a'], [0.7, '#fa8c16'], [1, '#ff4d4f']] } },
      axisTick: { show: false }, splitLine: { show: false }, axisLabel: { show: false },
      pointer: { width: 4, itemStyle: { color } },
      detail: { fontSize: 30, offsetCenter: [0, '55%'], color, formatter: '{value} 分' },
      data: [{ value: score }]
    }]
  }
}, [tab])

const radarChart = useChart(radarEl, () => {
  const s = portrait.value.scores || {}
  const dims = [
    ['血压', s.bp], ['血糖', s.glucose], ['心率', s.heart],
    ['睡眠', s.sleep], ['运动', s.sport], ['饮食', s.diet]
  ]
  return {
    radar: {
      indicator: dims.map(d => ({ name: d[0], max: 100 })),
      radius: '65%',
      axisName: { color: '#4b5563' },
      splitArea: { areaStyle: { color: ['#f8fafc', '#ffffff'] } }
    },
    series: [{
      type: 'radar',
      data: [{ value: dims.map(d => d[1] == null ? 0 : d[1]), name: '健康画像' }],
      areaStyle: { color: 'rgba(22,104,237,.18)' },
      lineStyle: { color: '#1668ed' },
      itemStyle: { color: '#1668ed' }
    }]
  }
}, [tab])

async function load() {
  try { Object.assign(bp, await getBpTrend()) } catch (e) {}
  try { dia.value = await getDiabetesRisk() } catch (e) {}
  try { risks.value = await getRisks() } catch (e) {}
  try { portrait.value = await getPortrait() } catch (e) {}
}

async function doRefresh() {
  refreshing.value = true
  try {
    await refreshAnalysis()
    toast('健康分析已更新')
    await load()
  } catch (e) { /* 已提示 */ }
  finally { refreshing.value = false }
}

watch(tab, () => nextTick())

onMounted(load)
</script>
""")

# ================= PlanView =================
w("src/views/PlanView.vue", """
<template>
  <div>
    <h1 class="page-title">干预计划</h1>
    <div class="tabs">
      <button class="tab" :class="{ active: tab === 'mine' }" @click="tab = 'mine'">我的计划</button>
      <button class="tab" :class="{ active: tab === 'lib' }" @click="tab = 'lib'">计划库</button>
    </div>

    <div v-if="tab === 'mine'">
      <div v-if="!plans.length" class="card empty">暂无干预计划，去计划库挑一个开始吧</div>
      <div v-for="p in plans" :key="p.planId" class="card" style="margin-bottom:16px">
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px">
          <b style="font-size:16px">{{ p.planName }}</b>
          <span v-if="p.tag" class="tag">{{ p.tag }}</span>
          <span class="tag" :style="statusStyle(p.status)" style="margin-left:auto">{{ p.status }}</span>
        </div>
        <div style="color:var(--text-3);font-size:13px;margin-bottom:10px">
          {{ p.startDate }} ~ {{ p.endDate }} · 进度 {{ p.progress }}%
        </div>
        <div class="progress" style="margin-bottom:14px">
          <div class="progress-bar" :style="{ width: p.progress + '%' }"></div>
        </div>
        <div v-for="t in p.tasks" :key="t.taskId" class="task-item">
          <span class="task-check" :class="{ done: t.isDone === 1 }" @click="toggle(p, t)">
            <BaseIcon v-if="t.isDone === 1" name="check" :size="13" />
          </span>
          <span class="task-text" :class="{ done: t.isDone === 1 }">{{ t.taskText }}</span>
          <span style="margin-left:auto;color:var(--text-3);font-size:12px">{{ t.frequency }}</span>
        </div>
        <div v-if="effects[p.planId]" style="margin-top:12px;border-top:1px solid var(--border);padding-top:12px;display:flex;gap:14px;align-items:center">
          <template v-if="effects[p.planId].evaluable">
            <div class="item-icon" style="background:#eef9ec;color:#52c41a"><BaseIcon name="trending-down" :size="20" /></div>
            <div>
              <div class="item-title">血压下降 {{ effects[p.planId].diff }} mmHg</div>
              <div class="item-content">干预前均值 {{ effects[p.planId].beforeAvg }} → 干预期均值 {{ effects[p.planId].duringAvg }}</div>
            </div>
          </template>
          <div v-else style="color:var(--text-3);font-size:13px">{{ effects[p.planId].message }}</div>
        </div>
        <div v-else style="margin-top:10px">
          <button class="btn btn-sm btn-ghost" @click="loadEffect(p)">查看干预成效</button>
        </div>
      </div>
    </div>

    <div v-else class="grid grid-3">
      <div v-for="lib in library" :key="lib.libId" class="card">
        <b style="font-size:15px">{{ lib.planName }}</b>
        <div style="color:var(--text-2);font-size:13px;margin:8px 0;min-height:40px">{{ lib.description }}</div>
        <div style="display:flex;gap:6px;margin-bottom:12px">
          <span v-for="t in (lib.tags || '').split(',').filter(Boolean)" :key="t" class="tag">{{ t }}</span>
        </div>
        <button class="btn btn-sm" style="width:100%" @click="join(lib)">加入计划</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, watch, nextTick } from 'vue'
import BaseIcon from '../components/BaseIcon.vue'
import { getMyPlans, joinPlan, toggleTask, getPlanEffect, getPlanLibrary } from '../api/plan'
import { toast } from '../utils/toast'

const tab = ref('mine')
const plans = ref([])
const library = ref([])
const effects = reactive({})

function statusStyle(s) {
  const map = { 进行中: 'var(--primary-light);color:var(--primary)', 已完成: '#eef9ec;color:#52c41a', 已停止: 'var(--border);color:var(--text-3)' }
  const [bg, color] = (map[s] || map['进行中']).split(';')
  return { background: bg, color }
}

async function load() {
  plans.value = await getMyPlans()
}

async function loadLib() {
  library.value = await getPlanLibrary()
}

async function toggle(p, t) {
  try {
    await toggleTask(t.taskId)
    t.isDone = t.isDone === 1 ? 0 : 1
    const all = p.tasks
    const done = all.filter(x => x.isDone === 1).length
    p.progress = all.length ? Math.round(100 * done / all.length) : 0
    if (done === all.length && all.length) {
      p.status = '已完成'
      toast('恭喜完成全部任务，计划已完成！')
    }
    delete effects[p.planId]
  } catch (e) { /* 已提示 */ }
}

async function loadEffect(p) {
  const e = await getPlanEffect(p.planId)
  effects[p.planId] = e
}

async function join(lib) {
  try {
    await joinPlan({ libId: lib.libId })
    toast('已加入计划「' + lib.planName + '」，默认任务清单已生成')
    tab.value = 'mine'
  } catch (e) { /* 已提示 */ }
}

watch(tab, async (v) => {
  await nextTick()
  if (v === 'mine') load()
  else loadLib()
})

onMounted(load)
</script>
""")

# ================= ServiceView =================
w("src/views/ServiceView.vue", """
<template>
  <div>
    <h1 class="page-title">健康服务</h1>
    <div class="card" style="display:flex;align-items:center;gap:18px;margin-bottom:18px">
      <span class="avatar" style="width:64px;height:64px;font-size:26px">{{ userStore.name ? userStore.name[0] : '客' }}</span>
      <div>
        <div style="font-size:18px;font-weight:700">{{ userStore.name || '用户' }}
          <span class="tag" style="margin-left:8px">{{ userStore.role || '普通用户' }}</span>
        </div>
        <div style="color:var(--text-3);margin-top:6px">{{ maskPhone(userStore.phone) }}</div>
      </div>
      <button class="btn btn-sm btn-ghost" style="margin-left:auto" @click="$router.push('/settings')">
        <BaseIcon name="edit" :size="14" style="vertical-align:-2px" /> 编辑资料
      </button>
    </div>

    <div class="grid grid-4" style="margin-bottom:18px">
      <div v-for="entry in entries" :key="entry.label" class="card" style="cursor:pointer;text-align:center"
           @click="$router.push(entry.path)">
        <div class="metric-icon" :style="{ background: entry.color + '1a', color: entry.color, margin: '0 auto 10px' }">
          <BaseIcon :name="entry.icon" :size="22" />
        </div>
        <div style="font-weight:600">{{ entry.label }}</div>
      </div>
    </div>

    <div class="card">
      <b style="display:block;margin-bottom:12px"><BaseIcon name="trophy" :size="16" style="vertical-align:-3px;color:var(--purple)" /> 我的成就</b>
      <div v-if="!achievements.length" class="empty">暂未解锁成就，坚持打卡与完成计划即可点亮徽章</div>
      <div v-for="a in achievements" :key="a.achievementId" class="list-item">
        <div class="item-icon" style="background:#f6effb;color:var(--purple)"><BaseIcon :name="a.icon || 'award'" :size="20" /></div>
        <div>
          <div class="item-title">{{ a.title }}</div>
          <div class="item-content">{{ a.description }}</div>
        </div>
        <div class="item-time">解锁于 {{ a.unlockTime }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import BaseIcon from '../components/BaseIcon.vue'
import { useUserStore } from '../stores/user'
import { getAchievements } from '../api/user'
import { maskPhone } from '../utils/format'

const userStore = useUserStore()
const achievements = ref([])

const entries = [
  { label: '体征监测', icon: 'heart-pulse', color: '#ff4d4f', path: '/health' },
  { label: '健康报告', icon: 'file-text', color: '#1668ed', path: '/report' },
  { label: '健康分析', icon: 'bar-chart', color: '#fa8c16', path: '/analysis' },
  { label: '干预计划', icon: 'clipboard-list', color: '#52c41a', path: '/plan' },
  { label: '消息通知', icon: 'bell', color: '#722ed1', path: '/message' },
  { label: '系统设置', icon: 'settings', color: '#13c2c2', path: '/settings' },
  { label: '首页概览', icon: 'home', color: '#1668ed', path: '/home' },
  { label: '个人资料', icon: 'user', color: '#fa8c16', path: '/settings' }
]

onMounted(async () => {
  try { achievements.value = await getAchievements() } catch (e) {}
})
</script>
""")

# ================= MessageView =================
w("src/views/MessageView.vue", """
<template>
  <div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:18px">
      <h1 class="page-title" style="margin:0">消息通知</h1>
      <button class="btn btn-sm btn-ghost" @click="doReadAll">全部已读</button>
    </div>
    <div class="tabs">
      <button v-for="t in types" :key="t" class="tab" :class="{ active: type === t }" @click="switchType(t)">{{ t }}</button>
    </div>
    <div class="card">
      <div v-if="!messages.length" class="empty">暂无消息</div>
      <div v-for="m in messages" :key="m.msgId" class="list-item" @click="read(m)">
        <div class="item-icon" :style="{ background: m.bg || '#e8f0fd', color: m.color || '#1668ed' }">
          <BaseIcon :name="m.icon || 'bell'" :size="20" />
        </div>
        <div>
          <div class="item-title" :class="{ unread: m.isRead === 0 }">{{ m.title }}</div>
          <div class="item-content">{{ m.content }}</div>
        </div>
        <span v-if="m.isRead === 0" class="dot-unread"></span>
        <div class="item-time">{{ m.msgType }} · {{ fmtTime(m.createTime) }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import BaseIcon from '../components/BaseIcon.vue'
import { getMessages, markRead, readAll } from '../api/message'
import { useMessageStore } from '../stores/message'
import { toast } from '../utils/toast'

const messageStore = useMessageStore()
const types = ['全部', '报告', '提醒', '系统', '成就']
const type = ref('全部')
const messages = ref([])

function fmtTime(t) {
  if (!t) return ''
  return String(t).replace('T', ' ').slice(0, 16)
}

async function load() {
  messages.value = await getMessages(type.value === '全部' ? '' : type.value)
  messageStore.refreshUnread()
}

function switchType(t) {
  type.value = t
  load()
}

async function read(m) {
  if (m.isRead === 0) {
    await markRead(m.msgId)
    m.isRead = 1
    messageStore.refreshUnread()
  }
}

async function doReadAll() {
  await readAll()
  toast('已全部标记为已读')
  load()
}

onMounted(load)
</script>

<style scoped>
.dot-unread { width: 8px; height: 8px; border-radius: 50%; background: var(--red); margin-left: auto; flex-shrink: 0; }
</style>
""")

# ================= SettingsView =================
w("src/views/SettingsView.vue", """
<template>
  <div>
    <h1 class="page-title">设置</h1>
    <div class="grid grid-2">
      <div class="card">
        <b style="display:block;margin-bottom:16px"><BaseIcon name="user" :size="16" style="vertical-align:-3px" /> 个人资料</b>
        <div class="form-grid">
          <div class="field"><label>姓名</label><input class="input" v-model="form.name" /></div>
          <div class="field"><label>手机号</label><input class="input" v-model.trim="form.phone" maxlength="11" /></div>
          <div class="field"><label>性别</label>
            <select class="select" v-model="form.gender">
              <option>男</option><option>女</option>
            </select>
          </div>
          <div class="field"><label>出生日期</label><input class="input" type="date" v-model="form.birthDate" /></div>
          <div class="field" style="grid-column:1/-1"><label>邮箱</label><input class="input" v-model.trim="form.email" /></div>
          <div class="field" style="grid-column:1/-1"><label>居住地址</label><input class="input" v-model.trim="form.address" /></div>
        </div>
        <button class="btn" :disabled="saving" @click="saveProfile">{{ saving ? '保存中...' : '保存资料' }}</button>
      </div>

      <div>
        <div class="card" style="margin-bottom:16px">
          <b style="display:block;margin-bottom:14px"><BaseIcon name="bell" :size="16" style="vertical-align:-3px" /> 通知偏好</b>
          <label v-for="n in notifyItems" :key="n.key" class="task-item" style="cursor:pointer">
            <span class="task-check" :class="{ done: prefStore.notify[n.key] }" @click="prefStore.toggle(n.key, !prefStore.notify[n.key])">
              <BaseIcon v-if="prefStore.notify[n.key]" name="check" :size="13" />
            </span>
            <span>{{ n.label }}</span>
          </label>
        </div>

        <div class="card" style="margin-bottom:16px">
          <b style="display:block;margin-bottom:14px"><BaseIcon name="moon" :size="16" style="vertical-align:-3px" /> 主题设置</b>
          <div style="display:flex;gap:10px">
            <button v-for="t in themes" :key="t" class="btn btn-sm"
                    :class="prefStore.theme === t ? '' : 'btn-ghost'"
                    @click="prefStore.setTheme(t)">{{ t }}</button>
          </div>
        </div>

        <div class="card">
          <b style="display:block;margin-bottom:14px">账号</b>
          <button class="btn" style="background:var(--red)" @click="onLogout">
            <BaseIcon name="logout" :size="16" style="vertical-align:-2px" /> 退出登录
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import BaseIcon from '../components/BaseIcon.vue'
import { useUserStore } from '../stores/user'
import { usePreferenceStore } from '../stores/preference'
import { useMessageStore } from '../stores/message'
import { updateProfile } from '../api/user'
import { toast } from '../utils/toast'

const router = useRouter()
const userStore = useUserStore()
const prefStore = usePreferenceStore()
const messageStore = useMessageStore()
const saving = ref(false)

const form = reactive({
  name: '', phone: '', gender: '男', birthDate: '', email: '', address: ''
})
const themes = ['默认蓝', '护眼绿', '深色']
const notifyItems = [
  { key: 'reportNotify', label: '报告通知' },
  { key: 'alertNotify', label: '异常提醒' },
  { key: 'planNotify', label: '计划提醒' },
  { key: 'achievementNotify', label: '成就通知' }
]

onMounted(async () => {
  try {
    const p = await userStore.fetchProfile()
    form.name = p.name || ''
    form.phone = p.phone || ''
    form.gender = p.gender || '男'
    form.birthDate = (p.birthDate || '').slice(0, 10)
    form.email = p.email || ''
    form.address = p.address || ''
  } catch (e) {}
})

async function saveProfile() {
  if (!form.name) { toast('姓名不能为空'); return }
  if (!/^1\\d{10}$/.test(form.phone)) { toast('手机号格式不正确'); return }
  saving.value = true
  try {
    await updateProfile({ ...form, birthDate: form.birthDate || null })
    await userStore.fetchProfile()
    toast('资料已保存')
  } catch (e) { /* 已提示 */ }
  finally { saving.value = false }
}

async function onLogout() {
  await userStore.logout()
  messageStore.stopPolling()
  router.push('/login')
}
</script>
""")

print("DONE frontend part2b")
