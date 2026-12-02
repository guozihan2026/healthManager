import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user'

const APP_NAME = '东软居民健康管理慢病干预平台'

const routes = [
  { path: '/', redirect: '/home' },
  { path: '/login', name: 'login', component: () => import('../views/LoginView.vue'), meta: { title: '登录' } },
  {
    path: '/',
    component: () => import('../components/AppShell.vue'),
    children: [
      { path: 'home', name: 'home', component: () => import('../views/HomeView.vue'), meta: { title: '首页' } },
      { path: 'health', name: 'health', component: () => import('../views/HealthView.vue'), meta: { title: '我的健康' } },
      { path: 'report', name: 'report', component: () => import('../views/ReportView.vue'), meta: { title: '健康报告' } },
      { path: 'analysis', name: 'analysis', component: () => import('../views/AnalysisView.vue'), meta: { title: '健康分析' } },
      { path: 'plan', name: 'plan', component: () => import('../views/PlanView.vue'), meta: { title: '干预计划' } },
      { path: 'service', name: 'service', component: () => import('../views/ServiceView.vue'), meta: { title: '健康服务' } },
      { path: 'message', name: 'message', component: () => import('../views/MessageView.vue'), meta: { title: '消息通知' } },
      { path: 'settings', name: 'settings', component: () => import('../views/SettingsView.vue'), meta: { title: '设置' } }
    ]
  },
  { path: '/:pathMatch(.*)*', name: 'not-found', component: () => import('../views/NotFoundView.vue'), meta: { title: '页面不存在' } }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 全局前置守卫：未登录访问业务页重定向 /login
router.beforeEach((to) => {
  const userStore = useUserStore()
  if (to.name !== 'login' && to.name !== 'not-found' && !userStore.token) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (to.name === 'login' && userStore.token) {
    return { path: '/home' }
  }
  return true
})

// 路由标题生效：浏览器标签显示「页面名 · 平台名」
router.afterEach((to) => {
  document.title = to.meta && to.meta.title ? to.meta.title + ' · ' + APP_NAME : APP_NAME
})

export default router
