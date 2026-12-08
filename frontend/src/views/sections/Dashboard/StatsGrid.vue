<template>
  <div class="stats-grid r-grid-4">
    <VStatCard
      :label="t('dashboard.stats.totalDocuments')"
      :value="stats.documents ?? 0"
      :icon="APP_ICONS.DOCUMENTS"
      tone="blue"
      :trend-text="
        t('dashboard.stats.fromLastWeek', {
          sign: (stats.documentGrowth || 0) >= 0 ? '+' : '',
          value: stats.documentGrowth || 0,
        })
      "
      :trend-tone="(stats.documentGrowth || 0) >= 0 ? 'positive' : 'negative'"
    />

    <VStatCard
      :label="t('dashboard.stats.respondedNotifications')"
      :value="stats.questionsAnswered ?? 0"
      :icon="APP_ICONS.QUESTION_ANSWER"
      tone="green"
      :trend-text="t('dashboard.stats.questionsResponded')"
      trend-tone="positive"
    />

    <VStatCard
      :label="t('dashboard.stats.tomorrowEvents')"
      :value="stats.announcements ?? 0"
      :icon="APP_ICONS.ANNOUNCEMENT"
      tone="purple"
      :meta="stats.announcementMessage || t('dashboard.stats.noEventsTomorrow')"
      :clickable="true"
      @click="$emit('show-tomorrow-events')"
    />

    <VStatCard
      :label="t('dashboard.stats.notificationsRead')"
      :value="stats.readCount ?? 0"
      :icon="APP_ICONS.ARTICLE"
      tone="amber"
      :meta="t('dashboard.stats.readRecord')"
    />
  </div>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { APP_ICONS } from '@/constants'
import VStatCard from '@/views/components/VStatCard/VStatCard.vue'

defineProps({
  stats: {
    type: Object,
    required: true,
  },
})

defineEmits(['show-tomorrow-events'])

const { t } = useI18n()
</script>

<style scoped>
.stats-grid {
  margin-bottom: var(--section-gap, 1.5rem);
  width: 100%;
  max-width: 100%;
}
</style>
