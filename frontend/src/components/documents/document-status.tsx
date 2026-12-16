import { AlertCircle, CheckCircle2, Loader2 } from "lucide-react";
import { cn } from "../../lib/utils";
import type { DocumentRecord } from "../../lib/documents";

export function DocumentStatus({ status }: { status: DocumentRecord["status"] }) {
  return <span className={cn("inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium", status === "completed" ? "bg-emerald-500/10 text-emerald-600" : status === "failed" ? "bg-rose-500/10 text-rose-600" : "bg-amber-500/10 text-amber-600")}>{status === "completed" ? <CheckCircle2 size={13} /> : status === "failed" ? <AlertCircle size={13} /> : <Loader2 size={13} className="animate-spin" />}{status[0].toUpperCase() + status.slice(1)}</span>;
}
