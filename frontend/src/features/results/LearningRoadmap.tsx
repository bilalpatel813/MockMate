import { Card } from "../../components/ui/Card";

export function LearningRoadmap({ steps }: { steps: string[] }) {
  return (
    <Card className="space-y-2">
      <h3 className="text-sm font-bold">Recommendations</h3>
      <ol className="list-decimal pl-4 text-xs space-y-1 text-slate-700 dark:text-slate-300">
        {steps.length === 0 && <li>No recommendations provided.</li>}
        {steps.map((step) => (
          <li key={step}>{step}</li>
        ))}
      </ol>
    </Card>
  );
}
