import json
import time
from datetime import datetime, timezone
from typing import Any

from openai import APIConnectionError, APIStatusError, APITimeoutError, RateLimitError
from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import AgentExecution, AgentSession, AgentToolCall
from .schemas import AgentResponse, ToolCallRead
from .tools import CreateTicketArgs, authorize_tool_arguments, check_employee_leave_balance, create_it_support_ticket, get_employee_information, validate_tool_arguments
from .client import get_foundry_runtime
from app.features.observability.telemetry import record_tool_execution
from app.core.security import UserContext


def _safe_error(exc: Exception) -> str:
    if isinstance(exc, RateLimitError): return "Foundry model rate limit reached. Please try again shortly."
    if isinstance(exc, APITimeoutError): return "The Foundry agent timed out. Please try again."
    if isinstance(exc, APIConnectionError): return "Could not connect to Foundry Agent Service."
    if isinstance(exc, APIStatusError): return f"Foundry Agent Service returned an error ({exc.status_code})."
    return str(exc)


def create_session(db: Session, user: UserContext) -> AgentSession:
    _, openai, _ = get_foundry_runtime()
    conversation = openai.conversations.create()
    session = AgentSession(foundry_conversation_id=conversation.id, owner_oid=user.oid, tenant_id=user.tenant_id)
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def _tool_result(db: Session, name: str, arguments: str, user: UserContext) -> dict[str, object]:
    parsed = validate_tool_arguments(name, arguments)
    authorize_tool_arguments(db, name, parsed, user)
    if name == "get_employee_information": return get_employee_information(db, parsed)
    if name == "check_employee_leave_balance": return check_employee_leave_balance(db, parsed)
    if name == "create_it_support_ticket": return create_it_support_ticket(db, parsed)
    raise ValueError(f"Unknown agent tool: {name}")


def _serialize_tool_call(tool_call: AgentToolCall) -> ToolCallRead:
    return ToolCallRead(id=tool_call.id, call_id=tool_call.call_id, name=tool_call.name, arguments=json.loads(tool_call.arguments_json), result=json.loads(tool_call.result_json) if tool_call.result_json else None, status=tool_call.status, requires_confirmation=tool_call.requires_confirmation, created_at=tool_call.created_at)


def _response(execution: AgentExecution, message: str, status: str) -> AgentResponse:
    return AgentResponse(execution_id=execution.id, message=message, status=status, tool_calls=[_serialize_tool_call(call) for call in execution.tool_calls])


def _finish(execution: AgentExecution, message: str, status: str) -> None:
    execution.assistant_response = message
    execution.status = status
    execution.completed_at = datetime.now(timezone.utc)


def _function_calls(response: Any) -> list[Any]:
    return [item for item in response.output if getattr(item, "type", None) == "function_call"]


def _continue_with_outputs(db: Session, session: AgentSession, execution: AgentExecution, outputs: list[dict[str, object]], openai: Any, user: UserContext) -> AgentResponse:
    response = openai.responses.create(input=outputs, conversation=session.foundry_conversation_id)
    for _ in range(5):
        calls = _function_calls(response)
        if not calls:
            message = response.output_text or "The agent completed without a text response."
            _finish(execution, message, "completed")
            db.commit()
            return _response(execution, message, "completed")
        pending = None
        next_outputs: list[dict[str, object]] = []
        for item in calls:
            try:
                args = validate_tool_arguments(item.name, item.arguments)
                tool_call = AgentToolCall(execution_id=execution.id, call_id=item.call_id, name=item.name, arguments_json=args.model_dump_json(), requires_confirmation=item.name == "create_it_support_ticket")
                db.add(tool_call)
                db.flush()
                if item.name == "create_it_support_ticket":
                    tool_call.status = "awaiting_approval"
                    pending = tool_call
                    continue
                result = _tool_result(db, item.name, item.arguments, user)
                tool_call.result_json = json.dumps(result)
                tool_call.status = "executed"
                record_tool_execution(item.name, tool_call.status)
                tool_call.completed_at = datetime.now(timezone.utc)
                next_outputs.append({"type": "function_call_output", "call_id": item.call_id, "output": json.dumps(result)})
            except Exception as exc:
                result = {"error": str(exc)}
                next_outputs.append({"type": "function_call_output", "call_id": item.call_id, "output": json.dumps(result)})
        db.commit()
        if pending:
            execution.status = "awaiting_approval"
            db.commit()
            return _response(execution, "I’m ready to create this IT support ticket. Please review the details and approve or reject it.", "awaiting_approval")
        response = openai.responses.create(input=next_outputs, conversation=session.foundry_conversation_id)
    _finish(execution, "The agent reached its tool-call limit.", "failed")
    db.commit()
    return _response(execution, execution.assistant_response or "The agent reached its tool-call limit.", "failed")


def run_message(db: Session, session: AgentSession, message: str, user: UserContext | None = None) -> AgentResponse:
    user = user or UserContext(oid="local-admin", tenant_id="local", email=None, name="Local administrator", roles=frozenset({"Nexus.Admin"}))
    _, openai, _ = get_foundry_runtime()
    execution = AgentExecution(session_id=session.id, user_message=message, status="running")
    db.add(execution)
    db.commit()
    db.refresh(execution)
    try:
        response = openai.responses.create(input=message, conversation=session.foundry_conversation_id)
        calls = _function_calls(response)
        if not calls:
            text = response.output_text or "The agent completed without a text response."
            _finish(execution, text, "completed")
            db.commit()
            return _response(execution, text, "completed")
        outputs: list[dict[str, object]] = []
        pending = None
        for item in calls:
            try:
                args = validate_tool_arguments(item.name, item.arguments)
                tool_call = AgentToolCall(execution_id=execution.id, call_id=item.call_id, name=item.name, arguments_json=args.model_dump_json(), requires_confirmation=item.name == "create_it_support_ticket")
                db.add(tool_call)
                db.flush()
                if item.name == "create_it_support_ticket":
                    tool_call.status = "awaiting_approval"
                    pending = tool_call
                    continue
                result = _tool_result(db, item.name, item.arguments, user)
                tool_call.result_json = json.dumps(result)
                tool_call.status = "executed"
                record_tool_execution(item.name, tool_call.status)
                tool_call.completed_at = datetime.now(timezone.utc)
                outputs.append({"type": "function_call_output", "call_id": item.call_id, "output": json.dumps(result)})
            except Exception as exc:
                result = {"error": str(exc)}
                outputs.append({"type": "function_call_output", "call_id": item.call_id, "output": json.dumps(result)})
        if pending:
            execution.status = "awaiting_approval"
            db.commit()
            return _response(execution, "I’m ready to create this IT support ticket. Please review the details and approve or reject it.", "awaiting_approval")
        db.commit()
        return _continue_with_outputs(db, session, execution, outputs, openai, user)
    except Exception as exc:
        _finish(execution, _safe_error(exc), "failed")
        db.commit()
        return _response(execution, execution.assistant_response or "Agent execution failed.", "failed")


def approve_tool_call(db: Session, tool_call_id: str, approved: bool, user: UserContext) -> AgentResponse:
    tool_call = db.get(AgentToolCall, tool_call_id)
    if not tool_call:
        raise ValueError("Tool call not found")
    execution = db.get(AgentExecution, tool_call.execution_id)
    if not execution:
        raise ValueError("Agent execution not found")
    session = db.get(AgentSession, execution.session_id)
    if not session:
        raise ValueError("Agent session not found")
    if not user.is_admin and session.owner_oid != user.oid:
        raise PermissionError("You do not have access to this agent execution")
    if tool_call.status != "awaiting_approval":
        return _response(execution, execution.assistant_response or "This approval has already been handled.", execution.status)
    if not approved:
        result = {"approved": False, "message": "The user rejected this ticket request."}
        tool_call.status = "rejected"
    else:
        try:
            result = _tool_result(db, tool_call.name, tool_call.arguments_json, user)
            tool_call.status = "executed"
            record_tool_execution(tool_call.name, tool_call.status)
        except Exception as exc:
            result = {"error": str(exc)}
            tool_call.status = "failed"
            record_tool_execution(tool_call.name, tool_call.status)
    tool_call.result_json = json.dumps(result)
    tool_call.completed_at = datetime.now(timezone.utc)
    db.commit()
    try:
        _, openai, _ = get_foundry_runtime()
        outputs = [{"type": "function_call_output", "call_id": call.call_id, "output": call.result_json or "{}"} for call in execution.tool_calls if call.result_json]
        execution.status = "running"
        db.commit()
        return _continue_with_outputs(db, session, execution, outputs, openai, user)
    except Exception as exc:
        _finish(execution, _safe_error(exc), "failed")
        db.commit()
        return _response(execution, execution.assistant_response or "Agent continuation failed.", "failed")
