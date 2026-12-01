import { Card } from "../../components/ui/Card";

export function WelcomeSection({ name }: { name: string }) {
  return (
    <Card className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
      <div>
        <p className="text-xs font-bold uppercase tracking-wider text-violet-600 dark:text-violet-400">
          Candidate Workspace
        </p>
        <h1 className="text-2xl font-extrabold mt-0.5">Welcome back, {name}</h1>
      </div>
    </Card>
  );
}