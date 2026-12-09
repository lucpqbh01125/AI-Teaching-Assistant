<template>
  <section class="settings-section">
    <div class="section-header">
      <div class="section-header__text">
        <h2>{{ t('settings.personalInfoTitle') }}</h2>
        <p>{{ t('settings.personalInfoDescription') }}</p>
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

    <div class="form-grid r-grid-2">
      <VInput
        id="settings-name"
        :model-value="name"
        type="text"
        size="md"
        :label="t('settings.nameLabel')"
        :placeholder="t('settings.namePlaceholder')"
        :icon="APP_ICONS.USER"
        :disabled="!editable || saving"
        required
        @update:model-value="$emit('update:name', $event)"
      />

      <VInput
        id="settings-email"
        :model-value="email"
        type="email"
        size="md"
        :label="t('settings.emailLabel')"
        :placeholder="t('settings.emailPlaceholder')"
        :icon="APP_ICONS.EMAIL"
        :disabled="!editable || saving"
        required
        @update:model-value="$emit('update:email', $event)"
      />

      <VSelect
        id="settings-role"
        :model-value="role"
        size="md"
        :label="t('settings.roleLabel')"
        :placeholder="t('settings.rolePlaceholder')"
        :options="roleOptions"
        :disabled="!editable || saving"
        @update:model-value="$emit('update:role', $event)"
      />

      <VInput
        id="settings-phone"
        :model-value="phone"
        type="tel"
        size="md"
        :label="t('settings.phoneLabel')"
        :placeholder="t('settings.phonePlaceholder')"
        :icon="APP_ICONS.PHONE"
        :disabled="!editable || saving"
        @update:model-value="$emit('update:phone', $event)"
      />

      <VInput
        id="settings-department"
        :model-value="department"
        type="text"
        size="md"
        :label="t('settings.departmentLabel')"
        :placeholder="t('settings.departmentPlaceholder')"
        :icon="APP_ICONS.WORK"
        :disabled="!editable || saving"
        @update:model-value="$emit('update:department', $event)"
      />

      <VInput
        id="settings-institution"
        :model-value="institution"
        type="text"
        size="md"
        :label="t('settings.institutionLabel')"
        :placeholder="t('settings.institutionPlaceholder')"
        :icon="APP_ICONS.SCHOOL"
        :disabled="!editable || saving"
        @update:model-value="$emit('update:institution', $event)"
      />
    </div>

    <div class="bio-field">
      <VTextarea
        id="settings-bio"
        :model-value="bio"
        :label="t('settings.bioLabel')"
        :placeholder="t('settings.bioPlaceholder')"
        :rows="3"
        :maxlength="240"
        :show-count="true"
        :disabled="!editable || saving"
        @update:model-value="$emit('update:bio', $event)"
      />
    </div>
  </section>
</template>

<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { APP_ICONS } from '@/constants'
import VButton from '@/views/components/VButton/VButton.vue'
import VInput from '@/views/components/VInput/VInput.vue'
import VSelect from '@/views/components/VSelect/VSelect.vue'
import VTextarea from '@/views/components/VTextarea/VTextarea.vue'

defineProps({
  name: { type: String, default: '' },
  email: { type: String, default: '' },
  role: { type: String, default: 'assistant' },
  phone: { type: String, default: '' },
  department: { type: String, default: '' },
  institution: { type: String, default: '' },
  bio: { type: String, default: '' },
  editable: { type: Boolean, default: false },
  saving: { type: Boolean, default: false },
})

defineEmits([
  'update:name',
  'update:email',
  'update:role',
  'update:phone',
  'update:department',
  'update:institution',
  'update:bio',
  'toggle-edit',
])

const { t } = useI18n()

const roleOptions = computed(() => [
  { value: 'lecturer', label: t('settings.roles.lecturer') },
  { value: 'assistant', label: t('settings.roles.assistant') },
  { value: 'student', label: t('settings.roles.student') },
  { value: 'researcher', label: t('settings.roles.researcher') },
])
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

.bio-field {
  margin-top: 1.1429rem;
}
</style>
