import { onBeforeUnmount, ref } from 'vue'
import { DocumentApi, FolderApi } from '@/api'
import { APP_DOM_EVENTS } from '@/constants'
import { translate } from '@/plugins/i18n'
import ConfirmService from '@/services/confirm.service'
import ToastService from '@/services/toast.service'
import { extractApiErrorMessage, isCanceledError } from '@/utils/error'
import { logger } from '@/utils/logger'
import { toFormData } from '@/utils/payload'
import { validateClientUploadFile } from './useDocumentActions'

/**
 * Single-responsibility composable for folder lifecycle actions
 * (create, upload-into-folder, and soft-delete with confirmation).
 */
export function useFolderActions({
  foldersList,
  selectedFolderId,
  processing,
  processingItemKeys,
  folderFileInput,
  refreshCurrentFolder,
}) {
  const targetFolderId = ref(null)
  const newFolderName = ref('')
  const newFolderDescription = ref('')
  const newFolderFile = ref(null)
  let folderUploadController = null
  let isUnmounted = false

  const markFolderBusy = (id, busy) => {
    if (!processingItemKeys || id === undefined || id === null) return
    const key = `folder:${id}`
    const next = new Set(processingItemKeys.value)
    if (busy) {
      next.add(key)
    } else {
      next.delete(key)
    }
    processingItemKeys.value = next
  }

  const isFolderBusy = (id) => Boolean(processingItemKeys?.value?.has(`folder:${id}`))

  onBeforeUnmount(() => {
    isUnmounted = true
    folderUploadController?.abort()
    folderUploadController = null
  })

  const resetNewFolderForm = () => {
    newFolderName.value = ''
    newFolderDescription.value = ''
    newFolderFile.value = null
  }

  const createFolder = async () => {
    if (processing.value) return false
    const trimmedName = String(newFolderName.value ?? '').trim()
    if (!trimmedName) {
      ToastService.error(translate('documents.messages.enterFolderName'))
      return false
    }
    if (newFolderFile.value instanceof File) {
      const fileError = validateClientUploadFile(newFolderFile.value)
      if (fileError) {
        ToastService.error(fileError)
        return false
      }
    }

    processing.value = true
    try {
      const res = await FolderApi.create(
        {
          name: trimmedName,
          description: String(newFolderDescription.value ?? '').trim(),
          parent_id: null,
        },
        { silentError: true },
      )
      if (isUnmounted) return false
      const createdFolderId = res?.folder?.id

      if (newFolderFile.value instanceof File && createdFolderId) {
        folderUploadController?.abort()
        folderUploadController = new AbortController()
        try {
          await DocumentApi.upload(
            toFormData({ file: newFolderFile.value }),
            { folder_id: createdFolderId },
            { signal: folderUploadController.signal, silentError: true },
          )
          if (isUnmounted) return false
          ToastService.success(translate('documents.messages.folderAndFileCreated'))
        } catch (uploadError) {
          if (!isCanceledError(uploadError) && !isUnmounted) {
            logger.error('useFolderActions', 'Failed to upload initial file to folder', uploadError)
            ToastService.warn(
              translate('documents.messages.folderCreatedUploadFailed', {
                reason: extractApiErrorMessage(
                  uploadError,
                  translate('documents.messages.uploadErrorFallback'),
                ),
              }),
            )
          }
        }
      } else if (!isUnmounted) {
        ToastService.success(translate('documents.messages.folderCreated'))
      }

      if (isUnmounted) return false
      resetNewFolderForm()
      await refreshCurrentFolder()
      return true
    } catch (error) {
      if (!isCanceledError(error) && !isUnmounted) {
        logger.error('useFolderActions', 'Failed to create folder', error)
        ToastService.error(
          extractApiErrorMessage(error, translate('documents.messages.folderCreateFailed')),
        )
      }
      return false
    } finally {
      if (!isUnmounted) {
        processing.value = false
      }
    }
  }

  const deleteFolder = async (folder) => {
    if (!folder?.id || isFolderBusy(folder.id)) return
    const confirmed = await ConfirmService.danger({
      title: translate('documents.confirm.deleteFolderTitle'),
      message: translate('documents.confirm.deleteFolderMessage', {
        name: folder.displayName || folder.name || translate('common.unknownFolder'),
      }),
      confirmText: translate('common.delete'),
      cancelText: translate('common.cancel'),
    })
    if (!confirmed || isUnmounted) return

    markFolderBusy(folder.id, true)
    try {
      await FolderApi.delete(folder.id, { hard_delete: false }, { silentError: true })
      if (isUnmounted) return
      foldersList.value = foldersList.value.filter((f) => String(f.id) !== String(folder.id))
      if (String(selectedFolderId.value ?? '') === String(folder.id)) {
        selectedFolderId.value = null
      }
      ToastService.success(translate('documents.messages.folderMovedToTrash'))
      window.dispatchEvent(
        new CustomEvent(APP_DOM_EVENTS.DOCUMENT_DELETED, {
          detail: { id: folder.id, type: 'folder', name: folder.name },
        }),
      )
      await refreshCurrentFolder()
    } catch (error) {
      if (!isCanceledError(error) && !isUnmounted) {
        logger.error('useFolderActions', 'Failed to delete folder', error)
        ToastService.error(
          extractApiErrorMessage(error, translate('documents.messages.folderDeleteFailed')),
        )
      }
    } finally {
      markFolderBusy(folder.id, false)
    }
  }

  const triggerFolderFileUpload = (folder) => {
    if (!folder?.id || isFolderBusy(folder.id)) return
    targetFolderId.value = folder.id
    folderFileInput.value?.click()
  }

  const handleFolderUpload = async (event) => {
    const file = event?.target?.files?.[0]
    if (!file || !targetFolderId.value || processing.value) return

    const fileError = validateClientUploadFile(file)
    if (fileError) {
      ToastService.error(fileError)
      if (folderFileInput.value) {
        folderFileInput.value.value = ''
      }
      targetFolderId.value = null
      return
    }

    folderUploadController?.abort()
    folderUploadController = new AbortController()
    const folderId = targetFolderId.value
    processing.value = true
    markFolderBusy(folderId, true)
    try {
      await DocumentApi.upload(
        toFormData({ file }),
        { folder_id: folderId },
        { signal: folderUploadController.signal, silentError: true },
      )
      if (isUnmounted || folderUploadController.signal.aborted) return
      ToastService.success(translate('documents.messages.folderUploadSuccess'))
      await refreshCurrentFolder()
    } catch (error) {
      if (!isCanceledError(error) && !isUnmounted) {
        logger.error('useFolderActions', 'Folder file upload failed', error)
        ToastService.error(
          extractApiErrorMessage(error, translate('documents.messages.folderUploadFailed')),
        )
      }
    } finally {
      targetFolderId.value = null
      if (folderFileInput.value) {
        folderFileInput.value.value = ''
      }
      markFolderBusy(folderId, false)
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
    resetNewFolderForm,
    createFolder,
    deleteFolder,
    triggerFolderFileUpload,
    handleFolderUpload,
    onFolderFileChange,
  }
}
