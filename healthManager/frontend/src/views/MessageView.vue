<template>
  <div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:18px">
      <h1 class="page-title" style="margin:0">消息通知</h1>
      <button class="btn btn-sm btn-ghost" @click="doReadAll">全部已读</button>
    </div>
    <div class="tabs">
      <button v-for="t in types" :key="t" class="tab" :class="{ active: type === t }" @click="switchType(t)">{{ t }}</button>
    </div>
    <div class="tabs" style="margin-bottom:14px">
      <button v-for="f in readFilters" :key="f.value" class="tab btn-sm"
              :class="{ active: readState === f.value }" @click="switchRead(f.value)">{{ f.label }}</button>
    </div>
    <div class="card">
      <div v-if="!messages.length" class="empty">{{ loading ? '加载中...' : '暂无消息' }}</div>
      <div v-for="m in messages" :key="m.msgId" class="list-item" @click="read(m)">
        <div class="item-icon" :style="{ background: m.bg || '#e8f0fd', color: m.color || '#1668ed' }">
          <BaseIcon :name="m.icon || 'bell'" :size="20" />
        </div>
        <div>
          <div class="item-title" :class="{ unread: m.isRead === 0 }">{{ m.title }}</div>
          <div class="item-content">{{ m.content }}</div>
        </div>
        <span v-if="m.isRead === 0" class="dot-unread"></span>
        <div class="item-time">{{ m.msgType }} · {{ fmtDateTime(m.createTime) }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import BaseIcon from '../components/BaseIcon.vue'
import { getMessages, markRead, readAll } from '../api/message'
import { useMessageStore } from '../stores/message'
import { fmtDateTime } from '../utils/format'
import { toast } from '../utils/toast'

const messageStore = useMessageStore()
const types = ['全部', '报告', '提醒', '系统', '成就']
const readFilters = [
  { value: null, label: '全部状态' },
  { value: 0, label: '未读' },
  { value: 1, label: '已读' }
]
const type = ref('全部')
const readState = ref(null)
const messages = ref([])
const loading = ref(false)

async function load() {
  loading.value = true
  try {
    messages.value = await getMessages(type.value === '全部' ? '' : type.value, readState.value)
    messageStore.refreshUnread()
  } catch (e) {
    messages.value = []
  } finally {
    loading.value = false
  }
}

function switchType(t) {
  type.value = t
  load()
}

function switchRead(v) {
  readState.value = v
  load()
}

async function read(m) {
  if (m.isRead === 0) {
    await markRead(m.msgId)
    m.isRead = 1
    messageStore.refreshUnread()
    if (readState.value === 0) {
      messages.value = messages.value.filter(x => x.msgId !== m.msgId)
    }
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
