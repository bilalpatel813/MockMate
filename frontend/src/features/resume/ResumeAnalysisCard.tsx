import { Card } from "../../components/ui/Card";
import { Badge } from "../../components/ui/Badge";
import { ProgressBar } from "../../components/ui/ProgressBar";
import type { ResumeAnalysisResult } from "../../types/resume";

export function ResumeAnalysisCard({ analysis }: { analysis: ResumeAnalysisResult }) {
  return (
    <Card className="space-y-4">
      <div className="flex items-center justify-between">
        <h3 className="text-base font-bold">ATS & Role Fit Score</h3>
        <span className="text-xl font-extrabold text-violet-600 dark:text-violet-400">
          {analysis.atsScore}%
        </span>
      </div>
      <ProgressBar value={analysis.atsScore} />
      <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
        {analysis.summary}
      </p>

      <div className="space-y-1.5">
        <p className="text-xs font-bold">Matched Skills</p>
        <div className="flex flex-wrap gap-1.5">
          {analysis.matchedSkills.map((s) => (
            <Badge key={s}>{s}</Badge>
          ))}
        </div>
      </div>

      <div className="space-y-1">
        <p className="text-xs font-bold">Suggested Improvements</p>
        <ul className="list-disc pl-4 text-xs text-slate-600 dark:text-slate-300 space-y-1">
          {analysis.suggestions.map((sug) => (
            <li key={sug}>{sug}</li>
          ))}
        </ul>
      </div>
    </Card>
  );
}