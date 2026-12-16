import type { FormEvent, KeyboardEvent } from "react";
import { Loader2, Send } from "lucide-react";
import { Button } from "../ui/button";
import type { ChatMode } from "./chat-header";

type Props = { value: string; mode: ChatMode; selected: boolean; loading: boolean; error: string | null; onChange: (value: string) => void; onSubmit: () => void };

export function ChatComposer({ value, mode, selected, loading, error, onChange, onSubmit }: Props) {
  function handleKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) { if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); onSubmit(); } }
  function handleSubmit(event: FormEvent) { event.preventDefault(); onSubmit(); }
  return <div className="border-t border-border p-4 md:px-8"><div className="mx-auto max-w-3xl">{error && <div className="mb-3 rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-xs text-rose-700 dark:border-rose-900 dark:bg-rose-950/40 dark:text-rose-300">{error}</div>}<form onSubmit={handleSubmit} className="flex items-end gap-2 rounded-xl border border-border bg-background p-2 focus-within:ring-2 focus-within:ring-primary/30"><textarea value={value} onChange={(event) => onChange(event.target.value)} onKeyDown={handleKeyDown} placeholder={selected ? mode === "knowledge" ? "Ask your documents..." : "Message Nexus AI..." : "Create a chat to begin..."} disabled={!selected || loading} rows={1} className="max-h-32 min-h-9 flex-1 resize-none bg-transparent px-2 py-2 text-sm outline-none placeholder:text-muted-foreground" /><Button type="submit" size="icon" disabled={!selected || !value.trim() || loading} aria-label="Send message">{loading ? <Loader2 className="animate-spin" size={16} /> : <Send size={16} />}</Button></form><div className="mt-2 text-center text-[11px] text-muted-foreground">{mode === "knowledge" ? "Answers use retrieved document context and include source citations." : "Nexus AI can make mistakes. Review important information."}</div></div></div>;
}
