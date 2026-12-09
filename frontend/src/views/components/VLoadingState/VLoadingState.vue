<template>
  <div class="v-loading-state" :class="{ 'v-loading-state--overlay': overlay }">
    <VIcon :icon="APP_ICONS.LOADING" :size="iconSize" :color="iconColor" :spin="true" />
    <p v-if="message" class="v-loading-state__message">{{ message }}</p>
  </div>
</template>

<script setup>
import { APP_ICONS, BASE_COLORS } from '@/constants'
import VIcon from '@/views/components/VIcon/VIcon.vue'

defineProps({
  message: {
    type: String,
    default: '',
  },
  overlay: {
    type: Boolean,
    default: false,
  },
  iconSize: {
    type: String,
    default: '2rem',
  },
  iconColor: {
    type: String,
    default: BASE_COLORS.primary,
  },
})
</script>

<style scoped>
.v-loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 0.7143rem;
  padding: 1.4286rem 0;
  color: var(--color-slate-500);
}

.v-loading-state--overlay {
  position: fixed;
  inset: 0;
  background: var(--color-surface-alpha-92);
  backdrop-filter: blur(0.2857rem);
  z-index: var(--z-loading-overlay, 1000);
  padding: 0;
}

.v-loading-state__message {
  margin: 0;
  font-size: 0.9286rem;
  color: var(--color-slate-500);
}
</style>
