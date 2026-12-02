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
            <input class="input" v-model.trim="smsCodeInput" maxlength="6" placeholder="6 位验证码" />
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
import { ref, onMounted, onUnmounted } from 'vue'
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
const smsCodeInput = ref('')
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

// 组件卸载时清理倒计时定时器，避免泄漏与后台空转
onUnmounted(() => {
  if (timer) { clearInterval(timer); timer = null }
})

function validatePhone() {
  if (!/^1\d{10}$/.test(phone.value)) {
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
      if (!/^\d{6}$/.test(smsCodeInput.value)) { toast('请输入 6 位验证码'); return }
      vo = await smsLogin({ phone: phone.value, code: smsCodeInput.value })
    }
    userStore.setLogin(vo)
    // 资料接口失败不应该阻断登录：失败也照常进入首页
    try {
      await userStore.fetchProfile()
    } catch (e) { /* 已提示，忽略 */ }
    router.push(route.query.redirect || '/home')
  } catch (e) { /* 拦截器已提示 */ }
  finally { loading.value = false }
}
</script>
