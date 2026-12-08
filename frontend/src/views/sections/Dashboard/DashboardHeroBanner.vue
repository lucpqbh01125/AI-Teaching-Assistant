<template>
  <section class="hero-banner">
    <div class="hero-banner__bg-decor" aria-hidden="true">
      <svg viewBox="0 0 640 220" fill="none" preserveAspectRatio="none" class="hero-banner__bg-svg">
        <circle cx="560" cy="30" r="110" fill="currentColor" opacity="0.1" />
        <circle cx="490" cy="195" r="85" fill="currentColor" opacity="0.08" />
        <path
          d="M0 175 C160 120 320 220 640 135 L640 220 L0 220 Z"
          fill="currentColor"
          opacity="0.06"
        />
      </svg>
    </div>

    <div class="hero-banner__content">
      <div class="hero-banner__meta-row">
        <span class="hero-banner__pill">
          <VIcon :icon="APP_ICONS.SPARKLES" size="1rem" />
          <span>{{ t('dashboard.heroBadge') }}</span>
        </span>
        <span class="hero-banner__date">{{ formattedToday }}</span>
      </div>

      <h1 class="hero-banner__title">
        {{ t('header.welcomeBack', { name: displayName }) }}
      </h1>
      <p class="hero-banner__subtitle">
        {{ t('header.dashboardSubtitle') }}
      </p>

      <div class="hero-banner__actions">
        <VButton
          variant="white"
          size="md"
          :icon="APP_ICONS.CLOUD_UPLOAD"
          :label="t('dashboard.heroQuickUpload')"
          :to="ROUTES.DOCUMENTS"
          class="hero-action--primary"
        />
        <router-link :to="ROUTES.CALENDAR" class="hero-action hero-action--soft">
          <VIcon :icon="APP_ICONS.CALENDAR" size="1.1429rem" />
          <span>{{ t('dashboard.heroQuickEvent') }}</span>
        </router-link>
        <router-link :to="ROUTES.CHART" class="hero-action hero-action--soft">
          <VIcon :icon="APP_ICONS.CHART" size="1.1429rem" />
          <span>{{ t('dashboard.heroQuickChart') }}</span>
        </router-link>
      </div>
    </div>

    <div class="hero-banner__illustration" aria-hidden="true">
      <svg viewBox="0 0 220 156" fill="none" class="hero-banner__art">
        <rect x="18" y="20" width="142" height="102" rx="14" fill="currentColor" opacity="0.12" />
        <rect x="30" y="34" width="68" height="10" rx="5" fill="currentColor" opacity="0.45" />
        <rect x="30" y="52" width="112" height="7" rx="3.5" fill="currentColor" opacity="0.22" />
        <rect x="30" y="66" width="92" height="7" rx="3.5" fill="currentColor" opacity="0.22" />
        <rect x="30" y="88" width="22" height="22" rx="6" fill="currentColor" opacity="0.3" />
        <rect x="60" y="80" width="22" height="30" rx="6" fill="currentColor" opacity="0.48" />
        <rect x="90" y="72" width="22" height="38" rx="6" fill="currentColor" opacity="0.7" />
        <rect x="120" y="84" width="22" height="26" rx="6" fill="currentColor" opacity="0.38" />
        <circle cx="174" cy="48" r="24" fill="currentColor" opacity="0.18" />
        <path
          d="M174 36 L177.5 44.5 L186 48 L177.5 51.5 L174 60 L170.5 51.5 L162 48 L170.5 44.5 Z"
          fill="currentColor"
          opacity="0.9"
        />
        <rect x="140" y="92" width="64" height="44" rx="12" fill="currentColor" opacity="0.2" />
        <circle cx="158" cy="114" r="6" fill="currentColor" opacity="0.75" />
        <rect x="170" y="108" width="24" height="5" rx="2.5" fill="currentColor" opacity="0.55" />
        <rect x="170" y="117" width="16" height="4" rx="2" fill="currentColor" opacity="0.35" />
      </svg>
    </div>
  </section>
</template>

<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { APP_ICONS, ROUTES } from '@/constants'
import { getAppIntlLocale } from '@/plugins/i18n'
import VButton from '@/views/components/VButton/VButton.vue'
import VIcon from '@/views/components/VIcon/VIcon.vue'

const props = defineProps({
  username: {
    type: String,
    default: '',
  },
})

const { t, locale } = useI18n()

const displayName = computed(() => props.username || t('app.userFallback'))

const formattedToday = computed(() => {
  void locale.value
  return new Date().toLocaleDateString(getAppIntlLocale(), {
    weekday: 'short',
    month: 'short',
    day: 'numeric',
  })
})
</script>

<style scoped>
.hero-banner {
  position: relative;
  overflow: hidden;
  border-radius: var(--radius-xl, 1.4286rem);
  padding: 1.5714rem 1.8571rem;
  margin-bottom: var(--section-gap, 1.5rem);
  background: var(--gradient-brand);
  color: var(--color-white);
  box-shadow: var(--shadow-md);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1.4286rem;
}

.hero-banner__bg-decor {
  position: absolute;
  inset: 0;
  pointer-events: none;
  z-index: 0;
}

.hero-banner__bg-svg {
  width: 100%;
  height: 100%;
}

.hero-banner__content {
  position: relative;
  z-index: 1;
  min-width: 0;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 0.5714rem;
}

.hero-banner__meta-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.5714rem;
}

.hero-banner__pill {
  display: inline-flex;
  align-items: center;
  gap: 0.3571rem;
  padding: 0.2143rem 0.7143rem;
  border-radius: var(--radius-pill, 71.3571rem);
  background: var(--color-surface-alpha-16);
  border: 0.0714rem solid var(--color-surface-alpha-24);
  font-size: 0.8214rem;
  font-weight: 600;
  letter-spacing: 0.02em;
}

.hero-banner__date {
  font-size: 0.8571rem;
  opacity: 0.88;
  font-weight: 500;
}

.hero-banner__title {
  margin: 0.1429rem 0 0;
  font-size: var(--fs-2xl, 1.7143rem);
  font-weight: 700;
  line-height: 1.2;
  letter-spacing: -0.015em;
  color: var(--color-white);
}

.hero-banner__subtitle {
  margin: 0;
  font-size: var(--fs-sm, 0.9286rem);
  opacity: 0.9;
  max-width: 40rem;
  line-height: 1.45;
}

.hero-banner__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.6429rem;
  margin-top: 0.5714rem;
}

.hero-action {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.4286rem;
  padding: 0.5714rem 1rem;
  border-radius: var(--radius-md, 0.8571rem);
  font-size: 0.9286rem;
  font-weight: 600;
  text-decoration: none;
  transition:
    transform 0.18s ease,
    background-color 0.18s ease,
    box-shadow 0.18s ease;
  white-space: nowrap;
}

.hero-action:hover {
  transform: translateY(-0.0714rem);
}

.hero-action--soft {
  background: var(--color-surface-alpha-16);
  color: var(--color-white);
  border: 0.1429rem solid var(--color-surface-alpha-24);
  height: 3.4286rem;
}

.hero-action--soft:hover {
  background: var(--color-surface-alpha-24);
}

.hero-banner__illustration {
  position: relative;
  z-index: 1;
  flex-shrink: 0;
  width: 15.7143rem;
  height: 11.1429rem;
}

.hero-banner__art {
  width: 100%;
  height: 100%;
}

@media (max-width: 63.9375rem) {
  .hero-banner {
    padding: 1.2857rem 1.3571rem;
  }

  .hero-banner__illustration {
    width: 11.4286rem;
    height: 8.1429rem;
  }
}

@media (max-width: 47.9375rem) {
  .hero-banner {
    flex-direction: column;
    align-items: stretch;
    padding: var(--card-pad, 1.1429rem);
    border-radius: var(--radius-lg, 1.0714rem);
  }

  .hero-banner__illustration {
    display: none;
  }

  .hero-banner__actions {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0.5rem;
  }

  .hero-action--primary {
    grid-column: 1 / -1;
  }
}

@media (max-width: 22.4375rem) {
  .hero-banner {
    padding: 0.9286rem;
  }

  .hero-banner__title {
    font-size: 1.2857rem;
  }

  .hero-banner__actions {
    grid-template-columns: 1fr;
  }

  .hero-action {
    width: 100%;
    padding: 0.5rem 0.7857rem;
    font-size: 0.8571rem;
  }
}
</style>
