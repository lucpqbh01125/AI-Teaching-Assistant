<template>
  <main class="main-content">
    <div class="settings-container">
      <VNoData
        v-if="!isLoading && loadError"
        variant="default"
        :title="t('errors.loadFailed')"
        :description="loadError"
        :action-label="t('common.retry')"
        :action-icon="APP_ICONS.REFRESH"
        @action="initSettings"
      />

      <template v-else>
        <ProfileSummaryCard
          :name="userProfile.name"
          :email="userProfile.email"
          :role-display-name="roleDisplayName"
          :department="userProfile.department"
          :institution="userProfile.institution"
          :phone="userProfile.phone"
          :bio="userProfile.bio"
          :language-display-name="languageDisplayName"
          :documents-count="workspaceStats.documents"
          :events-count="workspaceStats.events"
          :completeness="profileCompleteness"
          @toggle-edit="toggleEditProfile"
        />

        <PersonalInfoSection
          v-model:name="userProfile.name"
          v-model:email="userProfile.email"
          v-model:role="userProfile.role"
          v-model:phone="userProfile.phone"
          v-model:department="userProfile.department"
          v-model:institution="userProfile.institution"
          v-model:bio="userProfile.bio"
          :editable="editMode.personal"
          :saving="isSaving"
          @toggle-edit="toggleEditField('personal')"
        />

        <AccountPreferencesSection
          v-model:language="userProfile.language"
          v-model:desktop-reminders="userProfile.desktopReminders"
          v-model:sound-alerts="userProfile.soundAlerts"
          v-model:weekly-digest="userProfile.weeklyDigest"
          :editable="editMode.account"
          :saving="isSaving"
          @toggle-edit="toggleEditField('account')"
        />

        <div class="save-bar" :class="{ 'save-bar--dirty': hasChanges }">
          <span v-if="hasChanges" class="save-bar__hint">
            {{ t('settings.unsavedChangesHint') }}
          </span>
          <div class="save-bar__actions">
            <VButton
              v-if="hasChanges"
              variant="secondary"
              size="md"
              :disabled="isSaving"
              :label="t('common.resetChanges')"
              @click="resetChanges"
            />
            <VButton
              variant="primary"
              size="md"
              :disabled="!hasChanges"
              :loading="isSaving"
              :label="isSaving ? t('common.saving') : t('common.saveChanges')"
              @click="saveSettings"
            />
          </div>
        </div>
      </template>

      <VLoadingState
        v-if="isLoading"
        :overlay="true"
        icon-size="3.4286rem"
        :message="t('settings.loadingUserData')"
      />
    </div>
  </main>
</template>

<script setup>
import { onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { onBeforeRouteLeave } from 'vue-router'
import { APP_ICONS } from '@/constants'
import { useSettings } from '@/modules/Settings'
import ConfirmService from '@/services/confirm.service'
import VButton from '@/views/components/VButton/VButton.vue'
import VLoadingState from '@/views/components/VLoadingState/VLoadingState.vue'
import VNoData from '@/views/components/VNoData/VNoData.vue'
import AccountPreferencesSection from '@/views/sections/Settings/AccountPreferencesSection.vue'
import PersonalInfoSection from '@/views/sections/Settings/PersonalInfoSection.vue'
import ProfileSummaryCard from '@/views/sections/Settings/ProfileSummaryCard.vue'

const { t } = useI18n()

const {
  userProfile,
  editMode,
  workspaceStats,
  isLoading,
  isSaving,
  loadError,
  languageDisplayName,
  roleDisplayName,
  profileCompleteness,
  hasChanges,
  toggleEditProfile,
  toggleEditField,
  saveSettings,
  resetChanges,
  initSettings,
} = useSettings()

onBeforeRouteLeave(async () => {
  if (!hasChanges.value || isSaving.value) return true
  return ConfirmService.warning({
    title: t('errors.unsavedLeaveTitle'),
    message: t('errors.unsavedLeaveMessage'),
    confirmText: t('common.confirm'),
    cancelText: t('common.cancel'),
  })
})

onMounted(initSettings)
</script>

<style scoped>
.main-content {
  flex: 1;
  padding: var(--page-pad-y, 1.5rem) var(--page-pad-x, 2rem);
  overflow-y: auto;
  overflow-x: hidden;
  background-color: var(--color-bg);
  width: 100%;
  box-sizing: border-box;
}

.settings-container {
  max-width: 68rem;
  margin: 0 auto;
}

.save-bar {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 0.8571rem;
  padding: 1rem var(--card-pad, 1.5rem);
  background: var(--color-surface);
  border: 0.0714rem solid var(--color-slate-200);
  border-radius: var(--radius-lg, 1.1429rem);
  box-shadow: var(--shadow-xs);
  flex-wrap: wrap;
}

.save-bar--dirty {
  justify-content: space-between;
  border-color: var(--color-primary-200);
  box-shadow: var(--shadow-sm);
}

.save-bar__hint {
  font-size: 0.8929rem;
  font-weight: 600;
  color: var(--color-primary-600);
}

.save-bar__actions {
  display: flex;
  align-items: center;
  gap: 0.6429rem;
  margin-left: auto;
}

@media (max-width: 48rem) {
  .save-bar {
    flex-direction: column;
    align-items: stretch;
  }

  .save-bar__actions {
    width: 100%;
    margin-left: 0;
    flex-direction: column;
  }

  .save-bar__actions :deep(.ui-button) {
    width: 100%;
  }
}
</style>
