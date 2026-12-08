import { ref } from 'vue'
import { DocumentApi, FolderApi } from '@/api'
import { translate } from '@/plugins/i18n'
import ConfirmService from '@/services/confirm.service'
import ToastService from '@/services/toast.service'
import { extractApiErrorMessage } from '@/utils/error'
import { logger } from '@/utils/logger'
import { toFormData } from '@/utils/payload'

/**
 * Single-responsibility composable for folder lifecycle actions
 * (create, upload-into-folder, and soft-delete with confirmation).
 */
export function useFolderActions({
  foldersList,
  selectedFolderId,
  processing,
  folderFileInput,
  refreshCurrentFolder,
}) {
  const targetFolderId = ref(null)
  const newFolderName = ref('')
  const newFolderDescription = ref('')
  const newFolderFile = ref(null)

  const createFolder = async () => {
    const trimmedName = newFolderName.value.trim()
    if (!trimmedName) {
      ToastService.error(translate('documents.messages.enterFolderName'))
      return false
    }

    processing.value = true
    try {
      const res = await FolderApi.create(
        {
          name: trimmedName,
          description: newFolderDescription.value.trim(),
          parent_id: null,
        },
        { silentError: true }
      )
      const createdFolderId = res?.folder?.id

      if (newFolderFile.value instanceof File && createdFolderId) {
        try {
          await DocumentApi.upload(
            toFormData({ file: newFolderFile.value }),
            { folder_id: createdFolderId },
            { silentError: true }
          )
          ToastService.success(translate('documents.messages.folderAndFileCreated'))
        } catch (uploadError) {
          logger.error('useFolderActions', 'Failed to upload initial file to folder', uploadError)
          ToastService.warn(
            translate('documents.messages.folderCreatedUploadFailed', {
              reason: extractApiErrorMessage(
                uploadError,
                translate('documents.messages.uploadErrorFallback')
              ),
            })
          )
        }
      } else {
        ToastService.success(translate('documents.messages.folderCreated'))
      }

      newFolderName.value = ''
      newFolderDescription.value = ''
      newFolderFile.value = null
      await refreshCurrentFolder()
      return true
    } catch (error) {
      logger.error('useFolderActions', 'Failed to create folder', error)
      ToastService.error(
        extractApiErrorMessage(error, translate('documents.messages.folderCreateFailed'))
      )
      return false
    } finally {
      processing.value = false
    }
  }

  const deleteFolder = async (folder) => {
    if (!folder?.id) return
    const confirmed = await ConfirmService.danger({
      title: translate('documents.confirm.deleteFolderTitle'),
      message: translate('documents.confirm.deleteFolderMessage', {
        name: folder.displayName || folder.name || translate('common.unknownFolder'),
      }),
      confirmText: translate('common.delete'),
      cancelText: translate('common.cancel'),
    })
    if (!confirmed) return

    processing.value = true
    try {
      await FolderApi.delete(folder.id, { hard_delete: false }, { silentError: true })
      foldersList.value = foldersList.value.filter((f) => f.id !== folder.id)
      if (selectedFolderId.value === folder.id) {
        selectedFolderId.value = null
      }
      ToastService.success(translate('documents.messages.folderMovedToTrash'))
      await refreshCurrentFolder()
    } catch (error) {
      logger.error('useFolderActions', 'Failed to delete folder', error)
      ToastService.error(
        extractApiErrorMessage(error, translate('documents.messages.folderDeleteFailed'))
      )
    } finally {
      processing.value = false
    }
  }

  const triggerFolderFileUpload = (folder) => {
    if (!folder?.id) return
    targetFolderId.value = folder.id
    folderFileInput.value?.click()
  }

  const handleFolderUpload = async (event) => {
    const file = event?.target?.files?.[0]
    if (!file || !targetFolderId.value) return

    processing.value = true
    try {
      await DocumentApi.upload(
        toFormData({ file }),
        { folder_id: targetFolderId.value },
        { silentError: true }
      )
      ToastService.success(translate('documents.messages.folderUploadSuccess'))
      await refreshCurrentFolder()
    } catch (error) {
      logger.error('useFolderActions', 'Folder file upload failed', error)
      ToastService.error(
        extractApiErrorMessage(error, translate('documents.messages.folderUploadFailed'))
      )
    } finally {
      targetFolderId.value = null
      if (folderFileInput.value) {
        folderFileInput.value.value = ''
      }
      processing.value = false
    }
  }

  const onFolderFileChange = (event) => {
    const file = event?.target?.files?.[0]
    newFolderFile.value = file || null
  }

  return {
    newFolderName,
    newFolderDescription,
    newFolderFile,
    createFolder,
    deleteFolder,
    triggerFolderFileUpload,
    handleFolderUpload,
    onFolderFileChange,
  }
}
