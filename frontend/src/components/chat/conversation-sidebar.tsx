import { MessageSquarePlus, Trash2 } from "lucide-react";
import { Button } from "../ui/button";
import { cn } from "../../lib/utils";
import type { Conversation } from "../../lib/api";

type Props = {
  conversations: Conversation[];
  selectedId?: string;
  onNew: () => void;
  onSelect: (conversation: Conversation) => void;
  onDelete: (id: string) => void;
};

export function ConversationSidebar({ conversations, selectedId, onNew, onSelect, onDelete }: Props) {
  return <aside className="hidden w-64 shrink-0 flex-col border-r border-border bg-background/60 md:flex">
    <div className="flex items-center justify-between border-b border-border p-4"><div className="text-sm font-semibold">Conversations</div><Button variant="ghost" size="icon" onClick={onNew} aria-label="New chat"><MessageSquarePlus size={17} /></Button></div>
    <div className="flex-1 space-y-1 overflow-y-auto p-2">{conversations.map((conversation) => <div key={conversation.id} className={cn("group flex items-center gap-2 rounded-lg px-3 py-2.5 text-sm", selectedId === conversation.id ? "bg-primary/10 text-primary" : "text-muted-foreground hover:bg-muted")}><button className="min-w-0 flex-1 truncate text-left" onClick={() => onSelect(conversation)}>{conversation.title}</button><button className="hidden shrink-0 text-muted-foreground hover:text-rose-500 group-hover:block" onClick={() => onDelete(conversation.id)} aria-label="Delete conversation"><Trash2 size={14} /></button></div>)}{!conversations.length && <div className="p-3 text-xs leading-5 text-muted-foreground">No conversations yet. Start a new chat.</div>}</div>
  </aside>;
}
