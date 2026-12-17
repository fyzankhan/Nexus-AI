"""add Entra ownership fields

Revision ID: 20261217_0006
Revises: 20261216_0005
"""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0006"
down_revision = "20261216_0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    for table in ("conversations", "documents", "agent_sessions"):
        op.add_column(table, sa.Column("owner_oid", sa.String(length=100), nullable=True))
        op.add_column(table, sa.Column("tenant_id", sa.String(length=100), nullable=True))
        op.create_index(f"ix_{table}_owner_oid", table, ["owner_oid"])
        op.create_index(f"ix_{table}_tenant_id", table, ["tenant_id"])


def downgrade() -> None:
    for table in ("agent_sessions", "documents", "conversations"):
        op.drop_index(f"ix_{table}_tenant_id", table_name=table)
        op.drop_index(f"ix_{table}_owner_oid", table_name=table)
        op.drop_column(table, "tenant_id")
        op.drop_column(table, "owner_oid")
