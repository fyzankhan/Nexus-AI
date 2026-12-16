import { Bot } from "lucide-react";
import type { AgentToolCall } from "../../lib/agents";
import { cn } from "../../lib/utils";
import { AgentToolCallCard } from "./agent-tool-call";

export type DisplayMessage = { role: "user" | "assistant"; content: string; toolCalls?: AgentToolCall[] };
export function AgentMessage({ message, onApprove }: { message: DisplayMessage; onApprove: (call: AgentToolCall, approved: boolean) => void }) {
  return <div className={cn("flex gap-3", message.role === "user" && "justify-end")}><div className={cn("flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-xs font-semibold", message.role === "assistant" ? "bg-primary text-primary-foreground" : "bg-muted text-muted-foreground")}>{message.role === "assistant" ? <Bot size={16} /> : "AT"}</div><div className={cn("max-w-[88%] rounded-2xl px-4 py-3 text-sm leading-6", message.role === "user" ? "bg-primary text-primary-foreground" : "bg-muted/70")}><div className="whitespace-pre-wrap">{message.content}</div>{message.toolCalls?.map((tool) => <AgentToolCallCard key={tool.id} tool={tool} onApprove={onApprove} />)}</div></div>;
}
