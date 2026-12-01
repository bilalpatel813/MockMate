import { Card } from "../../components/ui/Card";
import type { InterviewConfig } from "../../types/interview";

export function InterviewPreview({ config }: { config: InterviewConfig }) {
  return (
    <Card className="flex flex-wrap items-center justify-between gap-4 text-xs">
      <div>
        <span className="text-slate-500 dark:text-slate-400">Role: </span>
        <strong className="font-bold">{config.role}</strong>
      </div>
      <div>
        <span className="text-slate-500 dark:text-slate-400">Level: </span>
        <strong className="font-bold">{config.experience}</strong>
      </div>
      <div>
        <span className="text-slate-500 dark:text-slate-400">Mode: </span>
        <strong className="font-bold uppercase">{config.mode}</strong>
      </div>
      <div>
        <span className="text-slate-500 dark:text-slate-400">Questions: </span>
        <strong className="font-bold">{config.questionCount}</strong>
      </div>
    </Card>
  );
}