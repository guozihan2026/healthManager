import * as echarts from 'echarts/core'
import { LineChart, GaugeChart, RadarChart } from 'echarts/charts'
import { GridComponent, TooltipComponent, LegendComponent, RadarComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import { onMounted, onUnmounted, watch, shallowRef } from 'vue'

// 按需注册，避免把整个 echarts 打进首包（原单包 1,035.92kB）
echarts.use([
  LineChart, GaugeChart, RadarChart,
  GridComponent, TooltipComponent, LegendComponent, RadarComponent,
  CanvasRenderer
])

/** 统一坐标轴样式 */
export function baseGrid() {
  return {
    left: 40, right: 20, top: 30, bottom: 30,
    axisLine: { lineStyle: { color: '#e5e7eb' } }
  }
}

export function baseAxis(data, name) {
  return {
    type: 'category',
    boundaryGap: false,
    data,
    axisLine: { lineStyle: { color: '#e5e7eb' } },
    axisLabel: { color: '#8a94a6' },
    name
  }
}

export function valueAxis() {
  return {
    type: 'value',
    axisLabel: { color: '#8a94a6' },
    splitLine: { lineStyle: { color: '#f1f3f6' } }
  }
}

/** 平滑折线 + 半透明面积 series */
export function areaSeries(name, data, color) {
  return {
    name,
    type: 'line',
    smooth: true,
    symbol: 'circle',
    symbolSize: 6,
    data,
    itemStyle: { color },
    lineStyle: { width: 2.5, color },
    areaStyle: { color: color + '22' }
  }
}

/**
 * ECharts 组合式函数：挂载初始化、option 响应式更新、尺寸变化自适应、卸载释放
 *
 * 相比旧实现的两处修正：
 * 1) 始终 watch getOption 的求值结果（deep + flush:post），数据异步返回后一定会重绘，
 *    不再依赖外部传入的 deps（旧实现传了 deps 就完全绕过了数据变化）；
 * 2) 用 ResizeObserver 监听容器尺寸，页签从隐藏切回可见时自动 resize 重绘，
 *    解决「页签往返切换后图表消失」。
 *
 * @param {Ref<HTMLElement>} elRef 容器引用
 * @param {() => object} getOption 返回 option 的函数（内部响应式依赖会被追踪）
 */
export function useChart(elRef, getOption) {
  const chart = shallowRef(null)
  let observer = null
  let stopWatch = null

  function render() {
    // 首次拿到数据时容器可能刚从 v-show 变为可见，这里补一次初始化，避免「有数据但没画布」
    if (!chart.value) {
      ensureChart()
      return
    }
    if (elRef.value) {
      chart.value.setOption(getOption(), true)
    }
  }

  function resize() {
    // 容器被 v-show 隐藏时尺寸为 0，直接 resize 会把画布压成 0，这里跳过
    if (chart.value && elRef.value && elRef.value.clientWidth > 0) {
      chart.value.resize()
    }
  }

  /** 容器可见（有实际尺寸）时才初始化，避免 ECharts 在 display:none 上报 0x0 告警 */
  function ensureChart() {
    if (chart.value || !elRef.value) return
    if (elRef.value.clientWidth === 0 || elRef.value.clientHeight === 0) return
    try {
      chart.value = echarts.init(elRef.value)
      chart.value.setOption(getOption(), true)
      // 兜底自检：setOption 之后没有 canvas，说明 ECharts 组件没注册或画布被环境禁用，
      // 与其留一块空白，不如把原因显示出来，方便定位
      if (!elRef.value.querySelector('canvas')) {
        elRef.value.textContent = '图表未渲染：ECharts 画布创建失败（组件未注册或被浏览器扩展拦截）'
        console.error('[ECharts] setOption 后未生成 canvas')
      }
    } catch (e) {
      chart.value = null
      elRef.value.textContent = '图表渲染失败：' + ((e && e.message) || e)
      console.error('[ECharts] 初始化失败', e)
    }
  }

  /** 供页面在页签切换后调用：容器刚变为可见时补初始化 + 校正尺寸 */
  function refresh() {
    ensureChart()
    resize()
  }

  onMounted(() => {
    if (!elRef.value) return
    ensureChart()
    window.addEventListener('resize', resize)
    if (typeof ResizeObserver !== 'undefined') {
      observer = new ResizeObserver(refresh)
      observer.observe(elRef.value)
    }
    // 放到 onMounted 内创建：watch 会立即求值一次以收集依赖，
    // 此时 setup 中的响应式数据已全部初始化，避免 TDZ（Cannot access 'xxx' before initialization）。
    stopWatch = watch(getOption, render, { deep: true, flush: 'post' })
  })

  onUnmounted(() => {
    if (stopWatch) {
      stopWatch()
      stopWatch = null
    }
    window.removeEventListener('resize', resize)
    if (observer) {
      observer.disconnect()
      observer = null
    }
    if (chart.value) {
      chart.value.dispose()
      chart.value = null
    }
  })

  return { chart, refresh }
}
