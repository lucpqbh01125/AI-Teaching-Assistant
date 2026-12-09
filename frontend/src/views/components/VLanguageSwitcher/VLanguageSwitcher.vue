<template>
  <button
    type="button"
    class="v-language-switcher"
    :class="{ 'v-language-switcher--floating': floating }"
    :title="t('nav.switchLanguage')"
    :aria-label="t('nav.switchLanguage')"
    @click="toggleLocale"
  >
    <VIcon :icon="APP_ICONS.TRANSLATE" size="1.1429rem" />
    <span>{{ currentLocaleInfo.shortLabel }}</span>
  </button>
</template>

<script setup>
import { APP_ICONS } from '@/constants'
import { useLocale } from '@/composables/useLocale'
import VIcon from '@/views/components/VIcon/VIcon.vue'

defineProps({
  floating: {
    type: Boolean,
    default: false,
  },
})

const { currentLocaleInfo, toggleLocale, t } = useLocale()
</script>

<style scoped>
.v-language-switcher {
  display: inline-flex;
  align-items: center;
  gap: 0.3571rem;
  height: 2.2857rem;
  padding: 0 0.7143rem;
  border-radius: 71.3571rem;
  border: 0.0714rem solid var(--color-slate-200);
  background: var(--color-surface);
  color: var(--color-slate-700);
  font-size: 0.8571rem;
  font-weight: 600;
  cursor: pointer;
  transition:
    background-color 0.15s ease,
    border-color 0.15s ease,
    color 0.15s ease;
}

.v-language-switcher:hover {
  background: var(--color-primary-50);
  border-color: var(--color-primary-200);
  color: var(--color-primary-600);
}

.v-language-switcher--floating {
  position: fixed;
  top: 1.1429rem;
  right: 1.1429rem;
  z-index: 50;
  height: 2.4286rem;
  padding: 0 0.8571rem;
  box-shadow: var(--shadow-sm);
}

@media (max-width: 22.4375rem) {
  .v-language-switcher {
    height: 2rem;
    padding: 0 0.5rem;
    gap: 0.2143rem;
    font-size: 0.7857rem;
  }
}
</style>
