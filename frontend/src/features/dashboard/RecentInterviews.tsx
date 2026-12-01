import { useNavigate } from "react-router-dom";
import { Card } from "../../components/ui/Card";
import { Button } from "../../components/ui/Button";
import type { InterviewReport } from "../../types/report";
import { formatDate } from "../../utils/formatDate";
import { formatScore } from "../../utils/formatScore";

export function RecentInterviews({ reports }: { reports: InterviewReport[] }) {
  const navigate = useNavigate();

  return (
    <Card className="space-y-3">
      <h2 className="text-sm font-bold">Recent Interviews</h2>
      {reports.length === 0 ? (
        <p className="text-xs text-slate-500 dark:text-slate-400">
          No sessions recorded yet. Start a mock interview to see results here.
        </p>
      ) : (
        <div className="space-y-2.5">
          {reports.map((r) => (
            <div
              key={r.sessionId}
              className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-violet-100 p-3 text-xs dark:border-white/10"
            >
              <div>
                <p className="font-bold">{r.config.role}</p>
                <p className="text-slate-500 dark:text-slate-400">
                  {formatDate(r.createdAt)} · {r.config.mode.toUpperCase()}
                </p>
              </div>
              <div className="flex items-center gap-3">
                <span className="font-bold text-violet-600 dark:text-violet-400">
                  {formatScore(r.overallScore)}
                </span>
                <Button
                  variant="outline"
                  className="px-3 py-1.5 text-xs"
                  onClick={() => navigate(`/results/${r.sessionId}`, { state: { report: r } })}
                >
                  View Report
                </Button>
              </div>
            </div>
          ))}
        </div>
      )}
    </Card>
  );
}