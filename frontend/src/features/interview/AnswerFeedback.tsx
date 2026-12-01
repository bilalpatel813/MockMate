import { CheckCircle2, Lightbulb } from "lucide-react";
import { Card } from "../../components/ui/Card";
import type { AnswerEvaluation } from "../../types/interview";

export function AnswerFeedback({ evaluation }: { evaluation: AnswerEvaluation }) {
  return (
    <Card className="border-emerald-500/35 bg-emerald-500/5 space-y-3">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2 text-sm font-bold text-emerald-700 dark:text-emerald-300">
          <CheckCircle2 className="h-4 w-4" />
          <span>Answer Feedback</span>
        </div>
        <span className="rounded-full bg-emerald-600/15 px-3 py-0.5 text-xs font-bold text-emerald-700 dark:text-emerald-300">
          Score: {evaluation.score}%
        </span>
      </div>

      <div className="text-xs space-y-1">
        <p className="font-bold">Strengths:</p>
        <ul className="list-disc pl-4 text-slate-600 dark:text-slate-300 space-y-0.5">
          {evaluation.strengths.map((s) => (
            <li key={s}>{s}</li>
          ))}
        </ul>
      </div>

      <div className="text-xs space-y-1">
        <p className="font-bold">How to Improve:</p>
        <ul className="list-disc pl-4 text-slate-600 dark:text-slate-300 space-y-0.5">
          {evaluation.improvements.map((imp) => (
            <li key={imp}>{imp}</li>
          ))}
        </ul>
      </div>

      <div className="rounded-xl bg-white/80 dark:bg-[#080614]/80 p-3 text-xs space-y-1">
        <div className="flex items-center gap-1.5 font-bold text-violet-600 dark:text-violet-400">
          <Lightbulb className="h-3.5 w-3.5" />
          <span>Reference Key Point</span>
        </div>
        <p className="text-slate-700 dark:text-slate-300">{evaluation.sampleAnswer}</p>
      </div>
    </Card>
  );
}