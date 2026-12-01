import { Card } from "../../components/ui/Card";

export function MCQQuestion({
  options,
  selected,
  onSelect,
}: {
  options: string[];
  selected: string;
  onSelect: (option: string) => void;
}) {
  return (
    <Card className="space-y-2.5">
      {options.map((opt) => (
        <button
          key={opt}
          type="button"
          onClick={() => onSelect(opt)}
          className={`w-full rounded-xl border p-3.5 text-left text-sm transition cursor-pointer ${
            selected === opt
              ? "border-violet-600 bg-violet-600/10 font-semibold text-violet-700 dark:text-violet-300"
              : "border-violet-200 hover:bg-violet-50/70 dark:border-white/10 dark:hover:bg-white/5"
          }`}
        >
          {opt}
        </button>
      ))}
    </Card>
  );
}