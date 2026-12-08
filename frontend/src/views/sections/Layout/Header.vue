<template>
  <header class="app-header">
    <div class="app-header__left">
      <button
        v-if="!isDesktop"
        type="button"
        class="app-header__menu-btn"
        :aria-label="t('nav.openMenu')"
        @click="layoutStore.toggleMobileMenu()"
      >
        <VIcon :icon="APP_ICONS.MENU" size="1.5714rem" />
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
      <VLanguageSwitcher />
      <NotificationBell />

      <div ref="userMenuRef" class="app-header__user">
        <button
          type="button"
          class="app-header__user-trigger"
          :aria-expanded="showUserMenu"
          @click.stop="toggleUserMenu"
        >
          <v-avatar size="34" color="primary" class="app-header__avatar">
            <span class="app-header__avatar-text">{{ userInitials }}</span>
          </v-avatar>
          <span v-if="!isMobile" class="app-header__user-name">{{ username }}</span>
          <VIcon
            v-if="!isIphone5"
            :icon="showUserMenu ? APP_ICONS.CHEVRON_UP : APP_ICONS.CHEVRON_DOWN"
            size="1.2857rem"
            :color="BASE_COLORS.slate500"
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
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'
import { APP_ICONS, BASE_COLORS, ROUTE_NAMES } from '@/constants'
import { useAuth, useResponsive } from '@/composables'
import { useAuthStore, useLayoutStore } from '@/stores'
import VBreadcrumb from '@/views/components/VBreadcrumb/VBreadcrumb.vue'
import VLanguageSwitcher from '@/views/components/VLanguageSwitcher/VLanguageSwitcher.vue'
import VIcon from '@/views/components/VIcon/VIcon.vue'
import NotificationBell from './NotificationBell.vue'
import SidebarFooter from './Sidebar/SidebarFooter.vue'

const { t } = useI18n()
const route = useRoute()
const authStore = useAuthStore()
const layoutStore = useLayoutStore()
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
  const parts = String(username.value || 'U').trim().split(/\s+/)
  if (parts.length >= 2) {
    return `${parts[0][0]}${parts[parts.length - 1][0]}`.toUpperCase()
  }
  return parts[0].slice(0, 2).toUpperCase()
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
  height: var(--header-h, 4.5714rem);
  width: 100%;
  background: var(--color-surface-alpha-92);
  backdrop-filter: blur(0.8571rem);
  -webkit-backdrop-filter: blur(0.8571rem);
  border-bottom: 0.0714rem solid var(--color-slate-200);
  padding: 0 var(--page-px, 1.7143rem);
  padding-top: var(--safe-top, 0rem);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.8571rem;
  flex-shrink: 0;
  position: sticky;
  top: 0;
  z-index: 150;
}

.app-header__left {
  display: flex;
  align-items: center;
  gap: 0.8571rem;
  min-width: 0;
  flex: 1;
}

.app-header__menu-btn {
  width: var(--target-size, 2.8571rem);
  height: var(--target-size, 2.8571rem);
  border-radius: 0.7143rem;
  border: 0.0714rem solid var(--color-slate-200);
  background: var(--color-white);
  color: var(--color-slate-700);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  flex-shrink: 0;
  transition: background-color 0.15s ease;
}

.app-header__menu-btn:hover {
  background: var(--color-slate-100);
}

.app-header__heading {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.app-header__title {
  margin: 0;
  font-size: clamp(1.1429rem, 2.2vw, 1.4286rem);
  line-height: 1.25;
  font-weight: 700;
  color: var(--color-slate-900);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.app-header__subtitle {
  font-size: 0.8571rem;
  color: var(--color-slate-500);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.app-header__right {
  display: flex;
  align-items: center;
  gap: 0.7143rem;
  flex-shrink: 0;
}

.app-header__user {
  position: relative;
}

.app-header__user-trigger {
  display: flex;
  align-items: center;
  gap: 0.5714rem;
  padding: 0.2857rem 0.5714rem 0.2857rem 0.2857rem;
  border-radius: 71.3571rem;
  border: 0.0714rem solid var(--color-slate-200);
  background: var(--color-white);
  cursor: pointer;
  transition: background-color 0.15s ease, border-color 0.15s ease;
}

.app-header__user-trigger:hover {
  background: var(--color-slate-50);
  border-color: var(--color-slate-300);
}

.app-header__avatar-text {
  font-size: 0.8571rem;
  font-weight: 700;
  color: var(--color-white);
}

.app-header__user-name {
  font-size: 0.9286rem;
  font-weight: 600;
  color: var(--color-slate-800);
  max-width: 10rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.app-header__dropdown {
  position: absolute;
  top: calc(100% + 0.5714rem);
  right: 0;
  width: 16.4286rem;
  background: var(--color-white);
  border: 0.0714rem solid var(--color-slate-200);
  border-radius: 1rem;
  box-shadow: var(--shadow-lg);
  overflow: hidden;
  z-index: 220;
}

.app-header__dropdown-info {
  padding: 0.8571rem 1rem;
  border-bottom: 0.0714rem solid var(--color-slate-100);
  background: var(--color-slate-50);
}

.app-header__dropdown-name {
  font-size: 1rem;
  font-weight: 600;
  color: var(--color-slate-900);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.app-header__dropdown-email {
  font-size: 0.8571rem;
  color: var(--color-slate-500);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.header-dropdown-enter-active,
.header-dropdown-leave-active {
  transition: opacity 0.16s ease, transform 0.16s ease;
}

.header-dropdown-enter-from,
.header-dropdown-leave-to {
  opacity: 0;
  transform: translateY(-0.4286rem);
}

@media (max-width: 30rem) {
  .app-header {
    gap: 0.5rem;
  }

  .app-header__left {
    gap: 0.5rem;
  }

  .app-header__right {
    gap: 0.4286rem;
  }

  .app-header__user-trigger {
    padding: 0.2143rem;
    gap: 0.2857rem;
  }
}

@media (max-width: 22.4375rem) {
  .app-header__title {
    font-size: 1rem;
  }

  .app-header__right {
    gap: 0.2857rem;
  }
}
</style>
