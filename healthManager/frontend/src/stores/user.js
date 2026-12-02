import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import * as authApi from '../api/auth'
import * as userApi from '../api/user'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('hm_token') || '')
  const userId = ref(null)
  const name = ref('')
  const phone = ref('')
  const role = ref('')
  const avatar = ref('')
  const gender = ref('')
  const birthDate = ref('')
  const address = ref('')

  const isLoggedIn = computed(() => !!token.value)

  function setLogin(vo) {
    token.value = vo.token
    userId.value = vo.userId
    name.value = vo.name
    role.value = vo.role
    localStorage.setItem('hm_token', vo.token)
  }

  async function fetchProfile() {
    const p = await userApi.getProfile()
    userId.value = p.userId
    name.value = p.name
    phone.value = p.phone
    role.value = p.role
    avatar.value = p.avatar
    gender.value = p.gender
    birthDate.value = p.birthDate
    address.value = p.address
    return p
  }

  async function logout() {
    try { await authApi.logout() } catch (e) { /* 忽略 */ }
    clear()
  }

  function clear() {
    token.value = ''
    userId.value = null
    name.value = ''
    phone.value = ''
    role.value = ''
    localStorage.removeItem('hm_token')
  }

  return { token, userId, name, phone, role, avatar, gender, birthDate, address,
           isLoggedIn, setLogin, fetchProfile, logout, clear }
})
