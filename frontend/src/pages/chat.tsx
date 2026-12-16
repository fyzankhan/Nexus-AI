import { FormEvent, useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Bot, Loader2, MessageSquarePlus, MoreHorizontal, Send, Trash2 } from "lucide-react";
import { api, type ChatMessage, type Conversation } from "../lib/api";
import { Button } from "../components/ui/button";
import { Card } from "../components/ui/card";
import { cn } from "../lib/utils";

export function Chat() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [selected, setSelected] = useState<Conversation | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [initializing, setInitializing] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => { void loadConversations(); }, []);
  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: "smooth" }); }, [messages, loading]);

  async function loadConversations() {
    try {
      const items = await api.listConversations();
      setConversations(items);
      if (items[0]) await selectConversation(items[0]);
    } catch (err) { setError(err instanceof Error ? err.message : "Unable to load conversations"); }
    finally { setInitializing(false); }
  }

  async function selectConversation(conversation: Conversation) {
    setSelected(conversation); setError(null);
    try { setMessages((await api.getConversation(conversation.id)).messages); }
    catch (err) { setError(err instanceof Error ? err.message : "Unable to load conversation"); }
  }

  async function newChat() {
    try { const conversation = await api.createConversation(); setConversations((items) => [conversation, ...items]); await selectConversation(conversation); }
    catch (err) { setError(err instanceof Error ? err.message : "Unable to create conversation"); }
  }

  async function removeConversation(id: string) {
    try {
      await api.deleteConversation(id);
      const remaining = conversations.filter((conversation) => conversation.id !== id);
      setConversations(remaining);
      if (selected?.id === id) { setSelected(null); setMessages([]); if (remaining[0]) await selectConversation(remaining[0]); }
    } catch (err) { setError(err instanceof Error ? err.message : "Unable to delete conversation"); }
  }

  async function sendMessage(event: FormEvent) {
    event.preventDefault();
    const content = input.trim();
    if (!content || !selected || loading) return;
    const userMessage: ChatMessage = { id: `local-user-${Date.now()}`, role: "user", content, created_at: new Date().toISOString() };
    const assistantId = `local-assistant-${Date.now()}`;
    setMessages((items) => [...items, userMessage, { id: assistantId, role: "assistant", content: "", created_at: new Date().toISOString() }]);
    setInput(""); setLoading(true); setError(null);
    try {
      await api.streamMessage(selected.id, content, (delta) => setMessages((items) => items.map((message) => message.id === assistantId ? { ...message, content: message.content + delta } : message)), (payload) => setMessages((items) => items.map((message) => message.id === assistantId ? { ...message, id: payload.message_id, latency_ms: payload.latency_ms, total_tokens: payload.total_tokens } : message)));
      setConversations((items) => items.map((conversation) => conversation.id === selected.id ? { ...conversation, title: conversation.title === "New conversation" ? content.slice(0, 45) : conversation.title, updated_at: new Date().toISOString() } : conversation));
    } catch (err) { setError(err instanceof Error ? err.message : "Unable to send message"); setMessages((items) => items.filter((message) => message.id !== assistantId)); }
    finally { setLoading(false); }
  }

  return <div className="flex h-[calc(100vh-9rem)] min-h-[560px] overflow-hidden rounded-xl border border-border bg-card shadow-soft">
    <aside className="hidden w-64 shrink-0 flex-col border-r border-border bg-background/60 md:flex"><div className="flex items-center justify-between border-b border-border p-4"><div className="text-sm font-semibold">Conversations</div><Button variant="ghost" size="icon" onClick={newChat} aria-label="New chat"><MessageSquarePlus size={17} /></Button></div><div className="flex-1 space-y-1 overflow-y-auto p-2">{conversations.map((conversation) => <div key={conversation.id} className={cn("group flex items-center gap-2 rounded-lg px-3 py-2.5 text-sm", selected?.id === conversation.id ? "bg-primary/10 text-primary" : "text-muted-foreground hover:bg-muted")}><button className="min-w-0 flex-1 truncate text-left" onClick={() => void selectConversation(conversation)}>{conversation.title}</button><button className="hidden shrink-0 text-muted-foreground hover:text-rose-500 group-hover:block" onClick={() => void removeConversation(conversation.id)} aria-label="Delete conversation"><Trash2 size={14} /></button></div>)}{!conversations.length && <div className="p-3 text-xs leading-5 text-muted-foreground">No conversations yet. Start a new chat.</div>}</div></aside>
    <section className="flex min-w-0 flex-1 flex-col"><div className="flex items-center justify-between border-b border-border px-4 py-3 md:px-6"><div><div className="text-sm font-semibold">{selected?.title ?? "New conversation"}</div><div className="text-xs text-muted-foreground">Azure AI Foundry</div></div><div className="flex gap-2 md:hidden"><Button variant="outline" size="icon" onClick={newChat} aria-label="New chat"><MessageSquarePlus size={16} /></Button><Button variant="ghost" size="icon" aria-label="More options"><MoreHorizontal size={17} /></Button></div></div>{initializing ? <div className="flex flex-1 items-center justify-center text-sm text-muted-foreground"><Loader2 className="mr-2 animate-spin" size={18} /> Loading conversations...</div> : <><div className="flex-1 overflow-y-auto p-4 md:p-8">{!messages.length && <div className="mx-auto flex h-full max-w-lg flex-col items-center justify-center text-center"><div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-primary/10 text-primary"><Bot size={26} /></div><h2 className="mt-5 text-xl font-semibold">How can I help?</h2><p className="mt-2 text-sm leading-6 text-muted-foreground">Ask questions and get answers from your enterprise assistant.</p></div>}<div className="mx-auto max-w-3xl space-y-6">{messages.map((message) => <div className={cn("flex gap-3", message.role === "user" && "justify-end")} key={message.id}><div className={cn("flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-xs font-semibold", message.role === "assistant" ? "bg-primary text-primary-foreground" : "bg-muted text-muted-foreground")}>{message.role === "assistant" ? <Bot size={16} /> : "AT"}</div><div className={cn("max-w-[85%] rounded-2xl px-4 py-3 text-sm leading-6", message.role === "user" ? "bg-primary text-primary-foreground" : "bg-muted/70")}><div className={message.role === "assistant" ? "prose prose-sm max-w-none dark:prose-invert" : "whitespace-pre-wrap"}>{message.role === "assistant" ? <ReactMarkdown remarkPlugins={[remarkGfm]}>{message.content || (loading ? "▍" : "")}</ReactMarkdown> : message.content}</div>{message.role === "assistant" && message.latency_ms && <div className="mt-2 text-[10px] text-muted-foreground">{(message.latency_ms / 1000).toFixed(1)}s{message.total_tokens ? ` · ${message.total_tokens} tokens` : ""}</div>}</div></div>)}<div ref={bottomRef} /></div></div><div className="border-t border-border p-4 md:px-8"><div className="mx-auto max-w-3xl">{error && <div className="mb-3 rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-xs text-rose-700 dark:border-rose-900 dark:bg-rose-950/40 dark:text-rose-300">{error}</div>}<form onSubmit={sendMessage} className="flex items-end gap-2 rounded-xl border border-border bg-background p-2 focus-within:ring-2 focus-within:ring-primary/30"><textarea value={input} onChange={(event) => setInput(event.target.value)} onKeyDown={(event) => { if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); void sendMessage(event); } }} placeholder={selected ? "Message Nexus AI..." : "Create a chat to begin..."} disabled={!selected || loading} rows={1} className="max-h-32 min-h-9 flex-1 resize-none bg-transparent px-2 py-2 text-sm outline-none placeholder:text-muted-foreground" /><Button type="submit" size="icon" disabled={!selected || !input.trim() || loading} aria-label="Send message">{loading ? <Loader2 className="animate-spin" size={16} /> : <Send size={16} />}</Button></form><div className="mt-2 text-center text-[11px] text-muted-foreground">Nexus AI can make mistakes. Review important information.</div></div></div></>}</section>
  </div>;
}
