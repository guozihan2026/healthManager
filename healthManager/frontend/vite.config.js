import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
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
