<template>
  <section class="contact-section">
    <div class="contact-container">
      <h2 class="contact-title">{{ t('helpCenter.contact.title') }}</h2>
      <p class="contact-subtitle">{{ t('helpCenter.contact.subtitle') }}</p>

      <form class="contact-form" @submit.prevent="$emit('submit')">
        <div class="contact-form-row r-grid-2">
          <VInput
            id="contact-name"
            :model-value="form.name"
            type="text"
            :maxlength="128"
            :disabled="submitting"
            :label="t('helpCenter.contact.nameLabel')"
            :placeholder="t('helpCenter.contact.namePlaceholder')"
            :icon="APP_ICONS.USER"
            required
            @update:model-value="updateField('name', $event)"
          />

          <VInput
            id="contact-email"
            :model-value="form.email"
            type="email"
            :maxlength="254"
            :disabled="submitting"
            :label="t('helpCenter.contact.emailLabel')"
            :placeholder="t('helpCenter.contact.emailPlaceholder')"
            :icon="APP_ICONS.EMAIL"
            required
            @update:model-value="updateField('email', $event)"
          />
        </div>

        <VTextarea
          id="contact-message"
          :model-value="form.message"
          :maxlength="4000"
          :disabled="submitting"
          :label="t('helpCenter.contact.messageLabel')"
          :placeholder="t('helpCenter.contact.messagePlaceholder')"
          :rows="5"
          required
          @update:model-value="updateField('message', $event)"
        />

        <VButton
          type="submit"
          variant="primary"
          size="lg"
          block
          :loading="submitting"
          :disabled="submitting"
          :icon="APP_ICONS.SEND"
          :label="t('helpCenter.contact.submitButton')"
        />
      </form>
    </div>
  </section>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { APP_ICONS } from '@/constants'
import VButton from '@/views/components/VButton/VButton.vue'
import VInput from '@/views/components/VInput/VInput.vue'
import VTextarea from '@/views/components/VTextarea/VTextarea.vue'

const props = defineProps({
  form: {
    type: Object,
    required: true,
  },
  submitting: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['update:form', 'submit'])
const { t } = useI18n()

const updateField = (field, value) => {
  emit('update:form', {
    ...props.form,
    [field]: value,
  })
}
</script>

<style scoped>
.contact-section {
  flex: 1;
  padding: var(--card-pad, 1.7143rem);
  background-color: var(--color-surface);
  border-radius: var(--radius-lg, 1.1429rem);
  border: 0.0714rem solid var(--color-slate-200);
  box-shadow: var(--shadow-xs);
  width: 100%;
}

.contact-title {
  font-size: var(--fs-xl, 1.5rem);
  font-weight: 700;
  color: var(--color-slate-900);
  margin: 0 0 0.4286rem;
}

.contact-subtitle {
  font-size: 0.9643rem;
  color: var(--color-slate-500);
  margin: 0 0 1.4286rem;
  line-height: 1.5;
}

.contact-form {
  display: flex;
  flex-direction: column;
  gap: 1.1429rem;
}
</style>
