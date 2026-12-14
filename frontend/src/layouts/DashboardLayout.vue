<script setup>
import { computed, defineAsyncComponent, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'
import { useBreadcrumb, useResponsive } from '@/composables'
import { useNotificationManager, useNotificationPoller } from '@/modules/Notification'
import { useLayoutStore } from '@/stores'
import RouteErrorBoundary from '@/views/components/RouteErrorBoundary/RouteErrorBoundary.vue'
import Header from '@/views/sections/Layout/Header.vue'
import MobileBottomNav from '@/views/sections/Layout/MobileBottomNav.vue'
import NotificationModalHost from '@/views/sections/Layout/NotificationModalHost.vue'
import Sidebar from '@/views/sections/Layout/Sidebar.vue'

// Lazy-load ChatBox so marked + DOMPurify stay out of the main dashboard bundle
const ChatBox = defineAsyncComponent(() => import('@/views/sections/ChatBox/index.vue'))

const { t } = useI18n()
const route = useRoute()
const layoutStore = useLayoutStore()
const { isDesktop } = useResponsive()
const { clearDynamicBreadcrumbs } = useBreadcrumb()

useNotificationPoller()
useNotificationManager()

watch(
  () => route.path,
  () => {
    clearDynamicBreadcrumbs()
  },
)

const isFixedHeight = computed(() => route.meta?.layoutClass === 'calendar-layout')
const shellClasses = computed(() => [
  'app-shell',
  {
    'app-shell--collapsed': isDesktop.value && layoutStore.sidebarCollapsed,
    'app-shell--mobile': !isDesktop.value,
  },
])
</script>

<template>
  <div :class="shellClasses">
    <Sidebar />

    <div class="app-main-column">
      <div
        v-if="layoutStore.isRouteLoading"
        class="app-route-progress"
        role="progressbar"
        :aria-label="t('common.loading')"
      />
      <Header />

      <div class="app-content-scroll" :class="{ 'app-content-scroll--fixed': isFixedHeight }">
        <RouteErrorBoundary>
          <router-view />
        </RouteErrorBoundary>
      </div>
    </div>

    <MobileBottomNav />
    <NotificationModalHost />
    <ChatBox />
  </div>
</template>

<style scoped>
.app-shell {
  display: flex;
  width: 100%;
  max-width: 100%;
  height: 100dvh;
  overflow: hidden;
  background-color: var(--color-bg);
  font-family: var(--font-sans);
}

.app-main-column {
  position: relative;
  flex: 1;
  min-width: 0;
  width: 100%;
  height: 100dvh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.app-route-progress {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  z-index: 300;
  background: linear-gradient(90deg, transparent, var(--color-primary, #1f4e79), transparent);
  animation: route-progress-slide 1.1s ease-in-out infinite;
}

@keyframes route-progress-slide {
  0% {
    transform: translateX(-100%);
  }
  100% {
    transform: translateX(100%);
  }
}

.app-content-scroll {
  flex: 1;
  min-height: 0;
  min-width: 0;
  width: 100%;
  overflow-y: auto;
  overflow-x: hidden;
  -webkit-overflow-scrolling: touch;
}

.app-content-scroll--fixed {
  overflow: hidden;
  display: flex;
  flex-direction: column;
}
</style>
