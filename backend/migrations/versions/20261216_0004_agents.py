"""add enterprise agent data and seed records

Revision ID: 20261216_0004
Revises: 20261216_0003
"""
from alembic import op
import sqlalchemy as sa
from datetime import datetime, timezone
from uuid import uuid4

revision = "20261216_0004"
down_revision = "20261216_0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "employees",
        sa.Column("id", sa.String(length=30), nullable=False),
        sa.Column("full_name", sa.String(length=120), nullable=False),
        sa.Column("email", sa.String(length=200), nullable=False),
        sa.Column("department", sa.String(length=100), nullable=False),
        sa.Column("job_title", sa.String(length=120), nullable=False),
        sa.Column("manager_name", sa.String(length=120), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_table(
        "leave_balances",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("employee_id", sa.String(length=30), nullable=False),
        sa.Column("vacation_days", sa.Float(), nullable=False),
        sa.Column("sick_days", sa.Float(), nullable=False),
        sa.Column("personal_days", sa.Float(), nullable=False),
        sa.ForeignKeyConstraint(["employee_id"], ["employees.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("employee_id"),
    )
    op.create_table(
        "support_tickets",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("ticket_number", sa.String(length=30), nullable=False),
        sa.Column("employee_id", sa.String(length=30), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("priority", sa.String(length=20), nullable=False),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("idempotency_key", sa.String(length=200), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["employee_id"], ["employees.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("ticket_number"),
        sa.UniqueConstraint("idempotency_key", name="uq_support_tickets_idempotency_key"),
    )
    op.create_table(
        "agent_sessions",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("foundry_conversation_id", sa.String(length=200), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("foundry_conversation_id"),
    )
    op.create_table(
        "agent_executions",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("session_id", sa.String(length=36), nullable=False),
        sa.Column("user_message", sa.Text(), nullable=False),
        sa.Column("assistant_response", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["session_id"], ["agent_sessions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "agent_tool_calls",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("execution_id", sa.String(length=36), nullable=False),
        sa.Column("call_id", sa.String(length=200), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("arguments_json", sa.Text(), nullable=False),
        sa.Column("result_json", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("requires_confirmation", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["execution_id"], ["agent_executions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("call_id"),
    )
    employees = sa.table("employees", sa.column("id", sa.String), sa.column("full_name", sa.String), sa.column("email", sa.String), sa.column("department", sa.String), sa.column("job_title", sa.String), sa.column("manager_name", sa.String))
    op.bulk_insert(employees, [
        {"id": "EMP-1001", "full_name": "Avery Morgan", "email": "avery.morgan@nexus.example", "department": "People Operations", "job_title": "HR Business Partner", "manager_name": "Jordan Lee"},
        {"id": "EMP-1002", "full_name": "Samir Patel", "email": "samir.patel@nexus.example", "department": "Information Technology", "job_title": "Systems Engineer", "manager_name": "Taylor Brooks"},
        {"id": "EMP-1003", "full_name": "Maya Chen", "email": "maya.chen@nexus.example", "department": "Finance", "job_title": "Financial Analyst", "manager_name": "Riley Adams"},
    ])
    balances = sa.table("leave_balances", sa.column("id", sa.String), sa.column("employee_id", sa.String), sa.column("vacation_days", sa.Float), sa.column("sick_days", sa.Float), sa.column("personal_days", sa.Float))
    op.bulk_insert(balances, [
        {"id": str(uuid4()), "employee_id": "EMP-1001", "vacation_days": 14.5, "sick_days": 8.0, "personal_days": 2.0},
        {"id": str(uuid4()), "employee_id": "EMP-1002", "vacation_days": 9.0, "sick_days": 6.5, "personal_days": 1.0},
        {"id": str(uuid4()), "employee_id": "EMP-1003", "vacation_days": 18.0, "sick_days": 10.0, "personal_days": 3.0},
    ])


def downgrade() -> None:
    op.drop_table("agent_tool_calls")
    op.drop_table("agent_executions")
    op.drop_table("agent_sessions")
    op.drop_table("support_tickets")
    op.drop_table("leave_balances")
    op.drop_table("employees")
