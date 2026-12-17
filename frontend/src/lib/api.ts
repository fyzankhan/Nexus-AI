const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";
import { authHeaders } from "./auth";

export type Conversation = { id: string; title: string; created_at: string; updated_at: string };
export type Citation = { chunk_id: string; document_id: string; filename: string; chunk_index: number; excerpt: string; score?: number | null; reranker_score?: number | null };
export type ChatMessage = { id: string; role: "user" | "assistant"; content: string; model?: string | null; mode?: "general" | "knowledge"; citations?: Citation[]; total_tokens?: number | null; latency_ms?: number | null; retrieval_latency_ms?: number | null; generation_latency_ms?: number | null; grounded?: boolean; created_at: string };
export type ConversationDetail = Conversation & { messages: ChatMessage[] };

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, { ...init, headers: { "Content-Type": "application/json", ...authHeaders(), ...init?.headers } });
  if (!response.ok) throw new Error((await response.json().catch(() => null))?.detail ?? "Request failed");
  return response.status === 204 ? (undefined as T) : response.json();
}

export const api = {
  listConversations: () => request<Conversation[]>("/api/v1/conversations"),
  createConversation: (title = "New conversation") => request<Conversation>("/api/v1/conversations", { method: "POST", body: JSON.stringify({ title }) }),
  getConversation: (id: string) => request<ConversationDetail>(`/api/v1/conversations/${id}`),
  deleteConversation: (id: string) => request<void>(`/api/v1/conversations/${id}`, { method: "DELETE" }),
  streamMessage: async (id: string, content: string, options: { mode: "general" | "knowledge"; top_k?: number; search_mode?: "keyword" | "vector" | "hybrid"; semantic_ranking?: boolean }, onDelta: (content: string) => void, onRetrieval: (citations: Citation[]) => void, onDone: (payload: { message_id: string; citations?: Citation[]; latency_ms: number; retrieval_latency_ms?: number | null; generation_latency_ms?: number | null; total_tokens?: number | null; grounded?: boolean }) => void) => {
    const response = await fetch(`${API_URL}/api/v1/conversations/${id}/messages/stream`, { method: "POST", headers: { "Content-Type": "application/json", Accept: "text/event-stream", ...authHeaders() }, body: JSON.stringify({ content, ...options }) });
    if (!response.ok || !response.body) throw new Error((await response.json().catch(() => null))?.detail ?? "Unable to start response");
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    while (true) {
      const { value, done } = await reader.read();
      buffer += decoder.decode(value ?? new Uint8Array(), { stream: !done });
      const events = buffer.split("\n\n");
      buffer = events.pop() ?? "";
      for (const raw of events) {
        const event = raw.match(/^event: (.+)\ndata: (.+)$/s);
        if (!event) continue;
        const payload = JSON.parse(event[2]);
        if (event[1] === "delta") onDelta(payload.content);
        if (event[1] === "retrieval" || event[1] === "sources") onRetrieval(payload.citations ?? []);
        if (event[1] === "done") onDone(payload);
        if (event[1] === "error") throw new Error(payload.message);
      }
      if (done) break;
    }
  },
};
