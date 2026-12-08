import { DOCUMENT_STATUS } from '@/constants'
import { formatFileSize, getFileType } from '@/utils/file'

/**
 * Extensible badge strategy registry (OCP — add new file types without editing components).
 */
export const FILE_TYPE_BADGE_MAP = Object.freeze({
  FOLDER: 'badge--folder',
  PDF: 'badge--pdf',
  DOCX: 'badge--docx',
  PPTX: 'badge--pptx',
  DEFAULT: 'badge--default',
})

export function resolveItemBadgeClass(item) {
  if (item?.isFolder || item?.type === 'folder') {
    return FILE_TYPE_BADGE_MAP.FOLDER
  }
  const fileType = getFileType(item?.displayName || item?.name || item?.file_type)
  return FILE_TYPE_BADGE_MAP[fileType] || FILE_TYPE_BADGE_MAP.DEFAULT
}

export function mapFolderItem(folder) {
  const totalSize = Number(folder?.total_size ?? 0)
  const formattedSize = folder?.total_size_formatted || formatFileSize(totalSize)
  return {
    id: folder.id,
    name: folder.name,
    displayName: folder.name,
    displaySize: formattedSize,
    isFolder: true,
    document_count: folder.document_count ?? 0,
    subfolder_count: folder.subfolder_count ?? 0,
    total_size: totalSize,
    total_size_formatted: formattedSize,
    created_at: folder.created_at,
  }
}

export function mapDocumentItem(doc, { fromFolderContents = false } = {}) {
  const name = fromFolderContents ? doc.name : doc.original_name || doc.filename
  const fileSize = Number(fromFolderContents ? doc.size ?? 0 : doc.file_size ?? 0)
  return {
    ...doc,
    filename: name,
    original_name: name,
    displayName: name,
    displaySize: doc.size_formatted || formatFileSize(fileSize),
    isFolder: false,
    file_size: fileSize,
    status: doc.status || DOCUMENT_STATUS.UPLOADED,
  }
}

export function mapDocumentToGridItem(doc) {
  return {
    ...doc,
    name: doc.displayName || doc.original_name || doc.filename,
    type: 'file',
    isFolder: false,
  }
}

export function mapFolderToGridItem(folder) {
  return {
    id: folder.id,
    name: folder.name,
    displayName: folder.name,
    displaySize: folder.displaySize || folder.total_size_formatted || formatFileSize(folder.total_size || 0),
    size: folder.total_size || 0,
    file_size: folder.total_size || 0,
    total_size: folder.total_size || 0,
    total_size_formatted: folder.total_size_formatted,
    created_at: folder.created_at || null,
    type: 'folder',
    isFolder: true,
  }
}
