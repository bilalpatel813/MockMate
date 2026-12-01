import { Card } from "../../components/ui/Card";
import { ProgressBar } from "../../components/ui/ProgressBar";
import { formatScore } from "../../utils/formatScore";

export function OverallScore({ score, role }: { score: number; role: string }) {
  return (
    <Card className="space-y-3">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-xs font-bold uppercase tracking-wider text-violet-600 dark:text-violet-400">
            Overall Readiness
          </p>
          <h2 className="text-lg font-extrabold">{role}</h2>
        </div>
        <span className="text-3xl font-extrabold text-violet-600 dark:text-violet-400">
          {formatScore(score)}
        </span>
      </div>
      <ProgressBar value={score} />
    </Card>
  );
}