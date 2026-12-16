import { NavLink, Outlet, useLocation } from "react-router-dom";
import { Activity, Bot, ChevronDown, FileText, LayoutDashboard, MessageSquare, Moon, Settings, Sparkles, Sun, Target } from "lucide-react";
import { useEffect, useState } from "react";
import { Button } from "./ui/button";
import { cn } from "../lib/utils";

const navItems = [["Overview", "/", LayoutDashboard], ["Chat", "/chat", MessageSquare], ["Documents", "/documents", FileText], ["Agents", "/agents", Bot], ["Evaluation", "/evaluation", Target], ["Settings", "/settings", Settings]] as const;

export function Layout() {
  const location = useLocation();
  const [dark, setDark] = useState(() => localStorage.getItem("nexus-theme") === "dark");
  const [mobileOpen, setMobileOpen] = useState(false);
  const [apiStatus, setApiStatus] = useState<"checking" | "ok" | "unavailable">("checking");
  useEffect(() => { document.documentElement.classList.toggle("dark", dark); localStorage.setItem("nexus-theme", dark ? "dark" : "light"); }, [dark]);
  useEffect(() => {
    fetch(`${import.meta.env.VITE_API_URL ?? "http://localhost:8000"}/api/v1/health`)
      .then((response) => response.ok ? response.json() : Promise.reject())
      .then((payload: { status?: string }) => setApiStatus(payload.status === "ok" ? "ok" : "unavailable"))
      .catch(() => setApiStatus("unavailable"));
  }, []);
  const pageTitle = navItems.find(([, path]) => path === location.pathname)?.[0] ?? "Overview";
  return <div className="min-h-screen bg-background text-foreground">
    <aside className={cn("fixed inset-y-0 left-0 z-30 flex w-64 flex-col border-r border-border bg-card p-4 transition-transform md:translate-x-0", mobileOpen ? "translate-x-0" : "-translate-x-full")}>
      <div className="flex items-center gap-3 px-2 py-2"><div className="flex h-9 w-9 items-center justify-center rounded-xl bg-primary text-primary-foreground"><Sparkles size={18} /></div><div><div className="font-semibold tracking-tight">Nexus AI</div><div className="text-[11px] text-muted-foreground">Enterprise workspace</div></div></div>
      <div className="mt-8 px-2 text-[11px] font-semibold uppercase tracking-wider text-muted-foreground">Workspace</div>
      <nav className="mt-2 space-y-1">{navItems.map(([label, path, Icon]) => <NavLink key={path} to={path} onClick={() => setMobileOpen(false)} className={({ isActive }) => cn("flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition-colors", isActive ? "bg-primary/10 font-medium text-primary" : "text-muted-foreground hover:bg-black/[.04] hover:text-foreground dark:hover:bg-white/[.05]")}><Icon size={17} strokeWidth={1.8} /><span>{label}</span></NavLink>)}</nav>
      <div className="mt-auto rounded-xl border border-border bg-background p-3"><div className="flex items-center gap-2 text-xs font-medium"><span className={cn("h-2 w-2 rounded-full", apiStatus === "ok" ? "bg-emerald-500" : apiStatus === "checking" ? "bg-amber-500" : "bg-rose-500")} /> System status</div><div className="mt-1 pl-4 text-[11px] text-muted-foreground">{apiStatus === "ok" ? "All systems operational" : apiStatus === "checking" ? "Checking connection..." : "API unavailable"}</div></div>
    </aside>
    {mobileOpen && <button className="fixed inset-0 z-20 bg-black/20 md:hidden" onClick={() => setMobileOpen(false)} aria-label="Close navigation" />}
    <main className="md:pl-64"><header className="sticky top-0 z-10 flex h-16 items-center justify-between border-b border-border bg-background/90 px-4 backdrop-blur md:px-8"><div className="flex items-center gap-3"><Button variant="ghost" size="icon" className="md:hidden" onClick={() => setMobileOpen(true)}><Activity size={18} /></Button><div><div className="text-sm font-medium">{pageTitle}</div><div className="text-xs text-muted-foreground">Workspace / {pageTitle}</div></div></div><div className="flex items-center gap-2"><Button variant="ghost" size="icon" onClick={() => setDark(!dark)} aria-label="Toggle theme">{dark ? <Sun size={17} /> : <Moon size={17} />}</Button><div className="flex items-center gap-2 border-l border-border pl-3"><div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary/10 text-xs font-semibold text-primary">AT</div><div className="hidden text-left sm:block"><div className="text-xs font-medium">Alex Taylor</div><div className="text-[11px] text-muted-foreground">Admin</div></div><ChevronDown size={14} className="text-muted-foreground" /></div></div></header><div className="mx-auto max-w-7xl p-4 md:p-8"><Outlet /></div></main>
  </div>;
}
