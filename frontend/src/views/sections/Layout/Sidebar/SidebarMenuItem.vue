<template>
  <li class="sidebar__menu-item">
    <component
      :is="item.route ? 'router-link' : 'button'"
      :to="item.route || undefined"
      :active-class="item.route ? '' : undefined"
      :exact-active-class="item.route ? '' : undefined"
      :type="item.route ? undefined : 'button'"
      :title="isCollapsed ? itemLabel : ''"
      :aria-label="isCollapsed ? itemLabel : undefined"
      :class="[
        'sidebar__menu-link',
        {
          'sidebar__menu-link--active': isActive,
          'sidebar__menu-link--collapsed': isCollapsed,
        },
      ]"
      @click="handleClick"
    >
      <VIcon :icon="item.icon" size="1.2rem" class="sidebar__menu-icon" />
      <span v-show="!isCollapsed" class="sidebar__menu-text">
        {{ itemLabel }}
      </span>
    </component>
  </li>
</template>

<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'
import VIcon from '@/views/components/VIcon/VIcon.vue'

const props = defineProps({
  item: { type: Object, required: true },
  isCollapsed: { type: Boolean, default: false },
})

const emit = defineEmits(['menu-click'])
const route = useRoute()
const { t } = useI18n()

const isActive = computed(() => {
  if (!props.item.route) return false
  return route.path === props.item.route || route.path.startsWith(`${props.item.route}/`)
})

const itemLabel = computed(() =>
  props.item.labelKey ? t(props.item.labelKey) : props.item.label || '',
)

function handleClick() {
  emit('menu-click', props.item)
}
</script>

<style scoped>
.sidebar__menu-item {
  list-style: none;
}

.sidebar__menu-link {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.625rem 0.75rem;
  border-radius: var(--radius-md);
  border: none;
  background: transparent;
  color: var(--color-text-secondary);
  text-decoration: none;
  font-size: 0.875rem;
  font-weight: 500;
  cursor: pointer;
  min-height: 2.5rem;
  position: relative;
  transition:
    background-color 0.15s ease,
    color 0.15s ease;
}

.sidebar__menu-link--collapsed {
  justify-content: center;
  padding: 0.625rem;
}

.sidebar__menu-link:hover {
  background-color: var(--color-surface-subtle);
  color: var(--color-heading);
}

.sidebar__menu-link--active {
  background-color: var(--color-primary-50);
  color: var(--color-primary-700);
  font-weight: 600;
}

.sidebar__menu-icon {
  flex-shrink: 0;
  color: inherit;
}

.sidebar__menu-text {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
</style>
