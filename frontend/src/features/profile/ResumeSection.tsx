import { FileText } from "lucide-react";
import { Card } from "../../components/ui/Card";

export function ResumeSection({ fileName }: { fileName?: string }) {
  return (
    <Card className="flex items-center justify-between gap-3">
      <div className="flex items-center gap-2.5">
        <FileText className="h-5 w-5 text-violet-600 dark:text-violet-400" />
        <div>
          <p className="text-sm font-bold">Active Resume</p>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            {fileName || "No resume uploaded"}
          </p>
        </div>
      </div>
    </Card>
  );
}