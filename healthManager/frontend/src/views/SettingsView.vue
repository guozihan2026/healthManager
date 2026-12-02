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
          <div style="color:var(--text-3);font-size:12px;margin-top:10px">
            当前主题：{{ prefStore.theme }}（保存到账号，换设备登录后自动恢复）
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
  { key: 'reportNotify', label: '消息推送' },
  { key: 'alertNotify', label: '短信提醒' },
  { key: 'planNotify', label: '周报推送' },
  { key: 'achievementNotify', label: '夜间免打扰' }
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
  } catch (e) {
    // 资料加载失败时保持空表单，不阻塞其他设置项
  }
})

async function saveProfile() {
  if (!form.name) { toast('姓名不能为空'); return }
  if (!/^1\d{10}$/.test(form.phone)) { toast('手机号格式不正确'); return }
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
