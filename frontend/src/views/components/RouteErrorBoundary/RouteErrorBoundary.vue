<script setup>
import { onErrorCaptured, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'
import { APP_ICONS } from '@/assets/icons'
import { logger } from '@/utils/logger'
import VButton from '@/views/components/VButton/VButton.vue'
import VIcon from '@/views/components/VIcon/VIcon.vue'

const { t } = useI18n()
const route = useRoute()

const hasError = ref(false)
const renderKey = ref(0)

watch(
  () => route.fullPath,
  () => {
    if (hasError.value) {
      hasError.value = false
    }
  },
)

onErrorCaptured((error, _instance, info) => {
  logger.error('RouteErrorBoundary', `Captured render error (${info})`, error)
  hasError.value = true
  return false
})

const handleRetry = () => {
  hasError.value = false
  renderKey.value += 1
}

const handleReload = () => {
  if (typeof window !== 'undefined') {
    window.location.reload()
  }
}
</script>

<template>
  <div v-if="hasError" class="route-error-boundary" role="alert">
    <div class="route-error-boundary__card">
      <div class="route-error-boundary__icon">
        <VIcon :icon="APP_ICONS.ERROR_OUTLINE" size="2rem" />
      </div>
      <h2 class="route-error-boundary__title">{{ t('errors.unexpected') }}</h2>
      <p class="route-error-boundary__message">{{ t('errors.serverError') }}</p>
      <div class="route-error-boundary__actions">
        <VButton variant="primary" size="md" :icon="APP_ICONS.REFRESH" @click="handleRetry">
          {{ t('common.retry') }}
        </VButton>
        <VButton variant="outline" size="md" @click="handleReload">
          {{ t('common.refresh') }}
        </VButton>
      </div>
    </div>
  </div>
  <div v-else :key="renderKey" class="route-error-boundary__slot">
    <slot />
  </div>
</template>

<style scoped>
.route-error-boundary {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
  padding: 2rem 1rem;
}

.route-error-boundary__slot {
  height: 100%;
  min-height: 0;
  display: flex;
  flex-direction: column;
}

.route-error-boundary__card {
  max-width: 28rem;
  width: 100%;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: 1rem;
  padding: 2rem;
  text-align: center;
  box-shadow: var(--shadow-sm);
}

.route-error-boundary__icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 3.5rem;
  height: 3.5rem;
  border-radius: 9999px;
  background: color-mix(in srgb, var(--color-danger, #dc2626) 12%, transparent);
  color: var(--color-danger, #dc2626);
  margin-bottom: 1rem;
}

.route-error-boundary__title {
  margin: 0 0 0.5rem;
  font-size: 1.125rem;
  font-weight: 700;
  color: var(--color-text-primary);
}

.route-error-boundary__message {
  margin: 0 0 1.5rem;
  font-size: 0.9375rem;
  color: var(--color-text-secondary);
  overflow-wrap: anywhere;
}

.route-error-boundary__actions {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
  flex-wrap: wrap;
}
</style>
