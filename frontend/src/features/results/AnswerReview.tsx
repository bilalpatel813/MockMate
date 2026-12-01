import { Card } from "../../components/ui/Card";
import type { AnswerEvaluation } from "../../types/interview";

export function AnswerReview({ evaluations }: { evaluations: AnswerEvaluation[] }) {
  return (
    <Card className="space-y-3">
      <h3 className="text-sm font-bold">Answer Review</h3>
      {evaluations.length === 0 ? (
        <p className="text-xs text-slate-500">No answers recorded in this session.</p>
      ) : (
        <div className="space-y-3">
          {evaluations.map((ev, i) => (
            <div
              key={`${ev.questionId}-${i}`}
              className="rounded-xl border border-violet-100 p-3 text-xs space-y-1 dark:border-white/10"
            >
              <div className="flex justify-between font-bold">
                <span>Question {i + 1}</span>
                <span className="text-violet-600 dark:text-violet-400">{ev.score}%</span>
              </div>
              <p className="text-slate-700 dark:text-slate-300">
                {ev.userAnswer || "Skipped / Empty response"}
              </p>
            </div>
          ))}
        </div>
      )}
    </Card>
  );
}