import { MessageSquarePlus } from "lucide-react";
import { Button } from "../ui/button";
import { cn } from "../../lib/utils";

export type ChatMode = "general" | "knowledge";

type Props = { title: string; mode: ChatMode; onModeChange: (mode: ChatMode) => void; onNew: () => void };

export function ChatHeader({ title, mode, onModeChange, onNew }: Props) {
  return <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border px-4 py-3 md:px-6"><div><div className="text-sm font-semibold">{title}</div><div className="text-xs text-muted-foreground">{mode === "knowledge" ? "Grounded in your documents" : "Azure AI Foundry"}</div></div><div className="flex items-center gap-2"><div className="flex rounded-lg border border-border p-0.5"><button onClick={() => onModeChange("general")} className={cn("rounded-md px-3 py-1.5 text-xs", mode === "general" ? "bg-muted font-medium" : "text-muted-foreground")}>General</button><button onClick={() => onModeChange("knowledge")} className={cn("rounded-md px-3 py-1.5 text-xs", mode === "knowledge" ? "bg-primary/10 font-medium text-primary" : "text-muted-foreground")}>Knowledge Chat</button></div><Button variant="ghost" size="icon" className="md:hidden" onClick={onNew} aria-label="New chat"><MessageSquarePlus size={16} /></Button></div></div>;
}
