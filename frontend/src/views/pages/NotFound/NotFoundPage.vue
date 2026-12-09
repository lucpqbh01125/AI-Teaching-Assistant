<template>
  <div class="not-found-page">
    <div class="not-found-card">
      <div class="not-found-icon">
        <VIcon :icon="APP_ICONS.ALERT" size="4rem" :color="BASE_COLORS.danger" />
      </div>
      <h1 class="not-found-code">{{ t('notFound.code') }}</h1>
      <h2 class="not-found-title">{{ t('notFound.title') }}</h2>
      <VButton
        variant="primary"
        size="lg"
        :icon="APP_ICONS.HOME"
        :label="t('notFound.goHome')"
        :to="ROUTES.ROOT"
      />
    </div>
  </div>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { APP_ICONS, BASE_COLORS, ROUTES } from '@/constants'
import VButton from '@/views/components/VButton/VButton.vue'
import VIcon from '@/views/components/VIcon/VIcon.vue'

const { t } = useI18n()
</script>

<style scoped>
.not-found-page {
  min-height: 100dvh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1.5rem;
  background: var(--color-bg);
}

.not-found-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 0.7857rem;
  max-width: 28rem;
  width: 100%;
  padding: 2.2857rem 1.7143rem;
  background: var(--color-surface);
  border-radius: var(--radius-xl, 1.4286rem);
  border: 0.0714rem solid var(--color-slate-200);
  box-shadow: var(--shadow-md);
}

.not-found-icon {
  width: 5.7143rem;
  height: 5.7143rem;
  border-radius: 50%;
  background: var(--color-danger-50);
  display: flex;
  align-items: center;
  justify-content: center;
}

.not-found-code {
  margin: 0;
  font-size: 3.4286rem;
  font-weight: 800;
  color: var(--color-slate-900);
  line-height: 1;
}

.not-found-title {
  margin: 0 0 0.5714rem;
  font-size: 1.1429rem;
  font-weight: 500;
  color: var(--color-slate-500);
}
</style>
