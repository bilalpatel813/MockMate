import { Card } from "../../components/ui/Card";
import { formatScore } from "../../utils/formatScore";

export function PerformanceOverview({
  sessionsCount,
  avgScore,
  highestScore,
}: {
  sessionsCount: number;
  avgScore: number | null;
  highestScore: number | null;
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
          {avgScore === null ? "--" : formatScore(avgScore)}
        </p>
      </Card>
      <Card>
        <p className="text-xs text-slate-500 dark:text-slate-400">Highest Score</p>
        <p className="text-lg font-bold mt-1.5">
          {highestScore === null ? "--" : formatScore(highestScore)}
        </p>
      </Card>
    </div>
  );
}
