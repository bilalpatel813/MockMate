import { Card } from "../../components/ui/Card";

export function TextAnswer({
  value,
  onChange,
  placeholder = "Type your structured answer here...",
}: {
  value: string;
  onChange: (val: string) => void;
  placeholder?: string;
}) {
  return (
    <Card>
      <textarea
        rows={5}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        className="w-full rounded-xl border border-violet-200 bg-white p-3.5 text-sm text-slate-900 focus:border-violet-500 focus:outline-none dark:border-white/15 dark:bg-[#080614] dark:text-white"
      />
    </Card>
  );
}