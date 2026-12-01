import { Card } from "../../components/ui/Card";
import type { EducationItem } from "../../types/profile";

export function EducationDetails({ items }: { items: EducationItem[] }) {
  return (
    <Card className="space-y-2.5">
      <h3 className="text-sm font-bold">Education</h3>
      {items.map((item) => (
        <div key={item.id} className="text-xs space-y-0.5">
          <p className="font-bold">{item.degree}</p>
          <p className="text-slate-600 dark:text-slate-400">
            {item.institution} · {item.year}
          </p>
        </div>
      ))}
    </Card>
  );
}