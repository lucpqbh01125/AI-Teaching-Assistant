<template>
  <div :class="['sidebar__footer', { 'sidebar__footer--dropdown': isDropdown }]">
    <ul class="sidebar__footer-menu">
      <template v-for="item in visibleItems" :key="item.id">
        <li v-if="item.id === 'logout'" class="sidebar__footer-divider" />
        <SidebarMenuItem
          :item="item"
          :is-collapsed="isCollapsed && !isDropdown"
          @menu-click="handleItemClick"
        />
      </template>
    </ul>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { SIDEBAR_ITEMS_BOTTOM } from '@/constants'
import { useAuth } from '@/composables/useAuth'
import SidebarMenuItem from './SidebarMenuItem.vue'

const props = defineProps({
  isCollapsed: {
    type: Boolean,
    default: false,
  },
  isDropdown: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['action'])
const { logoutWithConfirm } = useAuth()

const visibleItems = computed(() => {
  if (props.isDropdown) {
    return SIDEBAR_ITEMS_BOTTOM.filter((item) => item.id !== 'trash')
  }
  return SIDEBAR_ITEMS_BOTTOM
})

async function handleItemClick(item) {
  emit('action', item)
  if (item.action === 'logout') {
    await logoutWithConfirm()
  }
}
</script>

<style scoped>
.sidebar__footer {
  padding: 0.7143rem 0.7143rem 1rem;
  border-top: 0.0714rem solid var(--color-slate-100);
  flex-shrink: 0;
}

.sidebar__footer--dropdown {
  padding: 0.4286rem;
  border-top: none;
}

.sidebar__footer-menu {
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 0.2857rem;
}

.sidebar__footer-divider {
  list-style: none;
  height: 0.0714rem;
  background-color: var(--color-slate-200);
  margin: 0.2857rem 0.5714rem;
}
</style>
