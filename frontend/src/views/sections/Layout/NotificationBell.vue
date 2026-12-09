<template>
  <v-menu v-model="menu" location="bottom end" :offset="8" :close-on-content-click="false">
    <template #activator="{ props }">
      <v-btn
        icon
        variant="text"
        density="compact"
        class="notif-bell-btn"
        :title="t('notifications.title')"
        :aria-label="t('notifications.title')"
        v-bind="props"
        :disabled="loading"
      >
        <v-badge
          :content="badgeContent"
          :model-value="unreadCount > 0"
          color="error"
          location="top end"
          class="notif-bell-badge"
        >
          <VIcon
            :icon="loading ? APP_ICONS.LOADING : APP_ICONS.BELL"
            :spin="loading"
            size="1.4286rem"
          />
        </v-badge>
      </v-btn>
    </template>

    <v-card class="notif-menu-card">
      <v-card-title class="d-flex align-center ga-2">
        <span>{{ t('notifications.title') }}</span>
        <v-spacer />
        <v-btn
          v-if="unreadCount > 0"
          variant="text"
          size="x-small"
          color="primary"
          :loading="isMarkingAll"
          :disabled="isMarkingAll"
          @click="handleMarkAllRead"
        >
          {{ t('notifications.markAllRead') }}
        </v-btn>
        <v-chip v-if="unreadCount > 0" size="x-small" color="primary" variant="tonal">
          {{ t('notifications.unreadCount', { count: unreadCount }) }}
        </v-chip>
      </v-card-title>

      <v-card-text class="notif-menu-body">
        <v-progress-linear v-if="loading" indeterminate color="primary" class="mb-2" />

        <VNoData
          v-else-if="error && notifications.length === 0"
          variant="notifications"
          compact
          :title="t('errors.unexpected')"
          :action-label="t('common.retry')"
          :action-icon="APP_ICONS.REFRESH"
          @action="loadNotifications"
        />

        <div v-else-if="notifications.length">
          <div v-if="error" class="notif-inline-error">
            <span>{{ t('errors.loadFailed') }}</span>
            <v-btn variant="text" size="x-small" color="primary" @click="loadNotifications">
              {{ t('common.retry') }}
            </v-btn>
          </div>
          <div
            v-for="(n, index) in notifications"
            :key="n.id"
            role="button"
            tabindex="0"
            class="notification-item"
            :class="{ updating: updatingIds.has(String(n.id)) }"
            :style="{ marginBottom: index === notifications.length - 1 ? '0' : '0.5714rem' }"
            @click="onSelectNotification(n)"
            @keydown.enter.prevent="onSelectNotification(n)"
            @keydown.space.prevent="onSelectNotification(n)"
          >
            <div class="notification-avatar-wrapper">
              <div
                class="notification-avatar"
                :style="{ backgroundColor: getNotificationColor(n.type, n.status) }"
              >
                <VIcon
                  :icon="getNotificationIcon(n.type)"
                  size="1.1429rem"
                  :color="BASE_COLORS.white"
                />
              </div>
              <div v-if="isNotificationUnread(n)" class="unread-indicator" />
            </div>

            <div class="notification-content">
              <div class="notification-header">
                <span
                  class="notification-title"
                  :class="{ 'read-title': !isNotificationUnread(n) }"
                >
                  {{ n.title }}
                </span>
                <span class="notification-time">{{ formatTimeAgo(n.created_at, nowTick) }}</span>
              </div>
              <div class="notification-message">{{ n.message }}</div>
            </div>
          </div>

          <div v-if="hasMore" class="view-all-container">
            <v-btn
              variant="text"
              size="small"
              class="view-all-btn"
              :loading="isLoadingMore"
              @click="loadMore"
            >
              {{ t('notifications.loadMore') }}
            </v-btn>
          </div>
        </div>

        <VNoData v-else variant="notifications" compact />
      </v-card-text>
    </v-card>
  </v-menu>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useNowTick } from '@/composables'
import { APP_ICONS, BASE_COLORS } from '@/constants'
import { useNotifications } from '@/modules/Notification'
import { useNotificationStore } from '@/stores'
import {
  getNotificationColor,
  getNotificationIcon,
} from '@/modules/Notification/constants/notificationMeta'
import VIcon from '@/views/components/VIcon/VIcon.vue'
import VNoData from '@/views/components/VNoData/VNoData.vue'

const { t } = useI18n()
const { nowTick } = useNowTick()
const notificationStore = useNotificationStore()
const menu = ref(false)

const handleMarkAllRead = () => notificationStore.markAllAsRead()

const {
  notifications,
  unreadCount,
  loading,
  isLoadingMore,
  isMarkingAll,
  hasMore,
  error,
  updatingIds,
  isNotificationUnread,
  loadNotifications,
  loadMore,
  handleClick,
  formatTimeAgo,
} = useNotifications()

const badgeContent = computed(() => (unreadCount.value > 99 ? '99+' : unreadCount.value))

watch(menu, (isOpen) => {
  if (isOpen) {
    loadNotifications()
  }
})

async function onSelectNotification(notification) {
  menu.value = false
  await handleClick(notification)
}
</script>

<style scoped>
.notif-bell-btn {
  min-width: 2.2857rem;
  height: 2.2857rem;
  padding: 0;
  background: transparent;
}

.notif-bell-badge {
  --v-badge-font-size: 0.7143rem;
  --v-badge-height: 1.1429rem;
  --v-badge-min-width: 1.1429rem;
}

.notif-menu-card {
  width: min(28.5714rem, calc(100vw - 1.7143rem));
  border-radius: var(--radius-lg, 1.1429rem) !important;
  border: 0.0714rem solid var(--color-slate-200) !important;
  box-shadow: var(--shadow-lg) !important;
  overflow: hidden;
}

.notif-menu-body {
  max-height: 37.1429rem;
  overflow-y: auto;
  padding: 0.7143rem 1rem 1rem;
}

.notification-item {
  display: flex;
  align-items: flex-start;
  gap: 0.8571rem;
  padding: 0.8571rem 0.9286rem;
  border-bottom: 0.0714rem solid var(--color-slate-100);
  border-radius: var(--radius-md, 0.7143rem);
  cursor: pointer;
  transition: background-color 0.18s ease;
  background-color: transparent;
}

.notification-item:hover {
  background-color: var(--color-slate-50);
}

.notification-item:focus-visible {
  outline: 2px solid var(--color-primary-500);
  outline-offset: -2px;
}

.notification-item.updating {
  opacity: 0.6;
  pointer-events: none;
}

.notification-avatar-wrapper {
  position: relative;
  flex-shrink: 0;
}

.notification-avatar {
  width: 2.2857rem;
  height: 2.2857rem;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.unread-indicator {
  position: absolute;
  top: -0.1429rem;
  right: -0.1429rem;
  width: 0.5714rem;
  height: 0.5714rem;
  background-color: var(--color-danger-500);
  border-radius: 50%;
  border: 0.1429rem solid var(--color-white);
}

.notification-content {
  flex: 1;
  min-width: 0;
}

.notification-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.1429rem;
}

.notification-title {
  font-weight: 600;
  font-size: 0.9643rem;
  color: var(--color-slate-900);
  line-height: 1.4;
  flex: 1;
  min-width: 0;
  overflow-wrap: anywhere;
  margin-right: 0.5714rem;
}

.notif-inline-error {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  padding: 0.5rem 0.75rem;
  margin-bottom: 0.625rem;
  border-radius: var(--radius-sm, 0.5rem);
  background: var(--color-danger-50, rgba(239, 68, 68, 0.08));
  color: var(--color-danger-600, #dc2626);
  font-size: 0.8125rem;
}

.read-title {
  color: var(--color-slate-500);
  font-weight: 500;
}

.notification-time {
  font-size: 0.8214rem;
  color: var(--color-slate-400);
  flex-shrink: 0;
  white-space: nowrap;
}

.notification-message {
  font-size: 0.8929rem;
  color: var(--color-slate-600);
  line-height: 1.5;
  overflow-wrap: anywhere;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.view-all-container {
  text-align: center;
  margin-top: 0.7143rem;
  padding-top: 0.7143rem;
  border-top: 0.0714rem solid var(--color-slate-200);
}

.view-all-btn {
  color: var(--color-primary-600) !important;
  font-size: 0.8929rem;
  text-transform: none;
  font-weight: 600;
}
</style>
