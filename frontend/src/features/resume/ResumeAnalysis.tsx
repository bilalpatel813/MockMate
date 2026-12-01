import { useState } from "react";
import { DashboardLayout } from "../../components/layout/DashboardLayout";
import { Button } from "../../components/ui/Button";
import { ResumeUpload } from "./ResumeUpload";
import { ResumeAnalysisCard } from "./ResumeAnalysisCard";
import { resumeService } from "../../services/resumeService";
import type { ResumeAnalysisResult } from "../../types/resume";

export function ResumeAnalysis() {
  const [fileName, setFileName] = useState("candidate_resume.pdf");
  const [result, setResult] = useState<ResumeAnalysisResult>(() =>
    resumeService.analyzeResume("candidate_resume.pdf")
  );

  const handleAnalyze = () => {
    setResult(resumeService.analyzeResume(fileName));
  };

  return (
    <DashboardLayout>
      <div className="space-y-5">
        <div>
          <h1 className="text-2xl font-extrabold">Resume Analyzer</h1>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            Check skill alignment and get actionable resume improvements.
          </p>
        </div>

        <ResumeUpload
          fileName={fileName}
          onSelectFile={(name) => {
            setFileName(name);
            setResult(resumeService.analyzeResume(name));
          }}
        />

        <Button type="button" onClick={handleAnalyze}>
          Run Resume Analysis
        </Button>

        <ResumeAnalysisCard analysis={result} />
      </div>
    </DashboardLayout>
  );
}

export default ResumeAnalysis;