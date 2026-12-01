import { Card } from "../../components/ui/Card";

export function StrengthsAndWeaknesses({
  strengths,
  weaknesses,
}: {
  strengths: string[];
  weaknesses: string[];
}) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
      <Card className="space-y-2">
        <h3 className="text-sm font-bold text-emerald-700 dark:text-emerald-400">
          Key Strengths
        </h3>
        <ul className="list-disc pl-4 text-xs space-y-1 text-slate-700 dark:text-slate-300">
          {strengths.length === 0 && <li>No strengths provided.</li>}
          {strengths.map((s) => (
            <li key={s}>{s}</li>
          ))}
        </ul>
      </Card>

      <Card className="space-y-2">
        <h3 className="text-sm font-bold text-amber-700 dark:text-amber-400">
          Areas to Improve
        </h3>
        <ul className="list-disc pl-4 text-xs space-y-1 text-slate-700 dark:text-slate-300">
          {weaknesses.length === 0 && <li>No areas for improvement provided.</li>}
          {weaknesses.map((w) => (
            <li key={w}>{w}</li>
          ))}
        </ul>
      </Card>
    </div>
  );
}
