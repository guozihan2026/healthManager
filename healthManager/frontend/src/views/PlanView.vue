<template>
  <div>
    <h1 class="page-title">干预计划</h1>
    <div class="tabs">
      <button class="tab" :class="{ active: tab === 'mine' }" @click="tab = 'mine'">我的计划</button>
      <button class="tab" :class="{ active: tab === 'lib' }" @click="tab = 'lib'">计划库</button>
    </div>

    <div v-show="tab === 'mine'">
      <div v-if="!plans.length" class="card empty">暂无干预计划，去计划库挑一个开始吧</div>
      <div v-for="p in plans" :key="p.planId" class="card" style="margin-bottom:16px">
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;flex-wrap:wrap">
          <b style="font-size:16px">{{ p.planName }}</b>
          <span v-if="p.tag" class="tag">{{ p.tag }}</span>
          <span class="tag" :style="statusStyle(p.status)">{{ p.status }}</span>
          <div style="margin-left:auto;display:flex;gap:8px">
            <button v-if="p.status === '进行中'" class="btn btn-sm btn-ghost" @click="changeStatus(p, '已停止')">暂停</button>
            <button v-if="p.status === '已停止'" class="btn btn-sm btn-ghost" @click="changeStatus(p, '进行中')">恢复</button>
            <button v-if="p.status !== '已完成'" class="btn btn-sm btn-ghost" @click="changeStatus(p, '已完成')">完成</button>
          </div>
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

    <div v-show="tab === 'lib'" class="grid grid-3">
      <div v-for="lib in library" :key="lib.libId" class="card">
        <b style="font-size:15px">{{ lib.planName }}</b>
        <div style="color:var(--text-2);font-size:13px;margin:8px 0;min-height:40px">{{ lib.description }}</div>
        <div style="display:flex;gap:6px;margin-bottom:12px">
          <span v-for="t in (lib.tags || '').split(',').filter(Boolean)" :key="t" class="tag">{{ t }}</span>
        </div>
        <button class="btn btn-sm" style="width:100%" :disabled="joining === lib.libId" @click="join(lib)">
          {{ joining === lib.libId ? '加入中...' : '加入计划' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, watch, nextTick } from 'vue'
import BaseIcon from '../components/BaseIcon.vue'
import { getMyPlans, joinPlan, toggleTask, getPlanEffect, getPlanLibrary, updatePlanStatus } from '../api/plan'
import { toast } from '../utils/toast'

const tab = ref('mine')
const plans = ref([])
const library = ref([])
const effects = reactive({})
const joining = ref(null)

function statusStyle(s) {
  const map = {
    进行中: { background: 'var(--primary-light)', color: 'var(--primary)' },
    已完成: { background: '#eef9ec', color: '#52c41a' },
    已停止: { background: 'var(--border)', color: 'var(--text-3)' }
  }
  return map[s] || map['进行中']
}

async function load() {
  try {
    plans.value = await getMyPlans()
  } catch (e) { /* 已提示 */ }
}

async function loadLib() {
  try {
    library.value = await getPlanLibrary()
  } catch (e) { /* 已提示 */ }
}

async function toggle(p, t) {
  const prev = t.isDone
  t.isDone = prev === 1 ? 0 : 1
  try {
    await toggleTask(t.taskId)
    const all = p.tasks
    const done = all.filter(x => x.isDone === 1).length
    p.progress = all.length ? Math.round(100 * done / all.length) : 0
    if (done === all.length && all.length) {
      p.status = '已完成'
      toast('恭喜完成全部任务，计划已完成！')
    }
    delete effects[p.planId]
  } catch (e) {
    t.isDone = prev // 失败回滚
  }
}

async function changeStatus(p, status) {
  const prev = p.status
  p.status = status
  try {
    await updatePlanStatus(p.planId, status)
    toast('计划状态已更新为「' + status + '」')
  } catch (e) {
    p.status = prev // 失败回滚
  }
}

async function loadEffect(p) {
  try {
    effects[p.planId] = await getPlanEffect(p.planId)
  } catch (e) { /* 已提示 */ }
}

async function join(lib) {
  if (joining.value) return
  joining.value = lib.libId
  try {
    await joinPlan({ libId: lib.libId })
    toast('已加入计划「' + lib.planName + '」，默认任务清单已生成')
    tab.value = 'mine'
  } catch (e) { /* 已提示（含重复加入） */ }
  finally { joining.value = null }
}

watch(tab, async (v) => {
  await nextTick()
  if (v === 'mine') load()
  else loadLib()
})

onMounted(load)
</script>
