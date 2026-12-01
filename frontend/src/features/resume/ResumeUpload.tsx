import { UploadCloud } from "lucide-react";
import { Card } from "../../components/ui/Card";

export function ResumeUpload({ file, onSelectFile, disabled }: { file: File | null; onSelectFile: (file: File | null) => void; disabled: boolean }) {
  return <Card className="space-y-3">
    <h2 className="text-sm font-bold">Upload a PDF resume</h2>
    <p className="text-xs text-slate-500">Up to 5 MiB and 100 pages. The PDF must contain extractable text.</p>
    <label className="flex flex-col items-center gap-2 rounded-xl border border-dashed border-violet-300 bg-violet-50/40 p-6 text-center dark:border-white/20 dark:bg-white/5">
      <UploadCloud className="h-7 w-7 text-violet-600 dark:text-violet-400" />
      <span className="text-xs font-semibold">{file ? `Selected: ${file.name}` : "Choose a PDF file"}</span>
      <input type="file" accept=".pdf,application/pdf" disabled={disabled} onChange={(e) => onSelectFile(e.target.files?.[0] ?? null)} />
    </label>
  </Card>;
}
