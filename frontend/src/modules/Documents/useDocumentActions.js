import { DocumentApi } from '@/api'
import { APP_DOM_EVENTS, DOCUMENT_UI_LIMITS } from '@/constants'
import { translate } from '@/plugins/i18n'
import ConfirmService from '@/services/confirm.service'
import ToastService from '@/services/toast.service'
import { extractApiErrorMessage, isCanceledError } from '@/utils/error'
import { logger } from '@/utils/logger'
import { toFormData } from '@/utils/payload'

/**
 * Single-responsibility composable for document file mutations
 * (upload, download, preview, and soft-delete with confirmation).
 */
export function useDocumentActions({
  documents,
  selectedFolderId,
  processing,
  fileInput,
  refreshCurrentFolder,
}) {
  const triggerFileInput = () => {
    fileInput.value?.click()
  }

  const uploadFile = async (file) => {
    if (!file) return

    processing.value = true
    try {
      const params = selectedFolderId.value ? { folder_id: selectedFolderId.value } : {}
      await DocumentApi.upload(toFormData({ file }), params, { silentError: true })
      ToastService.success(translate('documents.messages.uploadSuccess'))
      await refreshCurrentFolder()
    } catch (error) {
      if (!isCanceledError(error)) {
        logger.error('useDocumentActions', 'Upload failed', error)
        ToastService.error(extractApiErrorMessage(error, translate('documents.messages.uploadFailed')))
      }
    } finally {
      if (fileInput.value) {
        fileInput.value.value = ''
      }
      processing.value = false
    }
  }

  const handleFileSelect = async (event) => {
    const file = event?.target?.files?.[0]
    await uploadFile(file)
  }

  const handleDownload = async (doc) => {
    if (!doc?.id) return
    processing.value = true
    let blobUrl = null
    try {
      const res = await DocumentApi.download(doc.id, { silentError: true })
      if (!res?.data) {
        throw new Error('Empty document response')
      }
      blobUrl = window.URL.createObjectURL(new Blob([res.data]))
      const link = document.createElement('a')
      link.href = blobUrl
      link.setAttribute('download', doc.displayName || doc.original_name || doc.filename || 'document')
      document.body.appendChild(link)
      link.click()
      link.remove()
      const urlToRevoke = blobUrl
      blobUrl = null
      setTimeout(() => window.URL.revokeObjectURL(urlToRevoke), 1000)
    } catch (error) {
      if (!isCanceledError(error)) {
        logger.error('useDocumentActions', 'Download failed', error)
        ToastService.error(
          extractApiErrorMessage(error, translate('documents.messages.downloadFailed'))
        )
      }
    } finally {
      if (blobUrl) {
        window.URL.revokeObjectURL(blobUrl)
      }
      processing.value = false
    }
  }

  const handleView = async (doc) => {
    if (!doc?.id) return
    processing.value = true
    let blobUrl = null
    try {
      const res = await DocumentApi.download(doc.id, { silentError: true })
      if (!res?.data) {
        throw new Error('Empty document response')
      }
      const contentType =
        res.headers?.['content-type'] || doc.file_type || 'application/octet-stream'
      const blob = new Blob([res.data], { type: contentType })
      blobUrl = window.URL.createObjectURL(blob)
      const openedTab = window.open(blobUrl, '_blank', 'noopener,noreferrer')
      if (!openedTab) {
        window.URL.revokeObjectURL(blobUrl)
        blobUrl = null
      } else {
        const urlToRevoke = blobUrl
        blobUrl = null
        setTimeout(
          () => window.URL.revokeObjectURL(urlToRevoke),
          DOCUMENT_UI_LIMITS.PREVIEW_REVOKE_DELAY_MS
        )
      }
    } catch (error) {
      if (!isCanceledError(error)) {
        logger.error('useDocumentActions', 'Preview failed', error)
        ToastService.error(
          extractApiErrorMessage(error, translate('documents.messages.previewFailed'))
        )
      }
    } finally {
      if (blobUrl) {
        window.URL.revokeObjectURL(blobUrl)
      }
      processing.value = false
    }
  }

  const handleDelete = async (doc) => {
    if (!doc?.id) return
    const confirmed = await ConfirmService.danger({
      title: translate('documents.confirm.deleteFileTitle'),
      message: translate('documents.confirm.deleteFileMessage', {
        name: doc.displayName || doc.original_name || doc.name || translate('common.untitled'),
      }),
      confirmText: translate('common.delete'),
      cancelText: translate('common.cancel'),
    })
    if (!confirmed) return

    processing.value = true
    try {
      await DocumentApi.delete(doc.id, { hard_delete: false }, { silentError: true })
      documents.value = documents.value.filter((d) => d.id !== doc.id)
      ToastService.success(translate('documents.messages.movedToTrash'))
      window.dispatchEvent(
        new CustomEvent(APP_DOM_EVENTS.DOCUMENT_DELETED, {
          detail: { id: doc.id, name: doc.original_name },
        })
      )
      await refreshCurrentFolder()
    } catch (error) {
      if (!isCanceledError(error)) {
        logger.error('useDocumentActions', 'Delete failed', error)
        ToastService.error(
          extractApiErrorMessage(error, translate('documents.messages.deleteFailed'))
        )
      }
    } finally {
      processing.value = false
    }
  }

  const handleProcess = async (doc) => {
    if (!doc?.id) return
    processing.value = true
    try {
      const res = await DocumentApi.process(doc.id, { silentError: true })
      if (res?.status === 'failed') {
        ToastService.error(res?.message || translate('documents.messages.processFailed'))
      } else {
        ToastService.success(translate('documents.messages.processSuccess'))
      }
      await refreshCurrentFolder()
    } catch (error) {
      if (!isCanceledError(error)) {
        logger.error('useDocumentActions', 'Process failed', error)
        ToastService.error(
          extractApiErrorMessage(error, translate('documents.messages.processFailed'))
        )
      }
    } finally {
      processing.value = false
    }
  }

  return {
    triggerFileInput,
    uploadFile,
    handleFileSelect,
    handleDownload,
    handleView,
    handleDelete,
    handleProcess,
  }
}
