<template>
  <div class="v-no-data" :class="[`v-no-data--${variant}`, { 'v-no-data--compact': compact }]">
    <div class="v-no-data__art" aria-hidden="true">
      <svg v-if="variant === 'documents'" viewBox="0 0 140 110" fill="none" class="v-no-data__svg">
        <circle cx="70" cy="56" r="46" fill="currentColor" opacity="0.08" />
        <rect x="30" y="34" width="66" height="50" rx="10" fill="currentColor" opacity="0.16" />
        <path
          d="M30 42 C30 37 34 33 39 33 H56 L62 40 H96 V46 H30 Z"
          fill="currentColor"
          opacity="0.34"
        />
        <rect x="52" y="22" width="56" height="62" rx="10" fill="currentColor" opacity="0.22" />
        <rect x="62" y="36" width="32" height="6" rx="3" fill="currentColor" opacity="0.65" />
        <rect x="62" y="48" width="36" height="5" rx="2.5" fill="currentColor" opacity="0.38" />
        <rect x="62" y="59" width="26" height="5" rx="2.5" fill="currentColor" opacity="0.38" />
      </svg>

      <svg v-else-if="variant === 'trash'" viewBox="0 0 140 110" fill="none" class="v-no-data__svg">
        <circle cx="70" cy="56" r="46" fill="currentColor" opacity="0.08" />
        <rect x="44" y="34" width="52" height="54" rx="10" fill="currentColor" opacity="0.18" />
        <rect x="38" y="28" width="64" height="8" rx="4" fill="currentColor" opacity="0.45" />
        <rect x="58" y="20" width="24" height="8" rx="4" fill="currentColor" opacity="0.32" />
        <rect x="56" y="46" width="6" height="30" rx="3" fill="currentColor" opacity="0.48" />
        <rect x="67" y="46" width="6" height="30" rx="3" fill="currentColor" opacity="0.48" />
        <rect x="78" y="46" width="6" height="30" rx="3" fill="currentColor" opacity="0.48" />
      </svg>

      <svg
        v-else-if="variant === 'calendar'"
        viewBox="0 0 140 110"
        fill="none"
        class="v-no-data__svg"
      >
        <circle cx="70" cy="56" r="46" fill="currentColor" opacity="0.08" />
        <rect x="32" y="26" width="76" height="62" rx="12" fill="currentColor" opacity="0.18" />
        <rect x="32" y="26" width="76" height="18" rx="12" fill="currentColor" opacity="0.42" />
        <rect x="48" y="18" width="8" height="16" rx="4" fill="currentColor" opacity="0.65" />
        <rect x="84" y="18" width="8" height="16" rx="4" fill="currentColor" opacity="0.65" />
        <rect x="44" y="54" width="12" height="10" rx="3" fill="currentColor" opacity="0.38" />
        <rect x="64" y="54" width="12" height="10" rx="3" fill="currentColor" opacity="0.62" />
        <rect x="84" y="54" width="12" height="10" rx="3" fill="currentColor" opacity="0.38" />
        <rect x="44" y="70" width="12" height="10" rx="3" fill="currentColor" opacity="0.28" />
        <rect x="64" y="70" width="12" height="10" rx="3" fill="currentColor" opacity="0.28" />
      </svg>

      <svg
        v-else-if="variant === 'notifications'"
        viewBox="0 0 140 110"
        fill="none"
        class="v-no-data__svg"
      >
        <circle cx="70" cy="56" r="46" fill="currentColor" opacity="0.08" />
        <path
          d="M70 24 C55 24 46 35 46 50 V66 L38 74 H102 L94 66 V50 C94 35 85 24 70 24 Z"
          fill="currentColor"
          opacity="0.24"
        />
        <circle cx="70" cy="82" r="8" fill="currentColor" opacity="0.52" />
        <circle cx="96" cy="34" r="14" fill="currentColor" opacity="0.28" />
        <path
          d="M90 34 L94 38 L102 30"
          stroke="currentColor"
          stroke-width="3.5"
          stroke-linecap="round"
          stroke-linejoin="round"
        />
      </svg>

      <svg
        v-else-if="variant === 'search'"
        viewBox="0 0 140 110"
        fill="none"
        class="v-no-data__svg"
      >
        <circle cx="70" cy="56" r="46" fill="currentColor" opacity="0.08" />
        <circle cx="64" cy="50" r="24" stroke="currentColor" stroke-width="6" opacity="0.45" />
        <circle cx="64" cy="50" r="14" fill="currentColor" opacity="0.14" />
        <path
          d="M82 68 L98 84"
          stroke="currentColor"
          stroke-width="7"
          stroke-linecap="round"
          opacity="0.58"
        />
      </svg>

      <svg v-else-if="variant === 'chart'" viewBox="0 0 140 110" fill="none" class="v-no-data__svg">
        <circle cx="70" cy="56" r="46" fill="currentColor" opacity="0.08" />
        <rect x="34" y="64" width="14" height="22" rx="4" fill="currentColor" opacity="0.28" />
        <rect x="55" y="50" width="14" height="36" rx="4" fill="currentColor" opacity="0.42" />
        <rect x="76" y="38" width="14" height="48" rx="4" fill="currentColor" opacity="0.62" />
        <rect x="97" y="56" width="14" height="30" rx="4" fill="currentColor" opacity="0.34" />
      </svg>

      <svg v-else viewBox="0 0 140 110" fill="none" class="v-no-data__svg">
        <circle cx="70" cy="56" r="46" fill="currentColor" opacity="0.08" />
        <rect x="34" y="30" width="72" height="52" rx="12" fill="currentColor" opacity="0.18" />
        <circle cx="54" cy="48" r="6" fill="currentColor" opacity="0.55" />
        <rect x="66" y="43" width="28" height="5" rx="2.5" fill="currentColor" opacity="0.55" />
        <rect x="66" y="52" width="20" height="4" rx="2" fill="currentColor" opacity="0.34" />
        <rect x="46" y="66" width="48" height="5" rx="2.5" fill="currentColor" opacity="0.3" />
      </svg>
    </div>

    <h4 class="v-no-data__title">{{ resolvedTitle }}</h4>
    <p v-if="resolvedDescription" class="v-no-data__description">{{ resolvedDescription }}</p>

    <div v-if="actionLabel || $slots.default" class="v-no-data__actions">
      <slot>
        <VButton
          v-if="actionLabel"
          :variant="compact ? 'tonal' : 'primary'"
          :size="compact ? 'sm' : 'md'"
          :icon="actionIcon"
          :label="actionLabel"
          :to="actionTo"
          @click="$emit('action')"
        />
      </slot>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import VButton from '@/views/components/VButton/VButton.vue'

const props = defineProps({
  variant: {
    type: String,
    default: 'default',
    validator: (v) =>
      [
        'default',
        'documents',
        'trash',
        'calendar',
        'notifications',
        'activities',
        'search',
        'chart',
      ].includes(v),
  },
  title: {
    type: String,
    default: '',
  },
  message: {
    type: String,
    default: '',
  },
  description: {
    type: String,
    default: '',
  },
  compact: {
    type: Boolean,
    default: false,
  },
  actionLabel: {
    type: String,
    default: '',
  },
  actionIcon: {
    type: String,
    default: '',
  },
  actionTo: {
    type: [String, Object],
    default: null,
  },
})

defineEmits(['action'])

const { t, te } = useI18n()

const resolvedTitle = computed(() => {
  if (props.title) return props.title
  if (props.message) return props.message
  const key = `noData.${props.variant}.title`
  return te(key) ? t(key) : t('noData.default.title')
})

const resolvedDescription = computed(() => {
  if (props.description) return props.description
  const key = `noData.${props.variant}.description`
  return te(key) ? t(key) : ''
})
</script>

<style scoped>
.v-no-data {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 2.5rem 1.2857rem;
  gap: 0.5714rem;
  width: 100%;
  color: var(--color-primary-500);
}

.v-no-data--compact {
  padding: 1.4286rem 1rem;
  gap: 0.4286rem;
}

.v-no-data--trash {
  color: var(--color-danger-500);
}

.v-no-data--calendar {
  color: var(--color-accent-500);
}

.v-no-data--notifications {
  color: var(--color-success-500);
}

.v-no-data--search {
  color: var(--color-warning-500);
}

.v-no-data--chart {
  color: var(--color-accent-600);
}

.v-no-data__art {
  width: 8.5714rem;
  height: 6.7857rem;
  margin-bottom: 0.2857rem;
}

.v-no-data--compact .v-no-data__art {
  width: 6rem;
  height: 4.7143rem;
}

.v-no-data__svg {
  width: 100%;
  height: 100%;
}

.v-no-data__title {
  margin: 0;
  font-size: var(--fs-lg, 1.1429rem);
  font-weight: 700;
  color: var(--color-slate-800);
  line-height: 1.3;
}

.v-no-data--compact .v-no-data__title {
  font-size: 1rem;
}

.v-no-data__description {
  margin: 0;
  font-size: 0.9286rem;
  color: var(--color-slate-500);
  line-height: 1.5;
  max-width: 26rem;
}

.v-no-data--compact .v-no-data__description {
  font-size: 0.8571rem;
  max-width: 20rem;
}

.v-no-data__actions {
  margin-top: 0.5714rem;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 0.5714rem;
}

@media (max-width: 22.4375rem) {
  .v-no-data {
    padding: 1.5rem 0.7857rem;
  }

  .v-no-data__art {
    width: 6.4286rem;
    height: 5rem;
  }
}
</style>
