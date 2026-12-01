import { Card } from "../../components/ui/Card";

export function TextAnswer({
  value,
  onChange,
  disabled = false,
  placeholder = "Type your structured answer here...",
}: {
  value: string;
  onChange: (val: string) => void;
  disabled?: boolean;
  placeholder?: string;
}) {
  return (
    <Card>
      <textarea
        aria-label="Your answer"
        rows={5}
        maxLength={20000}
        disabled={disabled}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        className="w-full rounded-xl border border-violet-200 bg-white p-3.5 text-sm text-slate-900 focus:border-violet-500 focus:outline-none dark:border-white/15 dark:bg-[#080614] dark:text-white"
      />
    </Card>
  );
}
