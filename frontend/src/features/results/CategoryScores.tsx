import { Card } from "../../components/ui/Card";
import { ProgressBar } from "../../components/ui/ProgressBar";
import { formatScore } from "../../utils/formatScore";

export function CategoryScores({
  items,
}: {
  items: { category: string; score: number }[];
}) {
  return (
    <Card className="space-y-3.5">
      <h3 className="text-sm font-bold">Category Breakdown</h3>
      {items.map((c) => (
        <div key={c.category} className="space-y-1">
          <div className="flex justify-between text-xs font-semibold">
            <span>{c.category}</span>
            <span>{formatScore(c.score)}</span>
          </div>
          <ProgressBar value={c.score} />
        </div>
      ))}
    </Card>
  );
}