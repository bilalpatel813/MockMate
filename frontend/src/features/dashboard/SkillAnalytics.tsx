import { Card } from "../../components/ui/Card";
import { ProgressBar } from "../../components/ui/ProgressBar";

export function SkillAnalytics({ categories }: { categories: { category: string; percentage: number }[] }) {
  return (
    <Card className="space-y-3">
      <h2 className="text-sm font-bold">Category Performance</h2>
      {categories.length === 0 && <p className="text-xs text-slate-500 dark:text-slate-400">No category scores available yet.</p>}
      {categories.map((s) => (
        <div key={s.category} className="space-y-1">
          <div className="flex justify-between text-xs font-semibold">
            <span>{s.category}</span>
            <span>{s.percentage}%</span>
          </div>
          <ProgressBar value={s.percentage} />
        </div>
      ))}
    </Card>
  );
}
