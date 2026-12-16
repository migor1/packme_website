"""Add personal master_lists, master_list_items, trip source link, and preset_key

Revision ID: 0002_master_lists
Revises: 0001_initial_schema
Create Date: 2026-12-16
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0002_master_lists"
down_revision: Union[str, None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    json_type = sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), "postgresql")

    op.create_table(
        "master_lists",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("description", sa.Text(), nullable=False, server_default=""),
        sa.Column("activity_tag", sa.String(length=40), nullable=False, server_default="custom"),
        sa.Column("profile_tags", json_type, nullable=False, server_default="{}"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_master_lists_user_id", "master_lists", ["user_id"], unique=False)

    op.create_table(
        "master_list_items",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("master_list_id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("original_order", sa.Integer(), nullable=True),
        sa.Column("preset_key", sa.String(length=80), nullable=True),
        sa.Column("text", sa.String(length=300), nullable=False),
        sa.Column("category", sa.String(length=32), nullable=False, server_default="flight"),
        sa.Column("note", sa.Text(), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["master_list_id"], ["master_lists.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_master_list_items_master_list_id", "master_list_items", ["master_list_id"], unique=False)
    op.create_index("ix_master_list_items_user_id", "master_list_items", ["user_id"], unique=False)

    op.add_column("trips", sa.Column("source_master_list_id", sa.Uuid(), nullable=True))
    op.create_index("ix_trips_source_master_list_id", "trips", ["source_master_list_id"], unique=False)
    op.create_foreign_key(
        "fk_trips_source_master_list_id",
        "trips",
        "master_lists",
        ["source_master_list_id"],
        ["id"],
        ondelete="SET NULL",
    )

    op.add_column("checklist_items", sa.Column("preset_key", sa.String(length=80), nullable=True))


def downgrade() -> None:
    op.drop_column("checklist_items", "preset_key")
    op.drop_constraint("fk_trips_source_master_list_id", "trips", type_="foreignkey")
    op.drop_index("ix_trips_source_master_list_id", table_name="trips")
    op.drop_column("trips", "source_master_list_id")

    op.drop_index("ix_master_list_items_user_id", table_name="master_list_items")
    op.drop_index("ix_master_list_items_master_list_id", table_name="master_list_items")
    op.drop_table("master_list_items")

    op.drop_index("ix_master_lists_user_id", table_name="master_lists")
    op.drop_table("master_lists")
