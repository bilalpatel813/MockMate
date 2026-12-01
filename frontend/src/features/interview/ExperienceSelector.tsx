import { Card } from "../../components/ui/Card";
import type { ExperienceLevel } from "../../types/interview";
import { EXPERIENCE_LEVELS } from "../../utils/constants";

export function ExperienceSelector({
  value,
  onChange,
}: {
  value: ExperienceLevel;
  onChange: (level: ExperienceLevel) => void;
}) {
  return (
    <Card className="space-y-3">
      <h2 className="text-sm font-bold">2. Experience Level</h2>
      <div className="grid grid-cols-3 gap-2">
        {EXPERIENCE_LEVELS.map((level) => (
          <button
            key={level}
            type="button"
            onClick={() => onChange(level)}
            className={`rounded-xl border px-2 py-2.5 text-xs font-semibold transition cursor-pointer ${
              value === level
                ? "border-violet-600 bg-violet-600 text-white"
                : "border-violet-200 bg-violet-50/50 text-slate-700 hover:bg-violet-100/70 dark:border-white/10 dark:bg-white/5 dark:text-slate-300"
            }`}
          >
            {level}
          </button>
        ))}
      </div>
    </Card>
  );
}