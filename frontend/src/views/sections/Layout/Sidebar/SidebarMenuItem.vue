<template>
  <li class="sidebar__menu-item">
    <component
      :is="item.route ? 'router-link' : 'button'"
      :to="item.route || undefined"
      :active-class="item.route ? '' : undefined"
      :exact-active-class="item.route ? '' : undefined"
      :type="item.route ? undefined : 'button'"
      :title="isCollapsed ? itemLabel : ''"
      :class="[
        'sidebar__menu-link',
        {
          'sidebar__menu-link--active': isActive,
          'sidebar__menu-link--collapsed': isCollapsed,
        },
      ]"
      @click="handleClick"
    >
      <VIcon :icon="item.icon" size="1.5rem" class="sidebar__menu-icon" />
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
  item: {
    type: Object,
    required: true,
  },
  isCollapsed: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['menu-click'])
const route = useRoute()
const { t } = useI18n()

const isActive = computed(() => Boolean(props.item.route) && route.path === props.item.route)
const itemLabel = computed(() =>
  props.item.labelKey ? t(props.item.labelKey) : props.item.label || ''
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
  gap: 0.8571rem;
  padding: 0.7143rem 0.8571rem;
  border-radius: 0.8571rem;
  border: none;
  background: transparent;
  color: var(--color-slate-600);
  text-decoration: none;
  font-size: 1rem;
  font-weight: 500;
  cursor: pointer;
  min-height: var(--target-size, 2.8571rem);
  transition: background-color 0.15s ease, color 0.15s ease;
}

.sidebar__menu-link--collapsed {
  justify-content: center;
  padding: 0.7143rem;
}

.sidebar__menu-link:hover {
  background-color: var(--color-slate-100);
  color: var(--color-slate-800);
}

.sidebar__menu-link--active {
  background-color: var(--color-primary-50);
  color: var(--color-primary-600);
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
