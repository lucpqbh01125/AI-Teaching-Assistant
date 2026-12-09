<template>
  <div
    class="sidebar__logo"
    :class="{ 'sidebar__logo--collapsed': isSidebarCollapsed && isDesktop }"
  >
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
      :aria-label="toggleTitle"
      @click="$emit('toggle')"
    >
      <VIcon :icon="toggleIcon" size="1.125rem" />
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
  isSidebarCollapsed: { type: Boolean, default: false },
  isDesktop: { type: Boolean, default: true },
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
  min-height: var(--header-h, 4rem);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 0.875rem;
  border-bottom: 1px solid var(--color-border-subtle);
  flex-shrink: 0;
  gap: 0.5rem;
}

.sidebar__logo--collapsed {
  flex-direction: column;
  justify-content: center;
  padding: 0.625rem 0.5rem;
  gap: 0.5rem;
}

.sidebar__brand {
  display: flex;
  align-items: center;
  gap: 0.625rem;
  background: transparent;
  border: none;
  padding: 0;
  cursor: pointer;
  min-width: 0;
}

.sidebar__logo-img {
  height: 2.125rem;
  width: 2.125rem;
  object-fit: contain;
  border-radius: var(--radius-sm);
  flex-shrink: 0;
}

.sidebar__logo-text {
  font-family: var(--font-display);
  font-size: 1rem;
  font-weight: 700;
  color: var(--color-heading);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar__toggle {
  width: 2rem;
  height: 2rem;
  border-radius: var(--radius-sm);
  border: 1px solid var(--color-border);
  background: var(--color-surface);
  color: var(--color-text-secondary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  flex-shrink: 0;
  transition:
    background-color 0.15s ease,
    color 0.15s ease,
    border-color 0.15s ease;
}

.sidebar__toggle:hover {
  background: var(--color-primary-50);
  border-color: var(--color-primary-200);
  color: var(--color-primary-600);
}
</style>
