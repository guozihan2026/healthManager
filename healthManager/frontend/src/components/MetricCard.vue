<template>
  <div class="metric-card card">
    <div class="metric-icon" :style="{ background: color + '1a', color }">
      <BaseIcon :name="icon" :size="22" />
    </div>
    <div class="metric-body">
      <div class="metric-label">{{ label }}</div>
      <div class="metric-value">
        <template v-if="value !== null && value !== undefined">
          {{ value }}<span v-if="value2 !== null && value2 !== undefined" class="metric-sub">/{{ value2 }}</span>
          <span class="metric-unit">{{ unit }}</span>
        </template>
        <template v-else>--</template>
      </div>
      <div class="metric-range">{{ range }}</div>
    </div>
  </div>
</template>

<script setup>
import BaseIcon from './BaseIcon.vue'

defineProps({
  label: String,
  value: [Number, String],
  value2: [Number, String],
  unit: String,
  range: String,
  icon: String,
  color: String
})
</script>
