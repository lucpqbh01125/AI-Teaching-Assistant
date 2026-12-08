<template>
  <div class="sidebar__logo" :class="{ 'sidebar__logo--collapsed': isSidebarCollapsed && isDesktop }">
    <button
      type="button"
      class="sidebar__brand"
      :title="t('nav.goHome')"
      @click="$emit('go-home')"
    >
      <img :src="logoImg" :alt="t('app.name')" class="sidebar__logo-img" />
      <span v-show="!isSidebarCollapsed || !isDesktop" class="sidebar__logo-text">
        {{ t('app.shortName') }}
      </span>
    </button>

    <button
      type="button"
      class="sidebar__toggle"
      :title="toggleTitle"
      @click="$emit('toggle')"
    >
      <VIcon :icon="toggleIcon" size="1.4286rem" />
    </button>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import logoImg from '@/assets/images/logo.png'
import { APP_ICONS } from '@/constants'
import VIcon from '@/views/components/VIcon/VIcon.vue'

const props = defineProps({
  isSidebarCollapsed: {
    type: Boolean,
    default: false,
  },
  isDesktop: {
    type: Boolean,
    default: true,
  },
})

defineEmits(['toggle', 'go-home'])

const { t } = useI18n()

const toggleTitle = computed(() => {
  if (!props.isDesktop) return t('nav.closeMenu')
  return props.isSidebarCollapsed ? t('nav.expandSidebar') : t('nav.collapseSidebar')
})

const toggleIcon = computed(() => {
  if (!props.isDesktop) return APP_ICONS.CLOSE
  return props.isSidebarCollapsed ? APP_ICONS.CHEVRON_RIGHT : APP_ICONS.CHEVRON_LEFT
})
</script>

<style scoped>
.sidebar__logo {
  height: var(--header-h, 4.5714rem);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 1rem;
  border-bottom: 0.0714rem solid var(--color-slate-100);
  flex-shrink: 0;
  gap: 0.5714rem;
}

.sidebar__logo--collapsed {
  justify-content: center;
  padding: 0 0.5714rem;
}

.sidebar__brand {
  display: flex;
  align-items: center;
  gap: 0.7143rem;
  background: transparent;
  border: none;
  padding: 0;
  cursor: pointer;
  min-width: 0;
}

.sidebar__logo--collapsed .sidebar__brand {
  display: none;
}

.sidebar__logo-img {
  height: 2.5714rem;
  width: auto;
  max-width: 2.8571rem;
  object-fit: contain;
  flex-shrink: 0;
}

.sidebar__logo-text {
  font-size: 1.1429rem;
  font-weight: 700;
  color: var(--color-slate-800);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar__toggle {
  width: 2.4286rem;
  height: 2.4286rem;
  border-radius: 0.7143rem;
  border: 0.0714rem solid var(--color-slate-200);
  background: var(--color-white);
  color: var(--color-slate-600);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  flex-shrink: 0;
  transition: background-color 0.15s ease, color 0.15s ease, border-color 0.15s ease;
}

.sidebar__toggle:hover {
  background: var(--color-primary-50);
  border-color: var(--color-primary-200);
  color: var(--color-primary-600);
}
</style>
