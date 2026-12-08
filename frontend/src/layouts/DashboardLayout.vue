<script setup>
import { computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useBreadcrumb, useResponsive } from '@/composables'
import { useNotificationManager, useNotificationPoller } from '@/modules/Notification'
import { useLayoutStore } from '@/stores'
import ChatBox from '@/views/sections/ChatBox/index.vue'
import Header from '@/views/sections/Layout/Header.vue'
import MobileBottomNav from '@/views/sections/Layout/MobileBottomNav.vue'
import NotificationModalHost from '@/views/sections/Layout/NotificationModalHost.vue'
import Sidebar from '@/views/sections/Layout/Sidebar.vue'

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
  }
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
      <Header />

      <div
        class="app-content-scroll"
        :class="{ 'app-content-scroll--fixed': isFixedHeight }"
      >
        <router-view />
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
  flex: 1;
  min-width: 0;
  width: 100%;
  height: 100dvh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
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
