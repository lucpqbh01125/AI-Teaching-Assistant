<template>
  <section class="profile-summary-card">
    <div class="profile-cover" aria-hidden="true">
      <svg viewBox="0 0 600 140" fill="none" preserveAspectRatio="none" class="profile-cover__svg">
        <circle cx="520" cy="24" r="82" fill="currentColor" opacity="0.14" />
        <circle cx="435" cy="128" r="64" fill="currentColor" opacity="0.1" />
        <rect x="64" y="22" width="38" height="38" rx="10" fill="currentColor" opacity="0.1" />
      </svg>
    </div>

    <div class="profile-main">
      <div class="profile-identity">
        <div class="profile-avatar-wrap">
          <div class="profile-avatar">
            <span v-if="initials" class="profile-avatar__initials">{{ initials }}</span>
            <VIcon
              v-else
              :icon="APP_ICONS.ACCOUNT_CIRCLE"
              size="3.5714rem"
              :color="BASE_COLORS.primary"
            />
          </div>
          <span class="profile-verified-dot" :title="t('settings.profileVerified')">
            <VIcon :icon="APP_ICONS.CHECK_CIRCLE" size="1.0714rem" />
          </span>
        </div>

        <div class="profile-details">
          <div class="profile-name-row">
            <h2>{{ name || t('app.userFallback') }}</h2>
            <span class="profile-role-pill">
              <VIcon :icon="APP_ICONS.BADGE" size="0.9286rem" />
              <span>{{ roleDisplayName }}</span>
            </span>
          </div>

          <p class="profile-email">{{ email || t('app.emailPlaceholder') }}</p>

          <div class="profile-meta-pills">
            <span v-if="department || institution" class="meta-pill">
              <VIcon :icon="APP_ICONS.SCHOOL" size="0.9286rem" />
              <span>{{ [department, institution].filter(Boolean).join(' • ') }}</span>
            </span>
            <span v-if="phone" class="meta-pill">
              <VIcon :icon="APP_ICONS.PHONE" size="0.9286rem" />
              <span>{{ phone }}</span>
            </span>
            <span class="meta-pill meta-pill--lang">
              <VIcon :icon="APP_ICONS.TRANSLATE" size="0.9286rem" />
              <span>{{ languageDisplayName }}</span>
            </span>
          </div>
        </div>
      </div>

      <VButton
        variant="primary"
        size="sm"
        :icon="APP_ICONS.EDIT"
        :label="t('common.edit')"
        class="profile-edit-btn"
        @click="$emit('toggle-edit')"
      />
    </div>

    <p v-if="bio" class="profile-bio">{{ bio }}</p>

    <div class="profile-footer-strip">
      <div class="profile-stats">
        <div class="profile-stat">
          <span class="profile-stat__value">{{ documentsCount }}</span>
          <span class="profile-stat__label">{{ t('settings.statsDocuments') }}</span>
        </div>
        <div class="profile-stat">
          <span class="profile-stat__value">{{ eventsCount }}</span>
          <span class="profile-stat__label">{{ t('settings.statsEvents') }}</span>
        </div>
        <div class="profile-stat">
          <span class="profile-stat__value">{{ completeness }}%</span>
          <span class="profile-stat__label">{{ t('settings.statsCompletion') }}</span>
        </div>
      </div>

      <div class="profile-progress-box">
        <div class="profile-progress-head">
          <span>{{ t('settings.profileCompleteness') }}</span>
          <strong>{{ completeness }}%</strong>
        </div>
        <div class="profile-progress-bar">
          <div class="profile-progress-bar__fill" :style="{ width: `${completeness}%` }" />
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { APP_ICONS, BASE_COLORS } from '@/constants'
import VButton from '@/views/components/VButton/VButton.vue'
import VIcon from '@/views/components/VIcon/VIcon.vue'

const props = defineProps({
  name: { type: String, default: '' },
  email: { type: String, default: '' },
  roleDisplayName: { type: String, default: '' },
  department: { type: String, default: '' },
  institution: { type: String, default: '' },
  phone: { type: String, default: '' },
  bio: { type: String, default: '' },
  languageDisplayName: { type: String, default: '' },
  documentsCount: { type: Number, default: 0 },
  eventsCount: { type: Number, default: 0 },
  completeness: { type: Number, default: 0 },
})

defineEmits(['toggle-edit'])

const { t } = useI18n()

const initials = computed(() => {
  const trimmed = String(props.name || '').trim()
  if (!trimmed) return ''
  const parts = trimmed.split(/\s+/).filter(Boolean)
  if (parts.length === 1) return Array.from(parts[0]).slice(0, 2).join('').toUpperCase()
  const firstChar = Array.from(parts[0])[0] || ''
  const lastChar = Array.from(parts[parts.length - 1])[0] || ''
  return `${firstChar}${lastChar}`.toUpperCase()
})
</script>

<style scoped>
.profile-summary-card {
  background: var(--color-surface);
  border-radius: var(--radius-xl, 1.2857rem);
  margin-bottom: var(--section-gap, 1.5rem);
  box-shadow: var(--shadow-sm);
  border: 0.0714rem solid var(--color-slate-200);
  overflow: hidden;
}

.profile-cover {
  height: 7.5rem;
  background: var(--gradient-brand);
  color: var(--color-white);
  position: relative;
}

.profile-cover__svg {
  width: 100%;
  height: 100%;
}

.profile-main {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 1rem;
  padding: 0 var(--card-pad, 1.5714rem) 1.2857rem;
  margin-top: -2.8571rem;
  position: relative;
  z-index: 1;
  flex-wrap: wrap;
}

.profile-identity {
  display: flex;
  align-items: flex-end;
  gap: 1.1429rem;
  min-width: 0;
  flex: 1;
}

.profile-avatar-wrap {
  position: relative;
  flex-shrink: 0;
}

.profile-avatar {
  width: 5.7143rem;
  height: 5.7143rem;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--color-primary-50), var(--color-accent-50));
  border: 0.2857rem solid var(--color-white);
  box-shadow: var(--shadow-md);
  display: flex;
  align-items: center;
  justify-content: center;
}

.profile-avatar__initials {
  font-size: 1.8571rem;
  font-weight: 800;
  color: var(--color-primary-600);
  letter-spacing: 0.02em;
}

.profile-verified-dot {
  position: absolute;
  right: 0.1429rem;
  bottom: 0.1429rem;
  width: 1.5714rem;
  height: 1.5714rem;
  border-radius: 50%;
  background: var(--color-surface);
  color: var(--color-success);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  box-shadow: var(--shadow-xs);
}

.profile-details {
  padding-top: 3rem;
  min-width: 0;
  flex: 1;
}

.profile-name-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.5714rem;
}

.profile-details h2 {
  font-size: var(--fs-xl, 1.4286rem);
  font-weight: 700;
  color: var(--color-slate-900);
  margin: 0;
  line-height: 1.25;
}

.profile-role-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.2857rem;
  padding: 0.2143rem 0.6429rem;
  border-radius: var(--radius-pill, 71.3571rem);
  background: var(--color-accent-50);
  color: var(--color-accent-600);
  font-size: 0.7857rem;
  font-weight: 700;
}

.profile-email {
  font-size: 0.9286rem;
  color: var(--color-slate-500);
  margin: 0.2143rem 0 0.5714rem;
  word-break: break-word;
}

.profile-meta-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4286rem;
}

.meta-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.2857rem;
  padding: 0.2143rem 0.6429rem;
  border-radius: var(--radius-pill, 71.3571rem);
  background: var(--color-slate-100);
  color: var(--color-slate-700);
  font-size: 0.7857rem;
  font-weight: 600;
}

.meta-pill--lang {
  background: var(--color-primary-50);
  color: var(--color-primary-600);
}

.profile-bio {
  margin: 0;
  padding: 0.8571rem var(--card-pad, 1.5714rem);
  border-top: 0.0714rem solid var(--color-slate-100);
  font-size: 0.9286rem;
  color: var(--color-slate-600);
  line-height: 1.55;
}

.profile-footer-strip {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1.2857rem;
  padding: 1rem var(--card-pad, 1.5714rem);
  border-top: 0.0714rem solid var(--color-slate-100);
  background: var(--color-slate-50);
  flex-wrap: wrap;
}

.profile-stats {
  display: flex;
  align-items: center;
  gap: 1.5714rem;
  flex-wrap: wrap;
}

.profile-stat {
  display: flex;
  flex-direction: column;
  gap: 0.0714rem;
}

.profile-stat__value {
  font-size: 1.2857rem;
  font-weight: 800;
  color: var(--color-slate-900);
  line-height: 1.15;
}

.profile-stat__label {
  font-size: 0.7857rem;
  font-weight: 600;
  color: var(--color-slate-500);
  text-transform: uppercase;
  letter-spacing: 0.03em;
}

.profile-progress-box {
  min-width: 14rem;
  flex: 1;
  max-width: 22rem;
  display: flex;
  flex-direction: column;
  gap: 0.3571rem;
}

.profile-progress-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.8214rem;
  color: var(--color-slate-600);
}

.profile-progress-head strong {
  color: var(--color-primary-600);
}

.profile-progress-bar {
  height: 0.4286rem;
  border-radius: var(--radius-pill, 71.3571rem);
  background: var(--color-slate-200);
  overflow: hidden;
}

.profile-progress-bar__fill {
  height: 100%;
  border-radius: var(--radius-pill, 71.3571rem);
  background: var(--gradient-brand);
  transition: width 0.35s ease;
}

@media (max-width: 47.9375rem) {
  .profile-cover {
    height: 5.5rem;
  }

  .profile-main {
    flex-direction: column;
    align-items: stretch;
  }

  .profile-identity {
    flex-direction: column;
    align-items: center;
    text-align: center;
  }

  .profile-details {
    padding-top: 0;
  }

  .profile-name-row,
  .profile-meta-pills {
    justify-content: center;
  }

  .profile-edit-btn {
    width: 100%;
  }

  .profile-footer-strip {
    flex-direction: column;
    align-items: stretch;
  }

  .profile-stats {
    justify-content: space-around;
  }

  .profile-progress-box {
    max-width: none;
    min-width: 0;
  }
}
</style>
