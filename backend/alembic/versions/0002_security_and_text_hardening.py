"""Security hardening, LONGTEXT extraction, scheduler/trash indexes, and non-null template variables

Revision ID: 0002_security_and_text_hardening
Revises: 0001_initial_schema
Create Date: 2026-12-09
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import mysql

revision: str = "0002_security_and_text_hardening"
down_revision: Union[str, None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("token_version", sa.Integer(), nullable=False, server_default="1"),
    )
    op.add_column(
        "documents",
        sa.Column("extracted_char_count", sa.Integer(), nullable=False, server_default="0"),
    )
    dialect_name = op.get_bind().dialect.name
    if dialect_name == "mysql":
        op.execute(
            sa.text(
                "UPDATE documents SET extracted_char_count = CHAR_LENGTH(extracted_text) "
                "WHERE extracted_text IS NOT NULL"
            )
        )
        op.alter_column(
            "documents",
            "extracted_text",
            existing_type=sa.Text(),
            type_=sa.Text().with_variant(mysql.LONGTEXT(), "mysql"),
            existing_nullable=True,
        )
    else:
        op.execute(
            sa.text(
                "UPDATE documents SET extracted_char_count = LENGTH(extracted_text) "
                "WHERE extracted_text IS NOT NULL"
            )
        )

    op.execute(sa.text("UPDATE templates SET variables = '[]' WHERE variables IS NULL"))
    if dialect_name == "sqlite":
        with op.batch_alter_table("templates") as batch_op:
            batch_op.alter_column("variables", existing_type=sa.JSON(), nullable=False)
    else:
        op.alter_column(
            "templates",
            "variables",
            existing_type=sa.JSON(),
            nullable=False,
        )

    op.create_index("ix_events_reminded_start", "events", ["reminded", "start_time"])
    op.create_index(
        "ix_notifications_type_general_scheduled",
        "notifications",
        ["notification_type", "general_status", "scheduled_at"],
    )
    op.create_index("ix_folders_deleted_at", "folders", ["deleted_at"])
    op.create_index("ix_documents_deleted_at", "documents", ["deleted_at"])


def downgrade() -> None:
    op.drop_index("ix_documents_deleted_at", table_name="documents")
    op.drop_index("ix_folders_deleted_at", table_name="folders")
    op.drop_index("ix_notifications_type_general_scheduled", table_name="notifications")
    op.drop_index("ix_events_reminded_start", table_name="events")

    dialect_name = op.get_bind().dialect.name
    if dialect_name == "sqlite":
        with op.batch_alter_table("templates") as batch_op:
            batch_op.alter_column("variables", existing_type=sa.JSON(), nullable=True)
    else:
        op.alter_column(
            "templates",
            "variables",
            existing_type=sa.JSON(),
            nullable=True,
        )

    if dialect_name == "mysql":
        op.alter_column(
            "documents",
            "extracted_text",
            existing_type=sa.Text().with_variant(mysql.LONGTEXT(), "mysql"),
            type_=sa.Text(),
            existing_nullable=True,
        )
    op.drop_column("documents", "extracted_char_count")
    op.drop_column("users", "token_version")
