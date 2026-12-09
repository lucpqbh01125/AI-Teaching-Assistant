<template>
  <section class="settings-section">
    <div class="section-header">
      <div class="section-header__text">
        <h2>{{ t('settings.accountTitle') }}</h2>
        <p>{{ t('settings.accountDescription') }}</p>
      </div>
      <VButton
        :variant="editable ? 'tonal' : 'secondary'"
        size="sm"
        :icon="APP_ICONS.EDIT"
        :disabled="saving"
        :label="t('common.edit')"
        @click="$emit('toggle-edit')"
      />
    </div>

    <div class="subsection-label">{{ t('settings.languageLabel') }}</div>
    <div class="language-cards r-grid-2">
      <button
        v-for="option in languageOptions"
        :key="option.code"
        type="button"
        class="language-card"
        :class="{ 'is-selected': language === option.code }"
        :disabled="saving"
        @click="selectLanguage(option.code)"
      >
        <div class="language-card__badge">{{ option.shortCode }}</div>
        <div class="language-card__body">
          <div class="language-card__title">{{ option.label }}</div>
          <div class="language-card__desc">{{ option.description }}</div>
        </div>
        <div class="language-card__check">
          <VIcon v-if="language === option.code" :icon="APP_ICONS.CHECK_CIRCLE" size="1.4286rem" />
        </div>
      </button>
    </div>

    <div class="subsection-label subsection-label--spaced">
      {{ t('settings.notificationsTitle') }}
    </div>
    <div class="preference-list">
      <label v-for="pref in preferenceToggles" :key="pref.key" class="preference-row">
        <div class="preference-row__icon">
          <VIcon :icon="pref.icon" size="1.2857rem" />
        </div>
        <div class="preference-row__text">
          <div class="preference-row__title">{{ pref.title }}</div>
          <div class="preference-row__desc">{{ pref.description }}</div>
        </div>
        <input
          type="checkbox"
          class="preference-switch"
          :checked="pref.value"
          :disabled="saving"
          @change="togglePreference(pref.event, $event.target.checked)"
        />
      </label>
    </div>
  </section>
</template>

<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { APP_ICONS } from '@/constants'
import VButton from '@/views/components/VButton/VButton.vue'
import VIcon from '@/views/components/VIcon/VIcon.vue'

const props = defineProps({
  language: { type: String, default: 'vi' },
  desktopReminders: { type: Boolean, default: true },
  soundAlerts: { type: Boolean, default: true },
  weeklyDigest: { type: Boolean, default: false },
  editable: { type: Boolean, default: false },
  saving: { type: Boolean, default: false },
})

const emit = defineEmits([
  'update:language',
  'update:desktopReminders',
  'update:soundAlerts',
  'update:weeklyDigest',
  'toggle-edit',
])

const { t } = useI18n()

const languageOptions = computed(() => [
  {
    code: 'en',
    shortCode: 'EN',
    label: t('common.english'),
    description: t('settings.englishDesc'),
  },
  {
    code: 'vi',
    shortCode: 'VI',
    label: t('common.vietnamese'),
    description: t('settings.vietnameseDesc'),
  },
])

const preferenceToggles = computed(() => [
  {
    key: 'desktopReminders',
    event: 'update:desktopReminders',
    icon: APP_ICONS.EVENT_REMINDER,
    title: t('settings.prefDesktopReminders'),
    description: t('settings.prefDesktopRemindersDesc'),
    value: props.desktopReminders,
  },
  {
    key: 'soundAlerts',
    event: 'update:soundAlerts',
    icon: APP_ICONS.BELL,
    title: t('settings.prefSoundAlerts'),
    description: t('settings.prefSoundAlertsDesc'),
    value: props.soundAlerts,
  },
  {
    key: 'weeklyDigest',
    event: 'update:weeklyDigest',
    icon: APP_ICONS.TRENDING_UP,
    title: t('settings.prefWeeklyDigest'),
    description: t('settings.prefWeeklyDigestDesc'),
    value: props.weeklyDigest,
  },
])

const selectLanguage = (code) => {
  if (!props.editable) {
    emit('toggle-edit')
  }
  emit('update:language', code)
}

const togglePreference = (eventName, checked) => {
  if (!props.editable) {
    emit('toggle-edit')
  }
  emit(eventName, checked)
}
</script>

<style scoped>
.settings-section {
  background: var(--color-surface);
  border-radius: var(--radius-lg, 1.1429rem);
  padding: var(--card-pad, 1.5714rem);
  margin-bottom: var(--section-gap, 1.5rem);
  box-shadow: var(--shadow-xs);
  border: 0.0714rem solid var(--color-slate-200);
}

.section-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.8571rem;
  margin-bottom: 1.2857rem;
  flex-wrap: wrap;
}

.section-header h2 {
  font-size: var(--fs-lg, 1.2857rem);
  font-weight: 700;
  color: var(--color-slate-900);
  margin: 0 0 0.2857rem;
}

.section-header p {
  font-size: 0.9286rem;
  color: var(--color-slate-500);
  margin: 0;
  line-height: 1.45;
}

.subsection-label {
  font-size: 0.8214rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--color-slate-500);
  margin-bottom: 0.7143rem;
}

.subsection-label--spaced {
  margin-top: 1.5rem;
}

.language-card {
  display: flex;
  align-items: center;
  gap: 0.9286rem;
  padding: 1.0714rem 1.1429rem;
  border-radius: var(--radius-md, 0.8571rem);
  border: 0.1071rem solid var(--color-slate-200);
  background: var(--color-slate-50);
  text-align: left;
  cursor: pointer;
  transition:
    border-color 0.2s ease,
    background-color 0.2s ease,
    box-shadow 0.2s ease;
  min-width: 0;
}

.language-card:hover {
  border-color: var(--color-primary-300);
  background: var(--color-surface);
}

.language-card.is-selected {
  border-color: var(--color-primary-500);
  background: var(--color-primary-50);
  box-shadow: var(--shadow-xs);
}

.language-card__badge {
  width: 2.7143rem;
  height: 2.7143rem;
  border-radius: var(--radius-md, 0.7143rem);
  background: var(--color-surface);
  border: 0.0714rem solid var(--color-slate-200);
  color: var(--color-slate-700);
  font-size: 0.9286rem;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.language-card.is-selected .language-card__badge {
  background: var(--color-primary-500);
  border-color: var(--color-primary-500);
  color: var(--color-white);
}

.language-card__body {
  flex: 1;
  min-width: 0;
}

.language-card__title {
  font-size: 1rem;
  font-weight: 700;
  color: var(--color-slate-900);
}

.language-card__desc {
  font-size: 0.8214rem;
  color: var(--color-slate-500);
  margin-top: 0.2143rem;
  line-height: 1.35;
}

.language-card__check {
  color: var(--color-primary-600);
  flex-shrink: 0;
  min-width: 1.4286rem;
  display: flex;
  align-items: center;
  justify-content: center;
}

.preference-list {
  display: flex;
  flex-direction: column;
  gap: 0.6429rem;
}

.preference-row {
  display: flex;
  align-items: center;
  gap: 0.8571rem;
  padding: 0.9286rem 1.0714rem;
  border-radius: var(--radius-md, 0.8571rem);
  border: 0.0714rem solid var(--color-slate-200);
  background: var(--color-slate-50);
  cursor: pointer;
  transition:
    border-color 0.18s ease,
    background-color 0.18s ease;
}

.preference-row:hover {
  border-color: var(--color-primary-200);
  background: var(--color-surface);
}

.preference-row__icon {
  width: 2.5714rem;
  height: 2.5714rem;
  border-radius: var(--radius-sm, 0.5714rem);
  background: var(--color-surface);
  border: 0.0714rem solid var(--color-slate-200);
  color: var(--color-primary-600);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.preference-row__text {
  flex: 1;
  min-width: 0;
}

.preference-row__title {
  font-size: 0.9643rem;
  font-weight: 600;
  color: var(--color-slate-900);
}

.preference-row__desc {
  font-size: 0.8214rem;
  color: var(--color-slate-500);
  margin-top: 0.1429rem;
  line-height: 1.35;
}

.preference-switch {
  appearance: none;
  width: 3rem;
  height: 1.7143rem;
  border-radius: var(--radius-pill, 71.3571rem);
  background: var(--color-slate-300);
  position: relative;
  cursor: pointer;
  flex-shrink: 0;
  transition: background-color 0.2s ease;
}

.preference-switch::after {
  content: '';
  position: absolute;
  top: 0.2143rem;
  left: 0.2143rem;
  width: 1.2857rem;
  height: 1.2857rem;
  border-radius: 50%;
  background: var(--color-surface);
  box-shadow: var(--shadow-xs);
  transition: transform 0.2s ease;
}

.preference-switch:checked {
  background: var(--color-primary-500);
}

.preference-switch:checked::after {
  transform: translateX(1.2857rem);
}

.preference-switch:focus-visible {
  outline: 2px solid var(--color-primary-500);
  outline-offset: 2px;
}

.preference-switch:disabled {
  opacity: 0.55;
  cursor: not-allowed;
}
</style>
