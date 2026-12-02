<template>
  <div class="notfound">
    <div class="notfound-code">404</div>
    <div class="notfound-text">页面不存在或已被移除</div>
    <button class="btn" @click="$router.push('/home')">返回首页</button>
  </div>
</template>

<script setup>
</script>

<style scoped>
.notfound { min-height: 100vh; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 14px; }
.notfound-code { font-size: 72px; font-weight: 800; color: var(--primary); letter-spacing: 4px; }
.notfound-text { color: var(--text-3); }
</style>
