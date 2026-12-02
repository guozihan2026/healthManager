<template>
  <div class="shell">
    <header class="topbar">
      <div class="brand" @click="$router.push('/home')">
        <span class="brand-logo"><BaseIcon name="cross" :size="18" /></span>
        <span class="brand-mark">Neusoft</span>
        <span class="brand-divider"></span>
        <span class="brand-name" :title="platformName">{{ platformName }}</span>
      </div>
      <div class="topbar-right">
        <button class="icon-btn" :class="{ 'has-badge': msgStore.unreadCount > 0 }" @click="$router.push('/message')" title="消息通知">
          <BaseIcon name="bell" :size="20" />
          <span v-if="msgStore.unreadCount > 0" class="badge">{{ msgStore.unreadCount > 99 ? '99+' : msgStore.unreadCount }}</span>
        </button>
        <div class="user-chip" @click.stop="menuOpen = !menuOpen">
          <span class="avatar">{{ userStore.name ? userStore.name[0] : '客' }}</span>
          <span class="user-name">{{ userStore.name || '用户' }}</span>
          <span class="role-tag">{{ userStore.role || '普通用户' }}</span>
          <BaseIcon name="chevron-down" :size="14" />
          <div v-if="menuOpen" class="user-menu" @click.stop>
            <button class="user-menu-item" @click="go('/service')">
              <BaseIcon name="user" :size="16" /> 个人资料
            </button>
            <button class="user-menu-item" @click="go('/settings')">
              <BaseIcon name="settings" :size="16" /> 系统设置
            </button>
            <div class="user-menu-sep"></div>
            <button class="user-menu-item danger" @click="onLogout">
              <BaseIcon name="logout" :size="16" /> 退出登录
            </button>
          </div>
        </div>
        <button class="icon-btn" @click="onLogout" title="退出登录">
          <BaseIcon name="logout" :size="20" />
        </button>
      </div>
    </header>

    <aside class="sidenav">
      <router-link v-for="item in menus" :key="item.path" :to="item.path"
                   class="nav-item" :class="{ active: $route.path === item.path }">
        <BaseIcon :name="item.icon" :size="20" />
        <span>{{ item.label }}</span>
      </router-link>
    </aside>

    <main class="main-content" @click="menuOpen = false">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import BaseIcon from './BaseIcon.vue'
import { useUserStore } from '../stores/user'
import { useMessageStore } from '../stores/message'
import { usePreferenceStore } from '../stores/preference'

const router = useRouter()
const userStore = useUserStore()
const msgStore = useMessageStore()
const prefStore = usePreferenceStore()
const menuOpen = ref(false)
const platformName = '东软居民健康管理慢病干预平台'

const menus = [
  { path: '/home', label: '首页', icon: 'home' },
  { path: '/health', label: '我的健康', icon: 'heart-pulse' },
  { path: '/report', label: '健康报告', icon: 'file-text' },
  { path: '/analysis', label: '健康分析', icon: 'bar-chart' },
  { path: '/plan', label: '干预计划', icon: 'clipboard-list' },
  { path: '/service', label: '健康服务', icon: 'layout-grid' },
  { path: '/message', label: '消息通知', icon: 'bell' },
  { path: '/settings', label: '设置', icon: 'settings' }
]

function go(path) {
  menuOpen.value = false
  router.push(path)
}

async function onLogout() {
  menuOpen.value = false
  await userStore.logout()
  msgStore.stopPolling()
  router.push('/login')
}

onMounted(() => {
  msgStore.startPolling()
  prefStore.fetch()
  if (!userStore.name) userStore.fetchProfile().catch(() => {})
})

// 离开页面时停止轮询，避免定时器泄漏
onUnmounted(() => {
  msgStore.stopPolling()
})
</script>
