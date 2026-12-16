import type { LucideIcon } from "lucide-react";

function ToolInfo({ icon: Icon, title, description }: { icon: LucideIcon; title: string; description: string }) { return <div className="flex gap-3"><div className="rounded-lg bg-primary/10 p-2 text-primary"><Icon size={16} /></div><div><div className="text-sm font-medium">{title}</div><div className="mt-1 text-xs leading-5 text-muted-foreground">{description}</div></div></div>; }
export function AgentToolsList({ items }: { items: { icon: LucideIcon; title: string; description: string }[] }) { return <div className="space-y-4">{items.map((item) => <ToolInfo key={item.title} {...item} />)}</div>; }
