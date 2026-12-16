"""add RAG metadata to messages

Revision ID: 20261216_0003
Revises: 20261216_0002
"""
from alembic import op
import sqlalchemy as sa

revision = "20261216_0003"
down_revision = "20261216_0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("messages", sa.Column("mode", sa.String(length=20), server_default="general", nullable=False))
    op.add_column("messages", sa.Column("citations_json", sa.Text(), nullable=True))
    op.add_column("messages", sa.Column("retrieval_latency_ms", sa.Integer(), nullable=True))
    op.add_column("messages", sa.Column("generation_latency_ms", sa.Integer(), nullable=True))
    op.add_column("messages", sa.Column("grounded", sa.Boolean(), server_default=sa.false(), nullable=False))


def downgrade() -> None:
    op.drop_column("messages", "grounded")
    op.drop_column("messages", "generation_latency_ms")
    op.drop_column("messages", "retrieval_latency_ms")
    op.drop_column("messages", "citations_json")
    op.drop_column("messages", "mode")
