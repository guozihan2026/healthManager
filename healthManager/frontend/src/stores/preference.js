import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getPreferences, savePreferences, saveTheme } from '../api/user'

export const usePreferenceStore = defineStore('preference', () => {
  // 主题以服务端为准，本地只做首屏兜底（换设备后从接口恢复）
  const theme = ref(localStorage.getItem('hm_theme') || '默认蓝')
  const notify = ref({
    reportNotify: true, alertNotify: true, planNotify: true, achievementNotify: true
  })

  function applyTheme() {
    document.documentElement.dataset.theme = theme.value
  }

  async function fetch() {
    try {
      const p = await getPreferences()
      notify.value = {
        reportNotify: !!p.reportNotify,
        alertNotify: !!p.alertNotify,
        planNotify: !!p.planNotify,
        achievementNotify: !!p.achievementNotify
      }
      if (p.theme) {
        theme.value = p.theme
        localStorage.setItem('hm_theme', p.theme)
      }
    } catch (e) {
      /* 偏好拉取失败时保留本地主题，不阻断页面 */
    }
    applyTheme()
  }

  async function toggle(key, value) {
    const prev = notify.value[key]
    notify.value[key] = value
    try {
      await savePreferences(notify.value)
    } catch (e) {
      notify.value[key] = prev // 失败回滚
    }
  }

  async function setTheme(t) {
    const prev = theme.value
    theme.value = t
    localStorage.setItem('hm_theme', t)
    applyTheme()
    try {
      await saveTheme(t)
    } catch (e) {
      theme.value = prev // 失败回滚
      localStorage.setItem('hm_theme', prev)
      applyTheme()
    }
  }

  return { theme, notify, fetch, toggle, setTheme, applyTheme }
})
