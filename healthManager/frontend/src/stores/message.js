import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getUnreadCount } from '../api/message'

export const useMessageStore = defineStore('message', () => {
  const unreadCount = ref(0)
  let timer = null

  async function refreshUnread() {
    try {
      unreadCount.value = await getUnreadCount()
    } catch (e) { /* 静默 */ }
  }

  // 顶栏角标 60 秒轮询
  function startPolling() {
    if (timer) return
    refreshUnread()
    timer = setInterval(refreshUnread, 60000)
  }

  function stopPolling() {
    if (timer) { clearInterval(timer); timer = null }
  }

  return { unreadCount, refreshUnread, startPolling, stopPolling }
})
