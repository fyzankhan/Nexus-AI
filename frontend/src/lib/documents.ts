export type DocumentRecord = { id: string; filename: string; content_type: string; size_bytes: number; status: "processing" | "completed" | "failed"; error?: string | null; chunk_count: number; uploaded_at: string; processed_at?: string | null };

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";
import { authHeaders } from "./auth";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const headers = init?.body instanceof FormData ? init.headers : { "Content-Type": "application/json", ...init?.headers };
  const response = await fetch(`${API_URL}${path}`, { ...init, headers: { ...authHeaders(), ...headers } });
  if (!response.ok) throw new Error((await response.json().catch(() => null))?.detail ?? "Request failed");
  return response.status === 204 ? (undefined as T) : response.json();
}

export const documentsApi = {
  list: () => request<DocumentRecord[]>("/api/v1/documents"),
  upload: (file: File) => { const form = new FormData(); form.append("file", file); return request<DocumentRecord>("/api/v1/documents", { method: "POST", body: form }); },
  remove: (id: string) => request<void>(`/api/v1/documents/${id}`, { method: "DELETE" }),
  retry: (id: string) => request<DocumentRecord>(`/api/v1/documents/${id}/retry`, { method: "POST" }),
};
