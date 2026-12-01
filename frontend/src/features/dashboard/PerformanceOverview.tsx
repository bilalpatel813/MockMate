import { Card } from "../../components/ui/Card";
import { formatScore } from "../../utils/formatScore";

export function PerformanceOverview({
  sessionsCount,
  avgScore,
}: {
  sessionsCount: number;
  avgScore: number;
}) {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
      <Card>
        <p className="text-xs text-slate-500 dark:text-slate-400">Sessions Completed</p>
        <p className="text-2xl font-extrabold mt-1">{sessionsCount}</p>
      </Card>
      <Card>
        <p className="text-xs text-slate-500 dark:text-slate-400">Average Score</p>
        <p className="text-2xl font-extrabold mt-1 text-violet-600 dark:text-violet-400">
          {formatScore(avgScore)}
        </p>
      </Card>
      <Card>
        <p className="text-xs text-slate-500 dark:text-slate-400">Readiness Status</p>
        <p className="text-lg font-bold mt-1.5">
          {avgScore >= 75 ? "Interview Ready" : "Steady Progress"}
        </p>
      </Card>
    </div>
  );
}