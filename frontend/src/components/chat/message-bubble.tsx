import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Bot, FileText } from "lucide-react";
import type { ChatMessage, Citation } from "../../lib/api";
import { cn } from "../../lib/utils";

export function MessageBubble({ message, loading }: { message: ChatMessage; loading: boolean }) {
  return <div className={cn("flex gap-3", message.role === "user" && "justify-end")}><div className={cn("flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-xs font-semibold", message.role === "assistant" ? "bg-primary text-primary-foreground" : "bg-muted text-muted-foreground")}>{message.role === "assistant" ? <Bot size={16} /> : "AT"}</div><div className={cn("max-w-[90%] rounded-2xl px-4 py-3 text-sm leading-6", message.role === "user" ? "bg-primary text-primary-foreground" : "bg-muted/70")}><div className={message.role === "assistant" ? "prose prose-sm max-w-none dark:prose-invert" : "whitespace-pre-wrap"}>{message.role === "assistant" ? <ReactMarkdown remarkPlugins={[remarkGfm]}>{message.content || (loading ? "▍" : "")}</ReactMarkdown> : message.content}</div>{message.role === "assistant" && message.citations && message.citations.length > 0 && <CitationList citations={message.citations} />}{message.role === "assistant" && (message.generation_latency_ms || message.latency_ms) && <div className="mt-2 text-[10px] text-muted-foreground">{message.retrieval_latency_ms ? `Retrieved in ${message.retrieval_latency_ms}ms · ` : ""}Generated in {((message.generation_latency_ms ?? message.latency_ms ?? 0) / 1000).toFixed(1)}s{message.total_tokens ? ` · ${message.total_tokens} tokens` : ""}</div>}</div></div>;
}

function CitationList({ citations }: { citations: Citation[] }) {
  return <div className="mt-4 border-t border-border/70 pt-3"><div className="mb-2 flex items-center gap-1.5 text-[11px] font-semibold text-muted-foreground"><FileText size={13} /> Sources</div><div className="space-y-2">{citations.map((citation) => <details key={citation.chunk_id} className="rounded-lg border border-border/70 bg-background/60 px-3 py-2"><summary className="cursor-pointer text-xs font-medium"><span className="text-primary">{citation.filename}</span><span className="ml-2 text-muted-foreground">· excerpt {citation.chunk_index + 1}</span></summary><p className="mt-2 whitespace-pre-wrap text-xs leading-5 text-muted-foreground">{citation.excerpt}</p></details>)}</div></div>;
}
