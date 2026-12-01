import { Link, useNavigate } from "react-router-dom";
import { Card } from "../../components/ui/Card";
import { Button } from "../../components/ui/Button";
import type { ScoredInterview } from "../../services/analyticsService";
import { formatDate } from "../../utils/formatDate";
import { formatScore } from "../../utils/formatScore";

export function RecentInterviews({ interviews }: { interviews: ScoredInterview[] }) {
  const navigate = useNavigate();

  return (
    <Card className="space-y-3">
      <div className="flex items-center justify-between gap-2"><h2 className="text-sm font-bold">Recent Interviews</h2><Link className="text-xs font-semibold text-violet-600 underline" to="/history">View history</Link></div>
      {interviews.length === 0 ? (
        <p className="text-xs text-slate-500 dark:text-slate-400">
          No sessions recorded yet. Start a mock interview to see results here.
        </p>
      ) : (
        <div className="space-y-2.5">
          {interviews.map((r) => (
            <div
              key={r.id}
              className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-violet-100 p-3 text-xs dark:border-white/10"
            >
              <div>
                <p className="font-bold">{r.custom_role || r.role}</p>
                <p className="text-slate-500 dark:text-slate-400">
                  {r.completed_at ? formatDate(r.completed_at) : "Date unavailable"} · {r.interview_mode}
                </p>
              </div>
              <div className="flex items-center gap-3">
                <span className="font-bold text-violet-600 dark:text-violet-400">
                  {r.percentage === null ? "--" : formatScore(r.percentage)}
                </span>
                <Button
                  variant="outline"
                  className="px-3 py-1.5 text-xs"
                  onClick={() => navigate(`/results/${r.id}`)}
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
