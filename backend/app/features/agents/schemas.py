from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class AgentSessionRead(BaseModel):
    id: str


class AgentMessageRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)


class ToolCallRead(BaseModel):
    id: str
    call_id: str
    name: str
    arguments: dict[str, object]
    result: dict[str, object] | None = None
    status: str
    requires_confirmation: bool
    created_at: datetime


class AgentResponse(BaseModel):
    execution_id: str
    message: str
    status: str
    tool_calls: list[ToolCallRead] = Field(default_factory=list)


class ToolApprovalRequest(BaseModel):
    approved: bool


class EmployeeRead(BaseModel):
    id: str
    full_name: str
    email: str
    department: str
    job_title: str
    manager_name: str


class LeaveBalanceRead(BaseModel):
    employee_id: str
    vacation_days: float
    sick_days: float
    personal_days: float


class SupportTicketRead(BaseModel):
    ticket_number: str
    employee_id: str
    title: str
    description: str
    priority: str
    status: str
