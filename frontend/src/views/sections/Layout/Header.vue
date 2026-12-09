<template>
  <header class="app-header">
    <div class="app-header__left">
      <button
        v-if="!isDesktop"
        type="button"
        class="app-header__menu-btn"
        :title="t('nav.openMenu')"
        :aria-label="t('nav.openMenu')"
        @click="layoutStore.toggleMobileMenu()"
      >
        <VIcon :icon="APP_ICONS.MENU" size="1.25rem" />
      </button>

      <div class="app-header__heading">
        <VBreadcrumb v-if="isDesktop && !isHomePage" size="lg" />
        <template v-else>
          <h1 class="app-header__title">{{ headerTitle }}</h1>
          <span v-if="isHomePage && isDesktop" class="app-header__subtitle">
            {{ t('header.dashboardSubtitle') }}
          </span>
        </template>
      </div>
    </div>

    <div class="app-header__right">
      <button
        type="button"
        class="app-header__theme-btn"
        :title="
          themeStore.isDark
            ? t('common.lightMode', 'Light mode')
            : t('common.darkMode', 'Dark mode')
        "
        :aria-label="
          themeStore.isDark
            ? t('common.lightMode', 'Light mode')
            : t('common.darkMode', 'Dark mode')
        "
        @click="themeStore.toggleTheme()"
      >
        <VIcon :icon="themeStore.isDark ? APP_ICONS.SUN : APP_ICONS.MOON" size="1.1rem" />
      </button>

      <VLanguageSwitcher />
      <NotificationBell />

      <div ref="userMenuRef" class="app-header__user">
        <button
          type="button"
          class="app-header__user-trigger"
          :aria-label="t('nav.accountMenu')"
          :aria-expanded="showUserMenu"
          @click.stop="toggleUserMenu"
        >
          <v-avatar size="32" color="primary" class="app-header__avatar">
            <span class="app-header__avatar-text">{{ userInitials }}</span>
          </v-avatar>
          <span v-if="!isMobile" class="app-header__user-name">{{ username }}</span>
          <VIcon
            v-if="!isIphone5"
            :icon="showUserMenu ? APP_ICONS.CHEVRON_UP : APP_ICONS.CHEVRON_DOWN"
            size="1rem"
            class="app-header__chevron"
          />
        </button>

        <Transition name="header-dropdown">
          <div v-if="showUserMenu" class="app-header__dropdown" @click.stop>
            <div class="app-header__dropdown-info">
              <div class="app-header__dropdown-name">{{ username }}</div>
              <div v-if="userEmail" class="app-header__dropdown-email">{{ userEmail }}</div>
            </div>
            <SidebarFooter :is-dropdown="true" @action="closeUserMenu" />
          </div>
        </Transition>
      </div>
    </div>
  </header>
</template>

<script setup>
defineOptions({ name: 'AppHeader' })
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'
import { APP_ICONS, ROUTE_NAMES } from '@/constants'
import { useAuth, useResponsive } from '@/composables'
import { useAuthStore, useLayoutStore, useThemeStore } from '@/stores'
import VBreadcrumb from '@/views/components/VBreadcrumb/VBreadcrumb.vue'
import VLanguageSwitcher from '@/views/components/VLanguageSwitcher/VLanguageSwitcher.vue'
import VIcon from '@/views/components/VIcon/VIcon.vue'
import NotificationBell from './NotificationBell.vue'
import SidebarFooter from './Sidebar/SidebarFooter.vue'

const { t } = useI18n()
const route = useRoute()
const authStore = useAuthStore()
const layoutStore = useLayoutStore()
const themeStore = useThemeStore()
const { username, loadUserProfile } = useAuth()
const { isDesktop, isMobile, isIphone5 } = useResponsive()

const showUserMenu = ref(false)
const userMenuRef = ref(null)

const isHomePage = computed(() => route.name === ROUTE_NAMES.DASHBOARD)

const headerTitle = computed(() => {
  if (isHomePage.value) {
    return isMobile.value
      ? t('header.hiUser', { name: username.value })
      : t('header.welcomeBack', { name: username.value })
  }
  if (route.meta?.titleKey) {
    return t(route.meta.titleKey)
  }
  return t('app.name')
})

const userEmail = computed(() => authStore.user?.email || '')

const userInitials = computed(() => {
  const parts = String(username.value || 'U')
    .trim()
    .split(/\s+/)
    .filter(Boolean)
  if (parts.length >= 2) {
    const firstChar = Array.from(parts[0])[0] || ''
    const lastChar = Array.from(parts[parts.length - 1])[0] || ''
    return `${firstChar}${lastChar}`.toUpperCase()
  }
  return Array.from(parts[0] || 'U')
    .slice(0, 2)
    .join('')
    .toUpperCase()
})

function toggleUserMenu() {
  showUserMenu.value = !showUserMenu.value
}

function closeUserMenu() {
  showUserMenu.value = false
}

function handleClickOutside(event) {
  if (showUserMenu.value && userMenuRef.value && !userMenuRef.value.contains(event.target)) {
    showUserMenu.value = false
  }
}

onMounted(() => {
  loadUserProfile()
  document.addEventListener('click', handleClickOutside)
})

onBeforeUnmount(() => {
  document.removeEventListener('click', handleClickOutside)
})
</script>

<style scoped>
.app-header {
  height: var(--header-h, 4rem);
  width: 100%;
  background: var(--color-surface-alpha-92);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--color-border);
  padding: 0 var(--page-px, 1.5rem);
  padding-top: var(--safe-top, 0rem);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  flex-shrink: 0;
  position: sticky;
  top: 0;
  z-index: var(--z-sticky, 100);
}

.app-header__left {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  min-width: 0;
  flex: 1;
}

.app-header__menu-btn,
.app-header__theme-btn {
  width: 2.375rem;
  height: 2.375rem;
  border-radius: var(--radius-md);
  border: 1px solid var(--color-border);
  background: var(--color-surface);
  color: var(--color-text-secondary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  flex-shrink: 0;
  transition:
    background-color 0.16s ease,
    border-color 0.16s ease,
    color 0.16s ease;
}

.app-header__menu-btn:hover,
.app-header__theme-btn:hover {
  background: var(--color-surface-subtle);
  border-color: var(--color-border-strong);
  color: var(--color-primary-600);
}

.app-header__heading {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.app-header__title {
  margin: 0;
  font-size: clamp(1rem, 2vw, 1.25rem);
  line-height: 1.25;
  font-weight: 700;
  color: var(--color-heading);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.app-header__subtitle {
  font-size: 0.8125rem;
  color: var(--color-text-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.app-header__right {
  display: flex;
  align-items: center;
  gap: 0.625rem;
  flex-shrink: 0;
}

.app-header__user {
  position: relative;
}

.app-header__user-trigger {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.25rem 0.625rem 0.25rem 0.25rem;
  border-radius: var(--radius-pill);
  border: 1px solid var(--color-border);
  background: var(--color-surface);
  cursor: pointer;
  transition:
    background-color 0.15s ease,
    border-color 0.15s ease;
}

.app-header__user-trigger:hover {
  background: var(--color-surface-subtle);
  border-color: var(--color-border-strong);
}

.app-header__avatar-text {
  font-size: 0.75rem;
  font-weight: 700;
  color: var(--color-white);
}

.app-header__user-name {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--color-heading);
  max-width: 9.5rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.app-header__chevron {
  color: var(--color-text-muted);
}

.app-header__dropdown {
  position: absolute;
  top: calc(100% + 0.5rem);
  right: 0;
  width: 15.5rem;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-lg);
  overflow: hidden;
  z-index: var(--z-dropdown, 190);
}

.app-header__dropdown-info {
  padding: 0.75rem 1rem;
  border-bottom: 1px solid var(--color-border-subtle);
  background: var(--color-surface-subtle);
}

.app-header__dropdown-name {
  font-size: 0.9375rem;
  font-weight: 600;
  color: var(--color-heading);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.app-header__dropdown-email {
  font-size: 0.8125rem;
  color: var(--color-text-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.header-dropdown-enter-active,
.header-dropdown-leave-active {
  transition:
    opacity 0.16s ease,
    transform 0.16s ease;
}

.header-dropdown-enter-from,
.header-dropdown-leave-to {
  opacity: 0;
  transform: translateY(-0.375rem);
}

@media (max-width: 30rem) {
  .app-header {
    gap: 0.5rem;
  }

  .app-header__right {
    gap: 0.375rem;
  }

  .app-header__user-trigger {
    padding: 0.1875rem;
  }
}
</style>
