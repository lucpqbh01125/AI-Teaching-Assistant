"""Document ORM model and status enum with extracted text support for AI RAG."""

import enum

from sqlalchemy import Column, ForeignKey, Index, Integer, String, Text
from sqlalchemy.dialects.mysql import LONGTEXT
from sqlalchemy.orm import deferred, relationship

from database.session import Base
from models.mixins import SoftDeleteMixin, TimestampMixin


class DocumentStatus(str, enum.Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"
    DELETED = "deleted"


class Document(TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "documents"
    __table_args__ = (
        Index("ix_documents_owner_deleted_folder", "owner_id", "is_deleted", "folder_id"),
    )

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    original_name = Column(String(255), nullable=False)
    file_path = Column(String(512), nullable=False)
    file_size = Column(Integer, nullable=False)
    file_type = Column(String(100), nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    status = Column(String(20), default=DocumentStatus.UPLOADED.value, nullable=False)
    folder_id = Column(Integer, ForeignKey("folders.id"), nullable=True, index=True)
    extracted_text = deferred(Column(Text().with_variant(LONGTEXT(), "mysql"), nullable=True))
    extracted_char_count = Column(Integer, default=0, nullable=False)
    processing_error = Column(String(512), nullable=True)

    owner = relationship("User", back_populates="documents")
    folder = relationship("Folder", back_populates="documents")
