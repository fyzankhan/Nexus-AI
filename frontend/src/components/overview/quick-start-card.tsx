import type { LucideIcon } from "lucide-react";

export function QuickStartCard({ label, detail, icon: Icon }: { label: string; detail: string; icon: LucideIcon }) {
  return <button className="group rounded-lg border border-border p-4 text-left transition-colors hover:border-primary/40 hover:bg-primary/[.03]"><Icon size={17} className="text-primary" /><div className="mt-4 text-sm font-medium group-hover:text-primary">{label}</div><div className="mt-1 text-xs leading-5 text-muted-foreground">{detail}</div></button>;
}
