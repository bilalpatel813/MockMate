import { Card } from "../../components/ui/Card";
import { ProgressBar } from "../../components/ui/ProgressBar";

const SKILLS = [
  { name: "Frontend & UI", pct: 80 },
  { name: "Backend & APIs", pct: 74 },
  { name: "Problem Solving", pct: 78 },
];

export function SkillAnalytics() {
  return (
    <Card className="space-y-3">
      <h2 className="text-sm font-bold">Skill Analytics</h2>
      {SKILLS.map((s) => (
        <div key={s.name} className="space-y-1">
          <div className="flex justify-between text-xs font-semibold">
            <span>{s.name}</span>
            <span>{s.pct}%</span>
          </div>
          <ProgressBar value={s.pct} />
        </div>
      ))}
    </Card>
  );
}