<template>
  <section class="recent-activities-section">
    <div class="section-header">
      <div class="section-title-group">
        <span class="section-icon">
          <VIcon :icon="APP_ICONS.ARTICLE" size="1.2143rem" />
        </span>
        <h3>{{ t('dashboard.recentActivities.title') }}</h3>
      </div>

      <router-link :to="ROUTES.DOCUMENTS" class="view-all-link">
        <span>{{ t('common.viewAll') }}</span>
        <VIcon :icon="APP_ICONS.CHEVRON_RIGHT" size="1.1429rem" />
      </router-link>
    </div>

    <VNoData
      v-if="recentActivities.length === 0"
      variant="activities"
      compact
      :action-label="t('dashboard.heroQuickUpload')"
      :action-icon="APP_ICONS.CLOUD_UPLOAD"
      :action-to="ROUTES.DOCUMENTS"
    />

    <div v-else-if="!isMobile" class="activities-table">
      <div class="table-header">
        <div>{{ t('dashboard.recentActivities.taskActivity') }}</div>
        <div>{{ t('dashboard.recentActivities.type') }}</div>
        <div>{{ t('dashboard.recentActivities.status') }}</div>
        <div>{{ t('dashboard.recentActivities.priority') }}</div>
      </div>
      <div class="table-body">
        <div v-for="activity in recentActivities" :key="activity.id" class="activity-row">
          <div class="activity-task">
            <div class="task-title">{{ activity.title }}</div>
            <div class="task-time">{{ activity.timeAgo }}</div>
          </div>
          <div class="activity-cell">
            <v-chip size="small" variant="tonal" :color="getTypeColor(activity.type)">
              {{ activity.type }}
            </v-chip>
          </div>
          <div class="activity-cell">
            <v-chip size="small" variant="tonal" :color="getStatusColor(activity.status)">
              {{ translateStatus(activity.status) }}
            </v-chip>
          </div>
          <div class="activity-cell">
            <v-chip size="small" variant="tonal" :color="getPriorityColor(activity.priority)">
              {{ translatePriority(activity.priority) }}
            </v-chip>
          </div>
        </div>
      </div>
    </div>

    <div v-else class="mobile-activity-list">
      <article v-for="activity in recentActivities" :key="activity.id" class="mobile-activity-card">
        <div class="mobile-activity-card__top">
          <div class="task-title">{{ activity.title }}</div>
          <div class="task-time">{{ activity.timeAgo }}</div>
        </div>
        <div class="mobile-activity-card__chips">
          <v-chip size="x-small" variant="tonal" :color="getTypeColor(activity.type)">
            {{ activity.type }}
          </v-chip>
          <v-chip size="x-small" variant="tonal" :color="getStatusColor(activity.status)">
            {{ translateStatus(activity.status) }}
          </v-chip>
          <v-chip size="x-small" variant="tonal" :color="getPriorityColor(activity.priority)">
            {{ translatePriority(activity.priority) }}
          </v-chip>
        </div>
      </article>
    </div>
  </section>
</template>

<script setup>
import { useI18n } from 'vue-i18n'
import { useResponsive } from '@/composables'
import { APP_ICONS, ROUTES } from '@/constants'
import VIcon from '@/views/components/VIcon/VIcon.vue'
import VNoData from '@/views/components/VNoData/VNoData.vue'

defineProps({
  recentActivities: {
    type: Array,
    default: () => [],
  },
  getTypeColor: {
    type: Function,
    required: true,
  },
  getStatusColor: {
    type: Function,
    required: true,
  },
  getPriorityColor: {
    type: Function,
    required: true,
  },
})

const { t, te } = useI18n()
const { isMobile } = useResponsive()

const translateStatus = (status) => {
  const key = `dashboard.recentActivities.statuses.${status}`
  return te(key) ? t(key) : status
}

const translatePriority = (priority) => {
  const key = `dashboard.recentActivities.priorities.${priority}`
  return te(key) ? t(key) : priority
}
</script>

<style scoped>
.recent-activities-section {
  background: var(--color-surface);
  border-radius: var(--radius-lg, 1.1429rem);
  padding: var(--card-pad, 1.4286rem);
  border: 0.0714rem solid var(--color-slate-200);
  box-shadow: var(--shadow-xs);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.7143rem;
  margin-bottom: 1.1429rem;
}

.section-title-group {
  display: flex;
  align-items: center;
  gap: 0.5714rem;
}

.section-icon {
  width: 2.1429rem;
  height: 2.1429rem;
  border-radius: var(--radius-sm, 0.5714rem);
  background: var(--color-accent-50);
  color: var(--color-accent-600);
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.section-header h3 {
  font-size: var(--fs-lg, 1.1429rem);
  font-weight: 700;
  color: var(--color-slate-900);
  margin: 0;
}

.view-all-link {
  display: inline-flex;
  align-items: center;
  gap: 0.2143rem;
  color: var(--color-primary-600);
  text-decoration: none;
  font-size: 0.9286rem;
  font-weight: 600;
  padding: 0.3571rem 0.6429rem;
  border-radius: var(--radius-sm, 0.5714rem);
  transition: background-color 0.18s ease;
  white-space: nowrap;
}

.view-all-link:hover {
  background: var(--color-primary-50);
}

.activities-table {
  border: 0.0714rem solid var(--color-slate-200);
  border-radius: var(--radius-md, 0.8571rem);
  overflow: hidden;
}

.table-header {
  display: grid;
  grid-template-columns: minmax(0, 2.4fr) repeat(3, minmax(0, 1fr));
  gap: 1rem;
  padding: 0.8571rem 1.1429rem;
  background: var(--color-slate-50);
  border-bottom: 0.0714rem solid var(--color-slate-200);
  font-size: 0.7857rem;
  font-weight: 700;
  color: var(--color-slate-500);
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.table-body {
  display: flex;
  flex-direction: column;
}

.activity-row {
  display: grid;
  grid-template-columns: minmax(0, 2.4fr) repeat(3, minmax(0, 1fr));
  gap: 1rem;
  align-items: center;
  padding: 0.9286rem 1.1429rem;
  border-bottom: 0.0714rem solid var(--color-slate-100);
  transition: background-color 0.18s ease;
}

.activity-row:hover {
  background: var(--color-slate-50);
}

.activity-row:last-child {
  border-bottom: none;
}

.activity-task {
  display: flex;
  flex-direction: column;
  gap: 0.2143rem;
  min-width: 0;
}

.activity-cell {
  min-width: 0;
}

.task-title {
  font-size: 0.9643rem;
  font-weight: 600;
  color: var(--color-slate-900);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.task-time {
  font-size: 0.8214rem;
  color: var(--color-slate-500);
}

.mobile-activity-list {
  display: flex;
  flex-direction: column;
  gap: 0.6429rem;
}

.mobile-activity-card {
  padding: 0.8571rem;
  border-radius: var(--radius-md, 0.8571rem);
  background: var(--color-slate-50);
  border: 0.0714rem solid var(--color-slate-200);
  display: flex;
  flex-direction: column;
  gap: 0.6429rem;
}

.mobile-activity-card__top {
  display: flex;
  flex-direction: column;
  gap: 0.2143rem;
  min-width: 0;
}

.mobile-activity-card__top .task-title {
  white-space: normal;
  word-break: break-word;
  line-height: 1.35;
}

.mobile-activity-card__chips {
  display: flex;
  flex-wrap: wrap;
  gap: 0.3571rem;
}
</style>
