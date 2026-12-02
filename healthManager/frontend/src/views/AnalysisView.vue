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

    <div v-show="tab === 'trend'" class="grid grid-2">
      <div class="card">
        <b style="display:block;margin-bottom:12px">近 7 天血压趋势</b>
        <div v-if="!bp.dates.length" class="empty" style="height:300px;display:flex;align-items:center;justify-content:center">暂无血压数据</div>
        <div v-show="bp.dates.length" ref="bpEl" style="height:300px"></div>
      </div>
      <div class="card" style="text-align:center">
        <b style="display:block;margin-bottom:12px">糖尿病风险</b>
        <div ref="diaEl" style="height:260px"></div>
        <div style="font-size:13px;color:var(--text-3)">
          {{ diaDeltaText }} · {{ dia.levelText || dia.riskLevel || '暂无数据' }}
        </div>
      </div>
      <div class="card grid-2" style="grid-column:1/-1;display:flex;gap:14px;align-items:flex-start">
        <div class="item-icon" style="background:#fff8e6;color:#fa8c16"><BaseIcon name="lightbulb" :size="22" /></div>
        <div style="color:var(--text-2);line-height:1.8">{{ dia.advice || '完成体征记录后点击「重新分析」获取个性化建议。' }}</div>
      </div>
    </div>

    <div v-show="tab === 'risk'" class="grid grid-4">
      <div v-if="!risks.length" class="empty" style="grid-column:1/-1">暂无风险评估，请先「重新分析」</div>
      <div v-for="r in risks" :key="r.disease" class="card risk-card">
        <div style="font-weight:700">{{ r.disease }}</div>
        <div class="risk-score" :style="{ color: riskColor(r.riskLevel) }">{{ r.score }}%</div>
        <div class="risk-level" :style="{ color: riskColor(r.riskLevel) }">{{ r.riskLevel }}</div>
        <div style="font-size:12px;color:var(--text-3);margin-top:6px">{{ r.advice }}</div>
      </div>
    </div>

    <div v-show="tab === 'portrait'" class="grid grid-2">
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
}))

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
})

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
})

async function load() {
  try { Object.assign(bp, await getBpTrend()) } catch (e) { /* 空数据静默 */ }
  try { dia.value = await getDiabetesRisk() } catch (e) { dia.value = {} }
  try { risks.value = await getRisks() } catch (e) { risks.value = [] }
  try { portrait.value = await getPortrait() } catch (e) { portrait.value = {} }
  await nextTick()
  bpChart.refresh()
  diaChart.refresh()
  radarChart.refresh()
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

watch(tab, async (v) => {
  await nextTick()
  // 页签从隐藏变为可见时，补初始化并校正尺寸
  if (v === 'trend') {
    bpChart.refresh()
    diaChart.refresh()
  } else if (v === 'portrait') {
    radarChart.refresh()
  }
})

onMounted(load)
</script>
