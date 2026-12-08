<template>
  <VPageBanner
    :title="t('trash.title')"
    :subtitle="t('trash.retentionNotice', { days: retentionDays })"
    :icon="APP_ICONS.TRASH_BIN"
    tone="rose"
  >
    <template #actions>
      <div class="trash-search-box">
        <VInput
          :model-value="search"
          type="search"
          size="md"
          :icon="APP_ICONS.SEARCH"
          :placeholder="t('trash.searchPlaceholder')"
          :clear-label="t('common.clear')"
          clearable
          @update:model-value="$emit('update:search', $event)"
        />
      </div>
    </template>
  </VPageBanner>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { APP_ICONS } from '@/constants'
import VInput from '@/views/components/VInput/VInput.vue'
import VPageBanner from '@/views/components/VPageBanner/VPageBanner.vue'

defineProps({
  search: { type: String, default: '' },
  retentionDays: { type: Number, required: true },
})

defineEmits(['update:search'])

const { t } = useI18n()
</script>

<style scoped>
.trash-search-box {
  min-width: 18rem;
  width: 100%;
}

@media (max-width: 47.9375rem) {
  .trash-search-box {
    min-width: 0;
  }
}
</style>
