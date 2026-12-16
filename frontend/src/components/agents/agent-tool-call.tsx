import { CircleAlert } from "lucide-react";
import { Button } from "../ui/button";
import type { AgentToolCall } from "../../lib/agents";

export function AgentToolCallCard({ tool, onApprove }: { tool: AgentToolCall; onApprove: (call: AgentToolCall, approved: boolean) => void }) {
  const requiresApproval = tool.status === "awaiting_approval";
  return <div className="mt-3 rounded-lg border border-border bg-background/70 p-3 text-xs"><div className="flex items-center gap-2 font-medium"><CircleAlert size={14} className={requiresApproval ? "text-amber-500" : "text-primary"} /> {tool.name.replaceAll("_", " ")}</div><pre className="mt-2 overflow-x-auto whitespace-pre-wrap text-[11px] text-muted-foreground">{JSON.stringify(tool.arguments, null, 2)}</pre>{requiresApproval ? <div className="mt-3 flex items-center gap-2"><span className="mr-auto text-amber-600">Approval required</span><Button variant="outline" onClick={() => onApprove(tool, false)}>Reject</Button><Button onClick={() => onApprove(tool, true)}>Approve</Button></div> : <div className="mt-2 rounded-md bg-muted p-2 text-muted-foreground"><span className="font-medium">{tool.status}</span>{tool.result && <pre className="mt-1 whitespace-pre-wrap">{JSON.stringify(tool.result, null, 2)}</pre>}</div>}</div>;
}
