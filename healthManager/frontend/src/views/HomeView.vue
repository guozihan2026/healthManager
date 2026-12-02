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
  try {
    // 状态接口现在返回 {punched, streak}，首屏即可显示真实连续天数
    const [list, status] = await Promise.all([getSummary(), punchStatus()])
    summary.value = list || []
    punched.value = !!(status && status.punched)
    streak.value = (status && status.streak) || 0
  } catch (e) { /* 拦截器已提示 */ }
}

async function doPunch() {
  try {
    const r = await punch()
    // 只要接口成功就置为已打卡，避免首次打卡后按钮仍显示「立即打卡」需要点两次
    punched.value = true
    streak.value = r.streak || streak.value
    toast(r.punched ? '今日已打过卡啦，明天再来～' : '打卡成功！已连续打卡 ' + r.streak + ' 天')
  } catch (e) { /* 已提示 */ }
}

onMounted(load)
</script>
