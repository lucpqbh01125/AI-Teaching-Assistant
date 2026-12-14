import { computed, ref } from 'vue'
import { translate } from '@/plugins/i18n'
import ConfirmService from '@/services/confirm.service'

/**
 * Shared dirty-form snapshot guard for modal/drawer editors.
 * Tracks serialized initial form state and prompts confirmation before discarding unsaved edits.
 */
function serializeSnapshot(value) {
  try {
    return JSON.stringify(value) ?? ''
  } catch {
    return ''
  }
}

export function useDirtyGuard(getSnapshot, isOpenRef, isBusyRef) {
  const initialSnapshot = ref('')

  function captureSnapshot() {
    initialSnapshot.value = serializeSnapshot(getSnapshot())
  }

  function resetSnapshot() {
    initialSnapshot.value = ''
  }

  const isDirty = computed(() => {
    if (!isOpenRef.value || !initialSnapshot.value) return false
    return serializeSnapshot(getSnapshot()) !== initialSnapshot.value
  })

  async function confirmDiscardIfDirty() {
    if (isBusyRef?.value) return false
    if (!isDirty.value) return true
    return ConfirmService.warning({
      title: translate('common.unsavedTitle'),
      message: translate('common.unsavedMessage'),
      confirmText: translate('common.discardChanges'),
      cancelText: translate('common.cancel'),
    })
  }

  return {
    isDirty,
    captureSnapshot,
    resetSnapshot,
    confirmDiscardIfDirty,
  }
}
