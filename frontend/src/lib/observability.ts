const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";
import { authHeaders } from "./auth";

export type OverviewMetrics = {
  request_count: number; error_count: number; error_rate: number; avg_latency_ms: number; avg_retrieval_latency_ms: number; avg_generation_latency_ms: number;
  total_tokens: number; prompt_tokens: number; completion_tokens: number;
  estimated_cost_usd: number; cost_is_estimated: boolean; tool_executions: number; tool_errors: number;
};

export async function getOverviewMetrics(): Promise<OverviewMetrics> {
  const response = await fetch(`${API_URL}/api/v1/observability/overview`, { headers: authHeaders() });
  if (!response.ok) throw new Error("Unable to load observability metrics");
  return response.json();
}
