<template>
  <Teleport v-if="!isDesktop" to="body">
    <Transition name="sidebar-backdrop">
      <div
        v-if="mobileMenuOpen"
        class="sidebar-backdrop"
        @click="layoutStore.closeMobileMenu()"
      />
    </Transition>
  </Teleport>

  <aside
    class="app-sidebar"
    :class="{
      'app-sidebar--collapsed': isDesktop && isSidebarCollapsed,
      'app-sidebar--mobile': !isDesktop,
      'app-sidebar--open': !isDesktop && mobileMenuOpen,
    }"
  >
    <SidebarLogo
      :is-sidebar-collapsed="isSidebarCollapsed"
      :is-desktop="isDesktop"
      @toggle="handleToggle"
      @go-home="goHome"
    />

    <nav class="app-sidebar__nav">
      <ul class="app-sidebar__menu">
        <SidebarMenuItem
          v-for="item in SIDEBAR_ITEMS_TOP"
          :key="item.id"
          :item="item"
          :is-collapsed="isDesktop && isSidebarCollapsed"
          @menu-click="handleMenuClick"
        />
      </ul>
    </nav>

    <SidebarFooter
      :is-collapsed="isDesktop && isSidebarCollapsed"
      @action="handleMenuClick"
    />
  </aside>
</template>

<script setup>
defineOptions({ name: 'AppSidebar' })
import { computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ROUTES, SIDEBAR_ITEMS_TOP } from '@/constants'
import { useResponsive } from '@/composables/useResponsive'
import { useLayoutStore } from '@/stores'
import SidebarFooter from './Sidebar/SidebarFooter.vue'
import SidebarLogo from './Sidebar/SidebarLogo.vue'
import SidebarMenuItem from './Sidebar/SidebarMenuItem.vue'

const router = useRouter()
const route = useRoute()
const layoutStore = useLayoutStore()
const { isDesktop } = useResponsive()

const isSidebarCollapsed = computed(() => layoutStore.sidebarCollapsed)
const mobileMenuOpen = computed(() => layoutStore.mobileMenuOpen)

watch(isDesktop, (nowDesktop) => {
  if (nowDesktop && mobileMenuOpen.value) {
    layoutStore.closeMobileMenu()
  }
})

watch(
  () => route.fullPath,
  () => {
    if (!isDesktop.value && mobileMenuOpen.value) {
      layoutStore.closeMobileMenu()
    }
  }
)

function handleToggle() {
  if (isDesktop.value) {
    layoutStore.toggleSidebar()
  } else {
    layoutStore.closeMobileMenu()
  }
}

function handleMenuClick() {
  if (!isDesktop.value) {
    layoutStore.closeMobileMenu()
  }
}

function goHome() {
  handleMenuClick()
  if (route.path !== ROUTES.DASHBOARD) {
    router.push(ROUTES.DASHBOARD)
  }
}
</script>

<style scoped>
.app-sidebar {
  width: var(--sidebar-w, 16rem);
  height: 100dvh;
  background: var(--color-surface);
  border-right: 1px solid var(--color-border);
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  transition: width 0.22s ease, transform 0.24s cubic-bezier(0.22, 1, 0.36, 1);
  z-index: var(--z-sidebar, 250);
  overflow: hidden;
}

.app-sidebar--collapsed {
  width: var(--sidebar-collapsed-w, 5.2857rem);
}

.app-sidebar--mobile {
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  width: min(82vw, 20rem);
  max-width: 20rem;
  transform: translateX(-100%);
  box-shadow: none;
  padding-top: var(--safe-top, 0);
  padding-bottom: var(--safe-bottom, 0);
}

.app-sidebar--mobile.app-sidebar--open {
  transform: translateX(0);
  box-shadow: 0 1.2857rem 2.8571rem var(--color-ink-alpha-18);
}

.app-sidebar__nav {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 0.8571rem 0.7143rem;
}

.app-sidebar__menu {
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 0.2857rem;
}

.sidebar-backdrop {
  position: fixed;
  inset: 0;
  background: var(--color-ink-alpha-45);
  backdrop-filter: blur(2px);
  z-index: 249;
}

.sidebar-backdrop-enter-active,
.sidebar-backdrop-leave-active {
  transition: opacity 0.22s ease;
}

.sidebar-backdrop-enter-from,
.sidebar-backdrop-leave-to {
  opacity: 0;
}
</style>
