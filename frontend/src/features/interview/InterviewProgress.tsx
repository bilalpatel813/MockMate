import { ProgressBar } from "../../components/ui/ProgressBar";

export function InterviewProgress({
  current,
  total,
}: {
  current: number;
  total: number;
}) {
  const pct = total > 0 ? ((current + 1) / total) * 100 : 0;
  return (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between text-xs font-semibold">
        <span className="text-violet-600 dark:text-violet-400">
          Question {Math.min(current + 1, total)} of {total}
        </span>
        <span className="text-slate-500 dark:text-slate-400">{Math.round(pct)}%</span>
      </div>
      <ProgressBar value={pct} />
    </div>
  );
}