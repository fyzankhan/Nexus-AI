"""add request telemetry and evaluation dataset/results

Revision ID: 20261216_0005
Revises: 20261216_0004
"""
import json
from alembic import op
import sqlalchemy as sa

revision = "20261216_0005"
down_revision = "20261216_0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "request_metrics",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("request_id", sa.String(length=36), nullable=False),
        sa.Column("method", sa.String(length=10), nullable=False),
        sa.Column("path", sa.String(length=255), nullable=False),
        sa.Column("status_code", sa.Integer(), nullable=False),
        sa.Column("latency_ms", sa.Integer(), nullable=False),
        sa.Column("error_type", sa.String(length=120), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_request_metrics_request_id", "request_metrics", ["request_id"])
    op.create_index("ix_request_metrics_created_at", "request_metrics", ["created_at"])
    op.create_table(
        "evaluation_items",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("question", sa.Text(), nullable=False),
        sa.Column("reference_answer", sa.Text(), nullable=False),
        sa.Column("expected_sources_json", sa.Text(), nullable=False),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "evaluation_runs",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("item_count", sa.Integer(), nullable=False),
        sa.Column("groundedness_score", sa.Float(), nullable=True),
        sa.Column("relevance_score", sa.Float(), nullable=True),
        sa.Column("answer_quality_score", sa.Float(), nullable=True),
        sa.Column("retrieval_score", sa.Float(), nullable=True),
        sa.Column("citation_accuracy", sa.Float(), nullable=True),
        sa.Column("error", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "evaluation_results",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("run_id", sa.String(length=36), nullable=False),
        sa.Column("item_id", sa.String(length=36), nullable=False),
        sa.Column("response", sa.Text(), nullable=True),
        sa.Column("citations_json", sa.Text(), nullable=False),
        sa.Column("groundedness_score", sa.Float(), nullable=True),
        sa.Column("relevance_score", sa.Float(), nullable=True),
        sa.Column("answer_quality_score", sa.Float(), nullable=True),
        sa.Column("retrieval_score", sa.Float(), nullable=True),
        sa.Column("citation_accuracy", sa.Float(), nullable=True),
        sa.Column("retrieval_hit", sa.Boolean(), nullable=False),
        sa.Column("error", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["run_id"], ["evaluation_runs.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["item_id"], ["evaluation_items.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    items = sa.table("evaluation_items", sa.column("id", sa.String), sa.column("question", sa.Text), sa.column("reference_answer", sa.Text), sa.column("expected_sources_json", sa.Text), sa.column("active", sa.Boolean))
    op.bulk_insert(items, [
        {"id": "eval-hr-leave", "question": "How many vacation days can an employee carry into the next year?", "reference_answer": "Employees may carry over up to five unused vacation days into the next calendar year.", "expected_sources_json": json.dumps(["enterprise-hr-leave-policy.txt"]), "active": True},
        {"id": "eval-hr-request", "question": "How far in advance should planned leave be requested?", "reference_answer": "Planned leave should be requested at least ten business days in advance.", "expected_sources_json": json.dumps(["enterprise-hr-leave-policy.txt"]), "active": True},
        {"id": "eval-it-mfa", "question": "What should an employee do if they lose access to their MFA device?", "reference_answer": "Contact the IT Service Desk immediately so identity can be verified and MFA can be reset.", "expected_sources_json": json.dumps(["enterprise-it-access-policy.txt"]), "active": True},
        {"id": "eval-it-access", "question": "How often are privileged access permissions reviewed?", "reference_answer": "Privileged access is reviewed quarterly by IT Security and the system owner.", "expected_sources_json": json.dumps(["enterprise-it-access-policy.txt"]), "active": True},
    ])


def downgrade() -> None:
    op.drop_table("evaluation_results")
    op.drop_table("evaluation_runs")
    op.drop_table("evaluation_items")
    op.drop_index("ix_request_metrics_created_at", table_name="request_metrics")
    op.drop_index("ix_request_metrics_request_id", table_name="request_metrics")
    op.drop_table("request_metrics")
