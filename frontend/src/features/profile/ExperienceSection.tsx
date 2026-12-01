import { Card } from "../../components/ui/Card";
import type { ExperienceItem } from "../../types/profile";

export function ExperienceSection({ items }: { items: ExperienceItem[] }) {
  return (
    <Card className="space-y-2.5">
      <h3 className="text-sm font-bold">Experience & Projects</h3>
      {items.map((exp) => (
        <div key={exp.id} className="text-xs space-y-0.5">
          <p className="font-bold">{exp.title}</p>
          <p className="text-slate-500 dark:text-slate-400">
            {exp.company} · {exp.duration}
          </p>
          <p className="text-slate-700 dark:text-slate-300 pt-0.5">{exp.summary}</p>
        </div>
      ))}
    </Card>
  );
}