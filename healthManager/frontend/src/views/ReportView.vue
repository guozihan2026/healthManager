<template>
  <div>
    <h1 class="page-title">健康报告</h1>
    <div class="tabs">
      <button class="tab" :class="{ active: tab === 'list' }" @click="tab = 'list'">体检报告</button>
      <button class="tab" :class="{ active: tab === 'assess' }" @click="tab = 'assess'">健康评估</button>
      <button class="tab" :class="{ active: tab === 'archive' }" @click="tab = 'archive'">报告归档</button>
    </div>

    <div v-show="tab === 'list' || tab === 'archive'" class="card">
      <div v-if="!reports.length" class="empty">{{ loading ? '加载中...' : '暂无报告' }}</div>
      <div v-for="r in reports" :key="r.reportId" class="list-item">
        <div class="item-icon" :style="{ background: bgOf(r.status), color: colorOf(r.status) }">
          <BaseIcon name="file-text" :size="20" />
        </div>
        <div>
          <div class="item-title">{{ r.title }}</div>
          <div class="item-content">{{ r.reportType }} · {{ r.reportDate }} · 结论：{{ r.status }}
            <span v-if="r.score !== null && r.score !== undefined"> · 评分 {{ r.score }}</span></div>
        </div>
        <div style="margin-left:auto;display:flex;gap:8px">
          <button class="btn btn-sm btn-ghost" @click="openDetail(r)">查看</button>
          <button class="btn btn-sm" :disabled="!r.fileUrl" @click="download(r)">
            <BaseIcon name="download" :size="14" style="vertical-align:-2px" /> 下载
          </button>
          <button class="btn btn-sm btn-ghost" @click="archive(r)">
            {{ r.isArchived === 1 ? '取消归档' : '归档' }}
          </button>
        </div>
      </div>
    </div>

    <div v-show="tab === 'assess'" class="grid grid-2">
      <div class="card">
        <b style="display:block;margin-bottom:12px">健康评分趋势</b>
        <div ref="scoreEl" style="height:300px"></div>
      </div>
      <div class="card" style="text-align:center">
        <b style="display:block;margin-bottom:12px">当前健康评分</b>
        <div ref="gaugeEl" style="height:300px"></div>
        <div style="color:var(--text-3)">
          {{ assess.title || '暂无评估数据' }}
          <span v-if="assess.levelText"> · {{ assess.levelText }}</span>
        </div>
        <div v-if="assess.delta !== null && assess.delta !== undefined" style="margin-top:6px;font-size:13px"
             :style="{ color: assess.delta >= 0 ? '#52c41a' : '#ff4d4f' }">
          {{ assess.delta === 0 ? '较上次无变化' : (assess.delta > 0 ? '较上次提升 ' + assess.delta + ' 分' : '较上次下降 ' + Math.abs(assess.delta) + ' 分') }}
        </div>
      </div>
    </div>

    <!-- 报告详情弹窗 -->
    <div v-if="detail" class="modal-mask" @click.self="detail = null">
      <div class="modal-card">
        <div class="modal-head">
          <b>{{ detail.title }}</b>
          <button class="icon-btn" @click="detail = null" title="关闭">
            <BaseIcon name="x" :size="18" />
          </button>
        </div>
        <div class="detail-grid">
          <div><span class="detail-label">报告类型</span>{{ detail.reportType }}</div>
          <div><span class="detail-label">报告日期</span>{{ detail.reportDate }}</div>
          <div><span class="detail-label">健康结论</span>{{ detail.status }}</div>
          <div><span class="detail-label">健康评分</span>{{ detail.score ?? '—' }}</div>
          <div><span class="detail-label">归档状态</span>{{ detail.isArchived === 1 ? '已归档' : '未归档' }}</div>
          <div><span class="detail-label">生成时间</span>{{ fmtDateTime(detail.createTime) }}</div>
        </div>
        <div class="modal-foot">
          <button class="btn btn-ghost" @click="detail = null">关闭</button>
          <button class="btn" :disabled="!detail.fileUrl" @click="download(detail)">下载 PDF</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import BaseIcon from '../components/BaseIcon.vue'
import { getReports, getReport, archiveReport, getAssessmentLatest, downloadReport } from '../api/report'
import { useChart, baseGrid, baseAxis, valueAxis, areaSeries } from '../utils/chart'
import { fmtDateTime } from '../utils/format'
import { toast } from '../utils/toast'

const tab = ref('list')
const reports = ref([])
const assess = ref({})
const detail = ref(null)
const loading = ref(false)

const scoreEl = ref(null)
const gaugeEl = ref(null)

const scoreChart = useChart(scoreEl, () => ({
  grid: baseGrid(),
  tooltip: { trigger: 'axis' },
  xAxis: baseAxis(assess.value.dates || []),
  yAxis: { ...valueAxis(), min: 0, max: 100 },
  series: [areaSeries('健康评分', assess.value.scores || [], '#1668ed')]
}))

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
})

function bgOf(status) {
  return { 正常: '#eef9ec', 良好: '#e8f0fd', 异常: '#ffefe8' }[status] || '#e8f0fd'
}
function colorOf(status) {
  return { 正常: '#52c41a', 良好: '#1668ed', 异常: '#ff4d4f' }[status] || '#1668ed'
}

async function load() {
  loading.value = true
  try {
    // 「体检报告」页签只看未归档，且只取体检报告；与「报告归档」互斥，避免重复展示
    const params = tab.value === 'archive'
      ? { archived: 1 }
      : { type: '体检报告', archived: 0 }
    reports.value = await getReports(params)
  } finally {
    loading.value = false
  }
}

async function loadAssess() {
  assess.value = await getAssessmentLatest()
  await nextTick()
  scoreChart.refresh()
  gaugeChart.refresh()
}

async function openDetail(r) {
  detail.value = await getReport(r.reportId)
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
  } catch (e) { /* API 层已提示 */ }
}

watch(tab, async (v) => {
  await nextTick()
  if (v === 'assess') loadAssess()
  else load()
})

onMounted(load)
</script>

<style scoped>
.modal-mask {
  position: fixed; inset: 0; background: rgba(17, 24, 39, .45);
  display: flex; align-items: center; justify-content: center; z-index: 1000;
}
.modal-card {
  width: 560px; max-width: calc(100vw - 40px); background: var(--card, #fff);
  border-radius: var(--radius, 14px); padding: 20px 22px; box-shadow: 0 20px 60px rgba(0, 0, 0, .25);
}
.modal-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 16px; }
.modal-foot { display: flex; justify-content: flex-end; gap: 10px; margin-top: 20px; }
.detail-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px 18px; font-size: 14px; color: var(--text-2); }
.detail-label { display: block; color: var(--text-3); font-size: 12px; margin-bottom: 4px; }
</style>
