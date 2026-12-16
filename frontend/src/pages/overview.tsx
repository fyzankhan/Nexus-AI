import { ArrowUpRight, FileText, MessageSquare, Plus, Sparkles, Users } from "lucide-react";
import { Button } from "../components/ui/button";
import { Card } from "../components/ui/card";
import { ActivityList } from "../components/overview/activity-list";
import { QuickStartCard } from "../components/overview/quick-start-card";
import { StatCard } from "../components/overview/stat-card";

const stats = [["Knowledge sources", "24", "+12%", FileText], ["Active conversations", "86", "+8.4%", MessageSquare], ["Team members", "12", "+2", Users]] as const;

export function Overview() {
  return <div className="space-y-8"><section className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end"><div><p className="text-sm text-muted-foreground">Wednesday, December 16, 2026</p><h1 className="mt-1 text-2xl font-semibold tracking-tight md:text-3xl">Good morning, Alex.</h1><p className="mt-2 text-sm text-muted-foreground">Here&apos;s what&apos;s happening across your workspace.</p></div><Button><Plus size={16} className="mr-2" /> New conversation</Button></section><div className="grid gap-4 md:grid-cols-3">{stats.map(([label, value, change, Icon]) => <StatCard key={label} label={label} value={value} change={change} icon={Icon} />)}</div><div className="grid gap-5 lg:grid-cols-[1.35fr_.65fr]"><Card className="p-6"><div className="flex items-center justify-between"><div><h2 className="font-semibold">Quick start</h2><p className="mt-1 text-sm text-muted-foreground">Get more from your enterprise knowledge.</p></div><Sparkles size={19} className="text-primary" /></div><div className="mt-6 grid gap-3 sm:grid-cols-2"><QuickStartCard label="Ask your knowledge base" detail="Find answers across your connected sources." icon={MessageSquare} /><QuickStartCard label="Add a document" detail="Bring your team&apos;s knowledge into Nexus." icon={FileText} /><QuickStartCard label="Create an agent" detail="Build a focused assistant for your team." icon={Sparkles} /><QuickStartCard label="Review evaluations" detail="Monitor response quality over time." icon={ArrowUpRight} /></div></Card><Card className="p-6"><h2 className="font-semibold">Recent activity</h2><div className="mt-5"><ActivityList /></div></Card></div></div>;
}
