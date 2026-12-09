import { fileURLToPath, URL } from 'node:url'
import process from 'node:process'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vuetify from 'vite-plugin-vuetify'
import vueDevTools from 'vite-plugin-vue-devtools'

function resolveVendorChunk(id) {
  if (!id.includes('node_modules')) {
    return undefined
  }
  if (id.includes('@schedule-x')) {
    return 'vendor-calendar'
  }
  if (id.includes('chart.js') || id.includes('vue-chartjs')) {
    return 'vendor-charts'
  }
  if (id.includes('marked') || id.includes('dompurify')) {
    return 'vendor-markdown'
  }
  if (id.includes('vuetify')) {
    return 'vendor-vuetify'
  }
  if (id.includes('lucide-vue-next')) {
    return 'vendor-icons'
  }
  if (
    id.includes('/vue/') ||
    id.includes('\\vue\\') ||
    id.includes('@vue/') ||
    id.includes('vue-router') ||
    id.includes('pinia') ||
    id.includes('vue-i18n') ||
    id.includes('@intlify')
  ) {
    return 'vendor-vue'
  }
  return undefined
}

export default defineConfig(({ command, mode }) => ({
  plugins: [
    vue(),
    ...(mode !== 'test' ? [vuetify({ autoImport: true })] : []),
    ...(command === 'serve' ? [vueDevTools()] : []),
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  build: {
    target: 'es2022',
    sourcemap: false,
    cssCodeSplit: true,
    chunkSizeWarningLimit: 500,
    rollupOptions: {
      output: {
        manualChunks: resolveVendorChunk,
      },
    },
  },
  test: {
    environment: 'happy-dom',
    globals: true,
    include: ['tests/**/*.spec.js'],
  },
  server: {
    host: '0.0.0.0',
    port: 5173,
    watch:
      process.env.CHOKIDAR_USEPOLLING === 'true'
        ? { usePolling: true, interval: 1000 }
        : undefined,
    hmr: {
      port: 5173,
    },
  },
}))
