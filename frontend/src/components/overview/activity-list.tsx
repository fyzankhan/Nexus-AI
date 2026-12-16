const activities = ["Product documentation indexed", "New team member joined", "Support agent updated"];

export function ActivityList() {
  return <div className="space-y-5">{activities.map((item, index) => <div className="flex gap-3" key={item}><div className="mt-1 h-2 w-2 rounded-full bg-primary" /><div><div className="text-sm">{item}</div><div className="mt-1 text-xs text-muted-foreground">{index + 1} hour{index ? "s" : ""} ago</div></div></div>)}</div>;
}
