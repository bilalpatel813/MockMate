import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { DashboardLayout } from "../../components/layout/DashboardLayout";
import { Button } from "../../components/ui/Button";
import { ResumeUpload } from "./ResumeUpload";
import { ResumeAnalysisCard } from "./ResumeAnalysisCard";
import { resumeService } from "../../services/resumeService";
import { errorMessage } from "../authentication/authService";
import type { Resume } from "../../types/resume";

export function ResumeAnalysis() {
  const [params, setParams] = useSearchParams();
  const resumeId = params.get("id");
  const [file, setFile] = useState<File | null>(null);
  const [resume, setResume] = useState<Resume | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!resumeId) return;
    let active = true;
    resumeService.getAnalysis(resumeId).then((value) => { if (active) setResume(value); }).catch((err: unknown) => { if (active) setError(errorMessage(err)); });
    return () => { active = false; };
  }, [resumeId]);

  const upload = async () => {
    if (!file) return;
    if (!file.name.toLowerCase().endsWith(".pdf") || file.type !== "application/pdf") { setError("Choose a PDF file."); return; }
    if (file.size > 5 * 1024 * 1024) { setError("The PDF must be no larger than 5 MiB."); return; }
    setBusy(true); setError("");
    try {
      const result = await resumeService.upload(file);
      setResume(result); setParams({ id: result.id });
    } catch (err) { setError(errorMessage(err)); }
    finally { setBusy(false); }
  };
  const update = async (retry: boolean) => {
    if (!resume) return;
    setBusy(true); setError("");
    try { setResume(await (retry ? resumeService.analyze(resume.id) : resumeService.getAnalysis(resume.id))); }
    catch (err) { setError(errorMessage(err)); }
    finally { setBusy(false); }
  };

  return <DashboardLayout><div className="space-y-5">
    <div><h1 className="text-2xl font-extrabold">Resume Analyzer</h1><p className="text-xs text-slate-500 mt-1">Upload a PDF to analyze your resume.</p></div>
    <ResumeUpload file={file} onSelectFile={setFile} disabled={busy} />
    <Button type="button" onClick={() => void upload()} disabled={!file || busy}>{busy ? "Working..." : "Upload and Analyze"}</Button>
    {error && <p role="alert" className="text-sm text-rose-600">{error}</p>}
    {resume && <div className="space-y-3">
      <p role="status" className="text-sm">Analysis status: {resume.processing_status}{resume.analysis?.error_code ? ` (${resume.analysis.error_code})` : ""}</p>
      <p className="text-xs text-slate-500">Bookmark this page to return to this analysis. The server does not provide a resume list.</p>
      {resume.processing_status === "completed" && resume.analysis && <ResumeAnalysisCard analysis={resume.analysis} />}
      {resume.processing_status === "failed" && <Button onClick={() => void update(true)} disabled={busy}>Retry analysis</Button>}
      {(resume.processing_status === "pending" || resume.processing_status === "processing") && <Button onClick={() => void update(false)} disabled={busy}>Check status</Button>}
    </div>}
  </div></DashboardLayout>;
}

export default ResumeAnalysis;
