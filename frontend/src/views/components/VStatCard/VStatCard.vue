<template>
  <article
    class="v-stat-card"
    :class="[`v-stat-card--${tone}`, { 'v-stat-card--clickable': clickable }]"
    :role="clickable ? 'button' : undefined"
    :tabindex="clickable ? 0 : undefined"
    @click="clickable && $emit('click')"
    @keydown.enter.prevent="clickable && $emit('click')"
    @keydown.space.prevent="clickable && $emit('click')"
  >
    <div class="v-stat-card__top">
      <div class="v-stat-card__icon">
        <VIcon :icon="icon" size="1.4286rem" />
      </div>
      <div class="v-stat-card__label">{{ label }}</div>
    </div>

    <div class="v-stat-card__body">
      <div class="v-stat-card__value">{{ value }}</div>
    </div>

    <div v-if="trendText || meta" class="v-stat-card__footer">
      <span
        v-if="trendText"
        class="v-stat-card__trend"
        :class="`v-stat-card__trend--${trendTone}`"
        :title="trendText"
      >
        <VIcon
          v-if="trendTone === 'positive' || trendTone === 'negative'"
          :icon="trendTone === 'positive' ? APP_ICONS.TRENDING_UP : APP_ICONS.TRENDING_DOWN"
          size="0.9286rem"
          class="v-stat-card__trend-icon"
        />
        <span class="v-stat-card__trend-text">{{ trendText }}</span>
      </span>
      <span v-else-if="meta" class="v-stat-card__meta" :title="meta">{{ meta }}</span>
    </div>

    <div v-if="progress !== null" class="v-stat-card__progress">
      <div class="v-stat-card__progress-fill" :style="{ width: `${clampedProgress}%` }" />
    </div>
  </article>
</template>

<script setup>
import { computed } from 'vue'
import { APP_ICONS } from '@/constants'
import VIcon from '@/views/components/VIcon/VIcon.vue'

const props = defineProps({
  label: { type: String, required: true },
  value: { type: [String, Number], required: true },
  icon: { type: String, required: true },
  meta: { type: String, default: '' },
  trendText: { type: String, default: '' },
  trendTone: {
    type: String,
    default: 'neutral',
    validator: (v) => ['positive', 'negative', 'neutral', 'warning'].includes(v),
  },
  tone: {
    type: String,
    default: 'blue',
    validator: (v) => ['blue', 'green', 'purple', 'amber', 'rose'].includes(v),
  },
  progress: { type: Number, default: null },
  clickable: { type: Boolean, default: false },
})

defineEmits(['click'])

const clampedProgress = computed(() => Math.max(0, Math.min(100, Number(props.progress) || 0)))
</script>

<style scoped>
.v-stat-card {
  position: relative;
  background: var(--color-surface);
  border-radius: var(--radius-lg);
  padding: var(--card-pad, 1.25rem);
  border: 1px solid var(--color-border);
  box-shadow: var(--shadow-xs);
  display: flex;
  flex-direction: column;
  gap: 0.625rem;
  min-width: 0;
  overflow: hidden;
  transition:
    transform 0.18s ease,
    box-shadow 0.18s ease,
    border-color 0.18s ease;
}

.v-stat-card:hover {
  transform: translateY(-0.1429rem);
  box-shadow: var(--shadow-md);
  border-color: var(--color-slate-300);
}

.v-stat-card--clickable {
  cursor: pointer;
}

.v-stat-card--clickable:focus-visible {
  outline: 2px solid var(--color-primary-500);
  outline-offset: 2px;
}

.v-stat-card__top {
  display: flex;
  align-items: center;
  gap: 0.6429rem;
  min-width: 0;
}

.v-stat-card__icon {
  width: 2.6429rem;
  height: 2.6429rem;
  border-radius: var(--radius-sm, 0.5714rem);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.v-stat-card--blue .v-stat-card__icon {
  background: var(--color-primary-50);
  color: var(--color-primary-600);
}

.v-stat-card--green .v-stat-card__icon {
  background: var(--color-success-50);
  color: var(--color-success-700);
}

.v-stat-card--purple .v-stat-card__icon {
  background: var(--color-accent-50);
  color: var(--color-accent-600);
}

.v-stat-card--amber .v-stat-card__icon {
  background: var(--color-warning-50);
  color: var(--color-warning-700);
}

.v-stat-card--rose .v-stat-card__icon {
  background: var(--color-danger-50);
  color: var(--color-danger-600);
}

.v-stat-card__label {
  flex: 1;
  min-width: 0;
  font-size: 0.8571rem;
  font-weight: 600;
  color: var(--color-slate-600);
  line-height: 1.35;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.v-stat-card__body {
  display: flex;
  align-items: baseline;
  min-width: 0;
}

.v-stat-card__value {
  font-size: var(--fs-2xl, 1.7857rem);
  font-weight: 700;
  color: var(--color-slate-900);
  line-height: 1.15;
  letter-spacing: -0.02em;
  font-variant-numeric: tabular-nums;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.v-stat-card__footer {
  display: flex;
  align-items: center;
  min-width: 0;
  margin-top: auto;
}

.v-stat-card__trend {
  display: inline-flex;
  align-items: center;
  gap: 0.2857rem;
  max-width: 100%;
  padding: 0.2143rem 0.5714rem;
  border-radius: var(--radius-sm, 0.5rem);
  font-size: 0.7857rem;
  font-weight: 600;
  min-width: 0;
  overflow: hidden;
}

.v-stat-card__trend-icon {
  flex-shrink: 0;
}

.v-stat-card__trend-text {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.v-stat-card__trend--positive {
  background: var(--color-success-50);
  color: var(--color-success-700);
}

.v-stat-card__trend--negative {
  background: var(--color-danger-50);
  color: var(--color-danger-600);
}

.v-stat-card__trend--warning {
  background: var(--color-warning-50);
  color: var(--color-warning-700);
}

.v-stat-card__trend--neutral {
  background: var(--color-slate-100);
  color: var(--color-slate-600);
}

.v-stat-card__meta {
  font-size: 0.8214rem;
  color: var(--color-slate-500);
  line-height: 1.35;
  display: block;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.v-stat-card__progress {
  height: 0.3571rem;
  width: 100%;
  background: var(--color-slate-100);
  border-radius: var(--radius-pill, 71.3571rem);
  overflow: hidden;
}

.v-stat-card__progress-fill {
  height: 100%;
  border-radius: var(--radius-pill, 71.3571rem);
  transition: width 0.4s ease;
}

.v-stat-card--blue .v-stat-card__progress-fill {
  background: linear-gradient(90deg, var(--color-primary-600), var(--color-primary-400));
}

.v-stat-card--green .v-stat-card__progress-fill {
  background: linear-gradient(90deg, var(--color-success-700), var(--color-success-500));
}

.v-stat-card--purple .v-stat-card__progress-fill {
  background: linear-gradient(90deg, var(--color-accent-600), var(--color-accent-500));
}

.v-stat-card--amber .v-stat-card__progress-fill {
  background: linear-gradient(90deg, var(--color-warning-700), var(--color-warning-500));
}

.v-stat-card--rose .v-stat-card__progress-fill {
  background: linear-gradient(90deg, var(--color-danger-600), var(--color-danger-400));
}

@media (max-width: 30rem) {
  .v-stat-card {
    padding: 0.8571rem;
    gap: 0.5714rem;
  }

  .v-stat-card__top {
    gap: 0.5rem;
  }

  .v-stat-card__icon {
    width: 2.2857rem;
    height: 2.2857rem;
  }

  .v-stat-card__label {
    font-size: 0.8214rem;
  }

  .v-stat-card__value {
    font-size: 1.5rem;
  }

  .v-stat-card__trend {
    font-size: 0.75rem;
    padding: 0.1786rem 0.4286rem;
  }
}
</style>
