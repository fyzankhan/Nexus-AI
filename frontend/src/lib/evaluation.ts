const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";
import { authHeaders } from "./auth";

export type EvaluationItem = { id: string; question: string; reference_answer: string; expected_sources: string[]; active: boolean };
export type EvaluationResult = { id: string; item_id: string; response: string | null; citations: { filename?: string; excerpt?: string }[]; groundedness_score: number | null; relevance_score: number | null; answer_quality_score: number | null; retrieval_score: number | null; citation_accuracy: number | null; retrieval_hit: boolean; error: string | null };
export type EvaluationRun = { id: string; status: string; item_count: number; groundedness_score: number | null; relevance_score: number | null; answer_quality_score: number | null; retrieval_score: number | null; citation_accuracy: number | null; error: string | null; created_at: string; completed_at: string | null; results: EvaluationResult[] };

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, { ...init, headers: { "Content-Type": "application/json", ...authHeaders(), ...init?.headers } });
  if (!response.ok) throw new Error((await response.json().catch(() => null))?.detail ?? "Request failed");
  return response.json();
}

export const evaluationApi = {
  dataset: () => request<EvaluationItem[]>("/api/v1/evaluation/dataset"),
  runs: () => request<EvaluationRun[]>("/api/v1/evaluation/runs"),
  run: () => request<EvaluationRun>("/api/v1/evaluation/runs", { method: "POST" }),
};
