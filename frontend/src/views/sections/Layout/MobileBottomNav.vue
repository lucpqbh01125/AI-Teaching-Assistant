<template>
  <nav v-if="isMobile" class="mobile-bottom-nav" :aria-label="t('nav.mobileNav')">
    <router-link
      v-for="item in SIDEBAR_ITEMS_TOP"
      :key="item.id"
      :to="item.route"
      active-class=""
      exact-active-class=""
      class="mobile-bottom-nav__item"
      :class="{ 'mobile-bottom-nav__item--active': route.path === item.route }"
      :aria-label="t(item.labelKey)"
    >
      <span class="mobile-bottom-nav__icon-wrap">
        <VIcon
          :icon="item.icon"
          :filled="route.path === item.route"
          :size="isIphone5 ? '1.3571rem' : '1.5rem'"
        />
      </span>
      <span v-if="!isIphone5" class="mobile-bottom-nav__label">
        {{ t(item.labelKey) }}
      </span>
    </router-link>

    <button
      type="button"
      class="mobile-bottom-nav__item"
      :class="{ 'mobile-bottom-nav__item--active': layoutStore.mobileMenuOpen }"
      :aria-label="t('nav.more')"
      @click="layoutStore.toggleMobileMenu()"
    >
      <span class="mobile-bottom-nav__icon-wrap">
        <VIcon :icon="APP_ICONS.MENU" :size="isIphone5 ? '1.3571rem' : '1.5rem'" />
      </span>
      <span v-if="!isIphone5" class="mobile-bottom-nav__label">
        {{ t('nav.more') }}
      </span>
    </button>
  </nav>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'
import { useResponsive } from '@/composables'
import { APP_ICONS, SIDEBAR_ITEMS_TOP } from '@/constants'
import { useLayoutStore } from '@/stores'
import VIcon from '@/views/components/VIcon/VIcon.vue'

const { t } = useI18n()
const route = useRoute()
const layoutStore = useLayoutStore()
const { isMobile, isIphone5 } = useResponsive()
</script>

<style scoped>
.mobile-bottom-nav {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: var(--z-bottom-nav, 180);
  height: calc(var(--bottom-nav-h, 4.2857rem) + var(--safe-bottom, 0rem));
  padding: 0.3571rem 0.4286rem calc(0.3571rem + var(--safe-bottom, 0rem));
  background: var(--color-surface-alpha-92);
  backdrop-filter: blur(0.8571rem);
  -webkit-backdrop-filter: blur(0.8571rem);
  border-top: 0.0714rem solid var(--color-slate-200);
  box-shadow: 0 -0.2857rem 1.2857rem var(--color-ink-alpha-08);
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  align-items: center;
  gap: 0.1429rem;
}

.mobile-bottom-nav__item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 0.1429rem;
  min-height: 2.8571rem;
  padding: 0.2143rem 0.1429rem;
  border-radius: 0.7143rem;
  border: none;
  background: transparent;
  color: var(--color-slate-500);
  text-decoration: none;
  cursor: pointer;
  transition:
    color 0.18s ease,
    background-color 0.18s ease,
    transform 0.18s ease;
}

.mobile-bottom-nav__icon-wrap {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 2.4286rem;
  height: 1.8571rem;
  border-radius: 71.3571rem;
  transition: background-color 0.18s ease;
}

.mobile-bottom-nav__label {
  font-size: 0.7143rem;
  font-weight: 500;
  line-height: 1.1;
  max-width: 100%;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.mobile-bottom-nav__item--active {
  color: var(--color-primary-600);
}

.mobile-bottom-nav__item--active .mobile-bottom-nav__icon-wrap {
  background-color: var(--color-primary-50);
}

.mobile-bottom-nav__item--active .mobile-bottom-nav__label {
  font-weight: 700;
}
</style>
