import { Card } from "../../components/ui/Card";
import type { InterviewMode } from "../../types/interview";
import { INTERVIEW_MODES } from "../../utils/constants";

export function InterviewModeSelector({
  value,
  onChange,
}: {
  value: InterviewMode;
  onChange: (mode: InterviewMode) => void;
}) {
  return (
    <Card className="space-y-3">
      <h2 className="text-sm font-bold">3. Interview Mode</h2>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        {INTERVIEW_MODES.map((m) => (
          <button
            key={m.id}
            type="button"
            onClick={() => onChange(m.id)}
            className={`rounded-xl border p-4 text-left transition cursor-pointer ${
              value === m.id
                ? "border-violet-600 bg-violet-500/10"
                : "border-violet-200 bg-white hover:bg-violet-50/50 dark:border-white/10 dark:bg-[#080614]"
            }`}
          >
            <div className="text-sm font-bold">{m.label}</div>
            <div className="text-xs text-slate-600 dark:text-slate-400 mt-1">
              {m.description}
            </div>
          </button>
        ))}
      </div>
    </Card>
  );
}