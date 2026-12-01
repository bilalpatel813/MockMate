import { Card } from "../../components/ui/Card";
import type { ResumeAnalysisResult } from "../../types/resume";

export function ResumeAnalysisCard({ analysis }: { analysis: ResumeAnalysisResult }) {
  const sections: [string, string[]][] = [
    ["Skills", analysis.skills], ["Education", analysis.education], ["Experience", analysis.experience],
    ["Projects", analysis.projects], ["Strengths", analysis.strengths], ["Missing skills", analysis.missing_skills],
    ["Suggested topics", analysis.suggested_topics],
  ];
  return <Card className="space-y-4">
    <h2 className="text-base font-bold">Resume Analysis</h2>
    {analysis.summary && <p className="text-sm leading-relaxed">{analysis.summary}</p>}
    {sections.map(([title, items]) => items.length > 0 && <section key={title} className="space-y-1">
      <h3 className="text-sm font-bold">{title}</h3>
      <ul className="list-disc pl-5 text-sm space-y-1">{items.map((item, index) => <li key={`${index}-${item}`}>{item}</li>)}</ul>
    </section>)}
  </Card>;
}
