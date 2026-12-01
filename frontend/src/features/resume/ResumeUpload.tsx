import { UploadCloud } from "lucide-react";
import { Card } from "../../components/ui/Card";

export function ResumeUpload({
  fileName,
  onSelectFile,
}: {
  fileName: string;
  onSelectFile: (name: string) => void;
}) {
  return (
    <Card className="space-y-3">
      <h2 className="text-sm font-bold">Upload Resume (PDF / DOC / TXT)</h2>
      <label className="flex flex-col items-center justify-center gap-2 rounded-xl border border-dashed border-violet-300 bg-violet-50/40 p-6 text-center cursor-pointer dark:border-white/20 dark:bg-white/5">
        <UploadCloud className="h-7 w-7 text-violet-600 dark:text-violet-400" />
        <span className="text-xs font-semibold">
          {fileName ? `Selected: ${fileName}` : "Click to choose a resume file"}
        </span>
        <input
          type="file"
          accept=".pdf,.doc,.docx,.txt"
          className="hidden"
          onChange={(e) => {
            const f = e.target.files?.[0];
            if (f) onSelectFile(f.name);
          }}
        />
      </label>
    </Card>
  );
}