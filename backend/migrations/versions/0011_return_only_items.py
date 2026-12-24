"""Add is_return_only flag to checklist_items for Bought-on-trip Checkout Sweep items

Revision ID: 0011_return_only_items
Revises: 0010_feedback
Create Date: 2026-12-24
"""

from alembic import op
import sqlalchemy as sa

revision = "0011_return_only_items"
down_revision = "0010_feedback"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "checklist_items",
        sa.Column("is_return_only", sa.Boolean(), nullable=False, server_default=sa.false()),
    )


def downgrade() -> None:
    op.drop_column("checklist_items", "is_return_only")
