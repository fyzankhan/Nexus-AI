import json
import hashlib
from datetime import datetime, timezone
from uuid import uuid4

from pydantic import BaseModel, Field, ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.security import UserContext

from .models import Employee, LeaveBalance, SupportTicket


class EmployeeLookupArgs(BaseModel):
    employee_id: str | None = Field(default=None, pattern=r"^EMP-[0-9]{4}$")
    email: str | None = Field(default=None, min_length=5, max_length=200)

    def validate_lookup(self) -> None:
        if not self.employee_id and not self.email:
            raise ValueError("Provide employee_id or email")


class LeaveBalanceArgs(BaseModel):
    employee_id: str = Field(pattern=r"^EMP-[0-9]{4}$")


class CreateTicketArgs(BaseModel):
    employee_id: str = Field(pattern=r"^EMP-[0-9]{4}$")
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=5, max_length=4000)
    priority: str = Field(pattern="^(low|medium|high|urgent)$")
    idempotency_key: str = Field(min_length=8, max_length=200)


def authorize_tool_arguments(db: Session, name: str, args: BaseModel, user: UserContext) -> None:
    if user.is_admin:
        return
    employee_id = getattr(args, "employee_id", None)
    employee = db.get(Employee, employee_id) if employee_id else None
    if not employee and isinstance(args, EmployeeLookupArgs) and args.email:
        employee = db.scalar(select(Employee).where(Employee.email == args.email))
    allowed_id = user.employee_id
    if not allowed_id and user.email:
        own = db.scalar(select(Employee).where(Employee.email == user.email))
        allowed_id = own.id if own else None
    if not allowed_id or not employee or employee.id != allowed_id:
        raise PermissionError("Employees may only access their own employee data and tickets")


def get_employee_information(db: Session, args: EmployeeLookupArgs) -> dict[str, object]:
    args.validate_lookup()
    query = select(Employee).where(Employee.id == args.employee_id) if args.employee_id else select(Employee).where(Employee.email == args.email)
    employee = db.scalar(query)
    if not employee:
        return {"found": False, "message": "No employee matched the supplied identifier."}
    return {"found": True, "employee": {"id": employee.id, "full_name": employee.full_name, "email": employee.email, "department": employee.department, "job_title": employee.job_title, "manager_name": employee.manager_name}}


def check_employee_leave_balance(db: Session, args: LeaveBalanceArgs) -> dict[str, object]:
    balance = db.scalar(select(LeaveBalance).where(LeaveBalance.employee_id == args.employee_id))
    if not balance:
        return {"found": False, "message": "No leave balance exists for that employee."}
    return {"found": True, "employee_id": args.employee_id, "vacation_days": balance.vacation_days, "sick_days": balance.sick_days, "personal_days": balance.personal_days}


def create_it_support_ticket(db: Session, args: CreateTicketArgs) -> dict[str, object]:
    employee = db.get(Employee, args.employee_id)
    if not employee:
        raise ValueError("Employee does not exist")
    canonical_key = hashlib.sha256(f"{args.employee_id}|{args.title.strip().lower()}|{args.description.strip().lower()}|{args.priority}".encode()).hexdigest()
    existing = db.scalar(select(SupportTicket).where(SupportTicket.idempotency_key.in_([args.idempotency_key, canonical_key])))
    if existing:
        return {"created": False, "duplicate": True, "ticket_number": existing.ticket_number, "status": existing.status}
    ticket = SupportTicket(ticket_number=f"IT-{datetime.now(timezone.utc):%Y%m%d}-{uuid4().hex[:6].upper()}", employee_id=args.employee_id, title=args.title, description=args.description, priority=args.priority, idempotency_key=canonical_key, status="open")
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return {"created": True, "duplicate": False, "ticket_number": ticket.ticket_number, "status": ticket.status, "employee_id": ticket.employee_id, "title": ticket.title}


TOOL_DEFINITIONS = [
    {"type": "function", "name": "get_employee_information", "description": "Look up a fictional employee by employee ID or email.", "strict": True, "parameters": {"type": "object", "properties": {"employee_id": {"type": ["string", "null"], "description": "Employee ID such as EMP-1001."}, "email": {"type": ["string", "null"], "description": "Employee work email."}}, "required": ["employee_id", "email"], "additionalProperties": False}},
    {"type": "function", "name": "check_employee_leave_balance", "description": "Check vacation, sick, and personal leave balances for an employee.", "strict": True, "parameters": {"type": "object", "properties": {"employee_id": {"type": "string", "description": "Employee ID such as EMP-1001."}}, "required": ["employee_id"], "additionalProperties": False}},
    {"type": "function", "name": "create_it_support_ticket", "description": "Create an IT support ticket after the user explicitly approves the proposed ticket.", "strict": True, "parameters": {"type": "object", "properties": {"employee_id": {"type": "string"}, "title": {"type": "string"}, "description": {"type": "string"}, "priority": {"type": "string", "enum": ["low", "medium", "high", "urgent"]}, "idempotency_key": {"type": "string"}}, "required": ["employee_id", "title", "description", "priority", "idempotency_key"], "additionalProperties": False}},
]


def validate_tool_arguments(name: str, raw_arguments: str) -> BaseModel:
    try:
        payload = json.loads(raw_arguments)
    except json.JSONDecodeError as exc:
        raise ValueError("Tool arguments were not valid JSON") from exc
    try:
        if name == "get_employee_information": return EmployeeLookupArgs.model_validate(payload)
        if name == "check_employee_leave_balance": return LeaveBalanceArgs.model_validate(payload)
        if name == "create_it_support_ticket": return CreateTicketArgs.model_validate(payload)
    except ValidationError as exc:
        raise ValueError(f"Invalid arguments for {name}: {exc}") from exc
    raise ValueError(f"Unknown agent tool: {name}")
