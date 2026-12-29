"""Add users.token_version for session revocation and make packing_events.trip_id SET NULL

Revision ID: 0015_session_revocation_and_event_history
Revises: 0014_named_bags
Create Date: 2026-12-29
"""

from alembic import op
import sqlalchemy as sa

revision = "0015_session_revocation_and_event_history"
down_revision = "0014_named_bags"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("token_version", sa.Integer(), nullable=False, server_default="1"),
    )

    bind = op.get_bind()
    dialect = bind.dialect.name

    if dialect == "sqlite":
        with op.batch_alter_table("packing_events") as batch_op:
            batch_op.alter_column("trip_id", existing_type=sa.Uuid(), nullable=True)
    else:
        inspector = sa.inspect(bind)
        for fk in inspector.get_foreign_keys("packing_events"):
            if fk.get("constrained_columns") == ["trip_id"] and fk.get("name"):
                op.drop_constraint(fk["name"], "packing_events", type_="foreignkey")
        op.alter_column("packing_events", "trip_id", existing_type=sa.Uuid(), nullable=True)
        op.create_foreign_key(
            "fk_packing_events_trip_id_trips",
            "packing_events",
            "trips",
            ["trip_id"],
            ["id"],
            ondelete="SET NULL",
        )


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name != "sqlite":
        op.drop_constraint("fk_packing_events_trip_id_trips", "packing_events", type_="foreignkey")
        op.create_foreign_key(
            "packing_events_trip_id_fkey",
            "packing_events",
            "trips",
            ["trip_id"],
            ["id"],
            ondelete="CASCADE",
        )
    op.drop_column("users", "token_version")
