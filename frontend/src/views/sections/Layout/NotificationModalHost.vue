<script setup>
import { computed } from 'vue'

import { NotificationModalType } from '@/modules/Notification/constants/notificationModal'
import { useNotificationStore } from '@/stores'

import NotificationAnnouncementModal from './NotificationAnnouncementModal.vue'
import NotificationEventModal from './NotificationEventModal.vue'
import NotificationRespondModal from './NotificationRespondModal.vue'

const store = useNotificationStore()

const modalMap = {
  [NotificationModalType.ANNOUNCEMENT]: NotificationAnnouncementModal,
  [NotificationModalType.EVENT]: NotificationEventModal,
  [NotificationModalType.RESPOND]: NotificationRespondModal,
}

const currentModal = computed(() => modalMap[store.modal.type] || null)
</script>

<template>
  <component
    :is="currentModal"
    v-if="currentModal"
    :visible="store.modal.visible"
    :payload="store.modal.notification"
    @close="store.closeModal()"
  />
</template>
