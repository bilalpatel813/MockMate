import { Card } from "../../components/ui/Card";
import type { Evaluation } from "../../services/interviewService";

export function AnswerFeedback({ evaluation, maxScore }: { evaluation: Evaluation; maxScore: number }) {
  const sections = [
    ["Strengths", evaluation.strengths],
    ["Weaknesses", evaluation.weaknesses],
    ["Recommendations", evaluation.recommendations],
  ] as const;
  return (
    <Card className="border-emerald-500/35 bg-emerald-500/5 space-y-3">
      <div className="flex items-center justify-between gap-3">
        <h3 className="text-sm font-bold">Answer Feedback</h3>
        <span className="text-sm font-bold">{evaluation.score} / {maxScore}</span>
      </div>
      {sections.map(([label, items]) => items.length > 0 && <div key={label} className="text-sm space-y-1">
        <p className="font-bold">{label}</p>
        <ul className="list-disc pl-4 text-slate-600 dark:text-slate-300">{items.map((item, index) => <li key={`${index}-${item}`}>{item}</li>)}</ul>
      </div>)}
    </Card>
  );
}
