import { TRASH_ITEM_TYPE } from '@/constants'
import { formatFileSize } from '@/utils/file'

/**
 * Normalizes deleted documents and folders into a uniform LSP contract
 * (`displayName`, `displaySize`, `isFolder`, `_key`).
 */
export function normalizeTrashItem(item, itemType) {
  const isFolder = itemType === TRASH_ITEM_TYPE.FOLDER
  const displayName = isFolder ? item.name : item.original_name

  return {
    ...item,
    type: itemType,
    isFolder,
    displayName: displayName || '',
    displaySize: isFolder ? '—' : formatFileSize(item.file_size),
    _key: `${itemType}-${item.id}`,
  }
}
