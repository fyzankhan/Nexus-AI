import type { LucideIcon } from "lucide-react";
import { Card } from "../ui/card";

export function StatCard({ label, value, change, icon: Icon }: { label: string; value: string; change: string; icon: LucideIcon }) {
  return <Card className="p-5"><div className="flex items-center justify-between"><div className="rounded-lg bg-primary/10 p-2 text-primary"><Icon size={17} /></div><span className="text-xs font-medium text-emerald-600">{change}</span></div><div className="mt-5 text-2xl font-semibold">{value}</div><div className="mt-1 text-sm text-muted-foreground">{label}</div></Card>;
}
