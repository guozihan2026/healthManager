import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  // 预构建会把 echarts 拆成多个入口，浏览器缓存一旦与源码版本错位，
  // 就会出现「grid/legend 未注册、只画空白」的问题；开发模式直接走原生 ESM，杜绝这种错位。
  optimizeDeps: {
    exclude: ['echarts']
  },
  server: {
    port: 5173,
    proxy: {
      // 仅开发模式生效；生产部署请用 deploy/nginx.conf.example 反代 /api
      '/api': { target: 'http://localhost:8080', changeOrigin: true }
    }
  },
  build: {
    rollupOptions: {
      output: {
        // 把 echarts 与其渲染引擎拆成独立 chunk，单包控制在 500kB 以内
        manualChunks(id) {
          if (id.includes('node_modules/zrender')) return 'zrender'
          if (id.includes('node_modules/echarts')) return 'echarts'
        }
      }
    }
  }
})
