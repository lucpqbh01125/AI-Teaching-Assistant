<template>
  <VDialog
    :model-value="visible"
    :title="payload?.title || t('notifications.announcementFallback')"
    :icon="APP_ICONS.ANNOUNCEMENT"
    tone="warning"
    max-width="32.8571rem"
    @update:model-value="(val) => !val && $emit('close')"
  >
    <p class="notif-modal__message">{{ payload?.message }}</p>
    <div v-if="payload?.created_at" class="notif-modal__time">
      {{ formatTimeAgo(payload.created_at, nowTick) }}
    </div>

    <template #footer>
      <VButton variant="primary" size="sm" :label="t('common.close')" @click="$emit('close')" />
    </template>
  </VDialog>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { useNowTick } from '@/composables'
import { APP_ICONS } from '@/constants'
import { formatTimeAgo } from '@/utils/date'
import VButton from '@/views/components/VButton/VButton.vue'
import VDialog from '@/views/components/VDialog/VDialog.vue'

defineProps({
  visible: { type: Boolean, required: true },
  payload: { type: Object, default: null },
})

defineEmits(['close'])

const { t } = useI18n()
const { nowTick } = useNowTick()
</script>

<style scoped>
.notif-modal__message {
  margin: 0;
  white-space: pre-line;
  overflow-wrap: anywhere;
  line-height: 1.6;
  font-size: 0.9643rem;
  color: var(--color-slate-700);
}

.notif-modal__time {
  margin-top: 0.8571rem;
  font-size: 0.8214rem;
  color: var(--color-slate-400);
}
</style>
