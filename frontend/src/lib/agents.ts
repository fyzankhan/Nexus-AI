const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";
import { authHeaders } from "./auth";

export type AgentToolCall = { id: string; call_id: string; name: string; arguments: Record<string, unknown>; result?: Record<string, unknown> | null; status: string; requires_confirmation: boolean; created_at: string };
export type AgentResponse = { execution_id: string; message: string; status: string; tool_calls: AgentToolCall[] };

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, { ...init, headers: { "Content-Type": "application/json", ...authHeaders(), ...init?.headers } });
  if (!response.ok) throw new Error((await response.json().catch(() => null))?.detail ?? "Agent request failed");
  return response.status === 204 ? (undefined as T) : response.json();
}

export const agentsApi = {
  startSession: () => request<{ id: string }>("/api/v1/agents/sessions", { method: "POST" }),
  sendMessage: (sessionId: string, message: string) => request<AgentResponse>(`/api/v1/agents/sessions/${sessionId}/messages`, { method: "POST", body: JSON.stringify({ message }) }),
  approveTool: (toolCallId: string, approved: boolean) => request<AgentResponse>(`/api/v1/agents/tool-calls/${toolCallId}/approval`, { method: "POST", body: JSON.stringify({ approved }) }),
};
