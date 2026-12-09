<template>
  <section class="v-page-banner" :class="`v-page-banner--${tone}`">
    <div class="v-page-banner__decor" aria-hidden="true">
      <svg viewBox="0 0 220 140" fill="none" class="v-page-banner__svg">
        <circle cx="176" cy="24" r="64" fill="currentColor" opacity="0.12" />
        <circle cx="200" cy="112" r="46" fill="currentColor" opacity="0.08" />
        <rect x="92" y="18" width="28" height="28" rx="8" fill="currentColor" opacity="0.1" />
      </svg>
    </div>

    <div class="v-page-banner__main">
      <div v-if="icon" class="v-page-banner__icon">
        <VIcon :icon="icon" size="1.7143rem" />
      </div>

      <div class="v-page-banner__text">
        <div v-if="badge" class="v-page-banner__badge">{{ badge }}</div>
        <h2 class="v-page-banner__title">{{ title }}</h2>
        <p v-if="subtitle" class="v-page-banner__subtitle">{{ subtitle }}</p>
      </div>
    </div>

    <div v-if="$slots.actions" class="v-page-banner__actions">
      <slot name="actions" />
    </div>
  </section>
</template>

<script setup>
import VIcon from '@/views/components/VIcon/VIcon.vue'

defineProps({
  title: { type: String, required: true },
  subtitle: { type: String, default: '' },
  badge: { type: String, default: '' },
  icon: { type: String, default: '' },
  tone: {
    type: String,
    default: 'primary',
    validator: (v) => ['primary', 'teal', 'indigo', 'emerald', 'slate', 'rose'].includes(v),
  },
})
</script>

<style scoped>
.v-page-banner {
  position: relative;
  overflow: hidden;
  border-radius: var(--radius-lg, 1.1429rem);
  padding: var(--card-pad, 1.4286rem) 1.5714rem;
  margin-bottom: var(--section-gap, 1.5rem);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1.1429rem;
  border: 0.0714rem solid var(--color-slate-200);
  box-shadow: var(--shadow-sm);
}

.v-page-banner--primary,
.v-page-banner--teal {
  background: var(--gradient-brand-soft);
  color: var(--color-primary-600);
  border-color: var(--color-primary-200);
}

.v-page-banner--indigo {
  background: linear-gradient(
    135deg,
    var(--color-accent-50) 0%,
    var(--color-surface) 62%,
    var(--color-primary-50) 100%
  );
  color: var(--color-accent-600);
  border-color: var(--color-accent-200);
}

.v-page-banner--emerald {
  background: linear-gradient(
    135deg,
    var(--color-success-50) 0%,
    var(--color-surface) 62%,
    var(--color-primary-50) 100%
  );
  color: var(--color-success-700);
  border-color: var(--color-success-200);
}

.v-page-banner--slate {
  background: linear-gradient(
    135deg,
    var(--color-surface-subtle) 0%,
    var(--color-surface) 65%,
    var(--color-bg) 100%
  );
  color: var(--color-text-secondary);
}

.v-page-banner--rose {
  background: linear-gradient(
    135deg,
    var(--color-danger-50) 0%,
    var(--color-surface) 62%,
    var(--color-warning-50) 100%
  );
  color: var(--color-danger-600);
  border-color: var(--color-danger-200);
}

.v-page-banner__decor {
  position: absolute;
  right: 0;
  top: 0;
  bottom: 0;
  width: 15.7143rem;
  pointer-events: none;
  z-index: 0;
}

.v-page-banner__svg {
  width: 100%;
  height: 100%;
}

.v-page-banner__main {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 1rem;
  min-width: 0;
  flex: 1;
}

.v-page-banner__icon {
  width: 3rem;
  height: 3rem;
  border-radius: var(--radius-md);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  box-shadow: var(--shadow-xs);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.v-page-banner__text {
  min-width: 0;
  flex: 1;
}

.v-page-banner__badge {
  display: inline-flex;
  align-items: center;
  padding: 0.1429rem 0.5714rem;
  margin-bottom: 0.3571rem;
  border-radius: var(--radius-pill, 71.3571rem);
  background: var(--color-surface-alpha-92);
  border: 0.0714rem solid var(--color-slate-200);
  font-size: 0.7857rem;
  font-weight: 600;
  letter-spacing: 0.02em;
}

.v-page-banner__title {
  margin: 0;
  font-size: var(--fs-xl, 1.4286rem);
  font-weight: 700;
  color: var(--color-slate-900);
  line-height: 1.25;
}

.v-page-banner__subtitle {
  margin: 0.2857rem 0 0;
  font-size: var(--fs-sm, 0.9286rem);
  color: var(--color-slate-600);
  line-height: 1.45;
}

.v-page-banner__actions {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.5714rem;
  flex-shrink: 0;
}

@media (max-width: 48rem) {
  .v-page-banner {
    flex-direction: column;
    align-items: stretch;
    padding: var(--card-pad, 1.0714rem);
  }

  .v-page-banner__icon {
    width: 2.8571rem;
    height: 2.8571rem;
  }

  .v-page-banner__actions {
    width: 100%;
  }

  .v-page-banner__actions :deep(.ui-button) {
    flex: 1 1 auto;
  }
}

@media (max-width: 22.4375rem) {
  .v-page-banner__main {
    gap: 0.7143rem;
  }

  .v-page-banner__icon {
    width: 2.5714rem;
    height: 2.5714rem;
  }

  .v-page-banner__actions {
    gap: 0.4286rem;
  }
}
</style>
