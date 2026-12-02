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
        <div v-if="profile.createTime" style="color:var(--text-3);margin-top:4px;font-size:13px">
          注册于 {{ fmtDateTime(profile.createTime) }}
        </div>
      </div>
      <button class="btn btn-sm btn-ghost" style="margin-left:auto" @click="$router.push('/settings')">
        <BaseIcon name="edit" :size="14" style="vertical-align:-2px" /> 编辑资料
      </button>
    </div>

    <div class="grid grid-3" style="margin-bottom:18px">
      <div v-for="entry in entries" :key="entry.path" class="card entry-card" @click="$router.push(entry.path)">
        <div class="metric-icon" :style="{ background: entry.color + '1a', color: entry.color }">
          <BaseIcon :name="entry.icon" :size="22" />
        </div>
        <div>
          <div style="font-weight:600">{{ entry.label }}</div>
          <div style="color:var(--text-3);font-size:13px;margin-top:4px">{{ entry.desc }}</div>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="achv-banner">
        <BaseIcon name="trophy" :size="22" />
        <div>
          <div style="font-weight:700">我的成就</div>
          <div style="font-size:13px;opacity:.9;margin-top:2px">坚持打卡、完成计划即可点亮徽章</div>
        </div>
        <span style="margin-left:auto;font-size:13px;opacity:.9">已解锁 {{ achievements.length }} 枚</span>
      </div>
      <div v-if="!achievements.length" class="empty">暂未解锁成就，坚持打卡与完成计划即可点亮徽章</div>
      <div v-for="a in achievements" :key="a.achievementId" class="list-item">
        <div class="item-icon" style="background:#f6effb;color:var(--purple)"><BaseIcon :name="a.icon || 'award'" :size="20" /></div>
        <div>
          <div class="item-title">{{ a.title }}</div>
          <div class="item-content">{{ a.description }}</div>
        </div>
        <div class="item-time">解锁于 {{ fmtDateTime(a.unlockTime) }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import BaseIcon from '../components/BaseIcon.vue'
import { useUserStore } from '../stores/user'
import { getAchievements, getProfile } from '../api/user'
import { maskPhone, fmtDateTime } from '../utils/format'

const userStore = useUserStore()
const achievements = ref([])
const profile = ref({})

// 入口精简为 6 个，互不重复，并补充说明文案
const entries = [
  { label: '体征监测', desc: '录入体征并查看趋势', icon: 'heart-pulse', color: '#ff4d4f', path: '/health' },
  { label: '健康报告', desc: '体检报告与健康评估', icon: 'file-text', color: '#1668ed', path: '/report' },
  { label: '健康分析', desc: '慢病风险与健康画像', icon: 'bar-chart', color: '#fa8c16', path: '/analysis' },
  { label: '干预计划', desc: '加入计划并跟踪任务', icon: 'clipboard-list', color: '#52c41a', path: '/plan' },
  { label: '消息通知', desc: '提醒、报告与成就通知', icon: 'bell', color: '#722ed1', path: '/message' },
  { label: '系统设置', desc: '资料、通知与主题偏好', icon: 'settings', color: '#13c2c2', path: '/settings' }
]

onMounted(async () => {
  try { achievements.value = await getAchievements() } catch (e) { /* 静默 */ }
  try { profile.value = await getProfile() } catch (e) { /* 静默 */ }
})
</script>

<style scoped>
.entry-card { display: flex; gap: 14px; align-items: center; cursor: pointer; }
.achv-banner {
  display: flex; align-items: center; gap: 12px; margin: -20px -20px 16px;
  padding: 16px 20px; border-radius: var(--radius) var(--radius) 0 0;
  background: linear-gradient(135deg, #722ed1, #9b5de5); color: #fff;
}
</style>
