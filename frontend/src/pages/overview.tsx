import {
  ArrowUpRight,
  FileText,
  MessageSquare,
  Plus,
  Sparkles,
  Users,
} from "lucide-react";
import { Button } from "../components/ui/button";
import { Card } from "../components/ui/card";
const stats = [
  ["Knowledge sources", "24", "+12%", FileText],
  ["Active conversations", "86", "+8.4%", MessageSquare],
  ["Team members", "12", "+2", Users],
] as const;
export function Overview() {
  return (
    <div className="space-y-8">
      <section className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <p className="text-sm text-muted-foreground">
            Wednesday, December 16, 2026
          </p>
          <h1 className="mt-1 text-2xl font-semibold tracking-tight md:text-3xl">
            Good morning, Alex.
          </h1>
          <p className="mt-2 text-sm text-muted-foreground">
            Here’s what’s happening across your workspace.
          </p>
        </div>
        <Button>
          <Plus size={16} className="mr-2" /> New conversation
        </Button>
      </section>
      <div className="grid gap-4 md:grid-cols-3">
        {stats.map(([label, value, change, Icon]) => (
          <Card className="p-5" key={label}>
            <div className="flex items-center justify-between">
              <div className="rounded-lg bg-primary/10 p-2 text-primary">
                <Icon size={17} />
              </div>
              <span className="text-xs font-medium text-emerald-600">
                {change}
              </span>
            </div>
            <div className="mt-5 text-2xl font-semibold">{value}</div>
            <div className="mt-1 text-sm text-muted-foreground">{label}</div>
          </Card>
        ))}
      </div>
      <div className="grid gap-5 lg:grid-cols-[1.35fr_.65fr]">
        <Card className="p-6">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="font-semibold">Quick start</h2>
              <p className="mt-1 text-sm text-muted-foreground">
                Get more from your enterprise knowledge.
              </p>
            </div>
            <Sparkles size={19} className="text-primary" />
          </div>
          <div className="mt-6 grid gap-3 sm:grid-cols-2">
            <Quick
              label="Ask your knowledge base"
              detail="Find answers across your connected sources."
              icon={MessageSquare}
            />
            <Quick
              label="Add a document"
              detail="Bring your team’s knowledge into Nexus."
              icon={FileText}
            />
            <Quick
              label="Create an agent"
              detail="Build a focused assistant for your team."
              icon={Sparkles}
            />
            <Quick
              label="Review evaluations"
              detail="Monitor response quality over time."
              icon={ArrowUpRight}
            />
          </div>
        </Card>
        <Card className="p-6">
          <h2 className="font-semibold">Recent activity</h2>
          <div className="mt-5 space-y-5">
            {[
              "Product documentation indexed",
              "New team member joined",
              "Support agent updated",
            ].map((item, i) => (
              <div className="flex gap-3" key={item}>
                <div className="mt-1 h-2 w-2 rounded-full bg-primary" />
                <div>
                  <div className="text-sm">{item}</div>
                  <div className="mt-1 text-xs text-muted-foreground">
                    {i + 1} hour{i ? "s" : ""} ago
                  </div>
                </div>
              </div>
            ))}
          </div>
        </Card>
      </div>
    </div>
  );
}
function Quick({
  label,
  detail,
  icon: Icon,
}: {
  label: string;
  detail: string;
  icon: typeof MessageSquare;
}) {
  return (
    <button className="group rounded-lg border border-border p-4 text-left transition-colors hover:border-primary/40 hover:bg-primary/[.03]">
      <Icon size={17} className="text-primary" />
      <div className="mt-4 text-sm font-medium group-hover:text-primary">
        {label}
      </div>
      <div className="mt-1 text-xs leading-5 text-muted-foreground">
        {detail}
      </div>
    </button>
  );
}
