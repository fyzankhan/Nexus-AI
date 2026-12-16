import { Construction } from "lucide-react";
import { Card } from "../components/ui/card";
export function Placeholder({
  title,
  description,
}: {
  title: string;
  description: string;
}) {
  return (
    <div className="flex min-h-[60vh] items-center justify-center">
      <Card className="max-w-md p-8 text-center">
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-primary/10 text-primary">
          <Construction size={22} />
        </div>
        <h1 className="mt-5 text-xl font-semibold">{title}</h1>
        <p className="mt-2 text-sm leading-6 text-muted-foreground">
          {description}
        </p>
        <div className="mt-5 inline-flex rounded-full bg-muted px-3 py-1 text-xs text-muted-foreground">
          Coming in a future phase
        </div>
      </Card>
    </div>
  );
}
