"""Add optional errand_tag micro-tag (to_buy / laundry) to checklist_items

Revision ID: 0003_item_errand_tag
Revises: 0002_master_lists
Create Date: 2026-12-23
"""

from alembic import op
import sqlalchemy as sa

revision = "0003_item_errand_tag"
down_revision = "0002_master_lists"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("checklist_items", sa.Column("errand_tag", sa.String(length=20), nullable=True))


def downgrade() -> None:
    op.drop_column("checklist_items", "errand_tag")
