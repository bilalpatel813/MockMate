import { useEffect,useState } from "react";
import { useSearchParams } from "react-router-dom";
import { FileText,Sparkles } from "lucide-react";
import { DashboardLayout } from "../../components/layout/DashboardLayout";
import { Button } from "../../components/ui/Button";
import { ResumeUpload } from "./ResumeUpload";
import { ResumeAnalysisCard } from "./ResumeAnalysisCard";
import { TargetRoleSelector } from "./TargetRoleSelector";
import { resumeService } from "../../services/resumeService";
import { errorMessage } from "../authentication/authService";
import type { Resume } from "../../types/resume";
const DEFAULT_ROLE="Python Backend Developer";
export function ResumeAnalysis() {
 const [params,setParams]=useSearchParams();const resumeId=params.get("id");
 const [file,setFile]=useState<File|null>(null);const [resume,setResume]=useState<Resume|null>(null);
 const [targetRole,setTargetRole]=useState(DEFAULT_ROLE);const [customRole,setCustomRole]=useState("");
 const [error,setError]=useState("");const [busy,setBusy]=useState(false);
 useEffect(()=>{if(!resumeId)return;let active=true;resumeService.getAnalysis(resumeId).then(v=>{if(active)setResume(v)}).catch((e:unknown)=>{if(active)setError(errorMessage(e))});return()=>{active=false}},[resumeId]);
 const selectedRole=targetRole||customRole.trim();
 const upload=async()=>{if(!file)return;if(!file.name.toLowerCase().endsWith(".pdf")||file.type!=="application/pdf"){setError("Choose a PDF file.");return}if(file.size>5*1024*1024){setError("The PDF must be no larger than 5 MiB.");return}if(!selectedRole){setError("Choose or enter your target job role.");return}setBusy(true);setError("");try{const result=await resumeService.upload(file,selectedRole);setResume(result);setParams({id:result.id})}catch(e){setError(errorMessage(e))}finally{setBusy(false)}};
 const update=async(retry:boolean)=>{if(!resume)return;setBusy(true);setError("");try{setResume(await(retry?resumeService.analyze(resume.id):resumeService.getAnalysis(resume.id)))}catch(e){setError(errorMessage(e))}finally{setBusy(false)}};
 return <DashboardLayout><div className="mx-auto w-full max-w-5xl space-y-5 sm:space-y-6">
  <header className="space-y-1"><div className="flex items-center gap-2"><div className="flex h-9 w-9 items-center justify-center rounded-xl bg-violet-100 text-violet-700 dark:bg-violet-400/15 dark:text-violet-300"><FileText className="h-5 w-5"/></div><h1 className="text-2xl font-extrabold tracking-tight">Resume Analyzer</h1></div><p className="max-w-2xl text-sm leading-relaxed text-slate-500">Get role-specific feedback, skill gaps and a practical improvement plan—not just extracted resume details.</p></header>
  <section className="rounded-2xl border border-violet-100 bg-white p-4 shadow-sm dark:border-white/10 dark:bg-[#120e26] sm:p-5"><div className="mb-4 flex items-start gap-3"><div className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-violet-100 text-violet-700 dark:bg-violet-400/15 dark:text-violet-300"><Sparkles className="h-4 w-4"/></div><div><h2 className="text-sm font-bold">Get a targeted resume assessment</h2><p className="mt-1 text-xs leading-relaxed text-slate-500">Select the role you are preparing for, then upload your PDF.</p></div></div><div className="space-y-4"><TargetRoleSelector value={targetRole} onChange={setTargetRole} customRole={customRole} onCustomRoleChange={setCustomRole} disabled={busy}/><ResumeUpload file={file} onSelectFile={setFile} disabled={busy}/><Button type="button" onClick={()=>void upload()} disabled={!file||!selectedRole||busy} className="w-full sm:w-auto">{busy?"Analyzing...":"Upload and Analyze"}</Button></div></section>
  {error&&<p role="alert" className="rounded-xl border border-rose-200 bg-rose-50 p-3 text-sm text-rose-700 dark:border-rose-400/20 dark:bg-rose-400/5 dark:text-rose-300">{error}</p>}
  {resume&&<section className="space-y-3"><div className="flex flex-wrap items-center justify-between gap-2"><div><h2 className="text-base font-bold">Analysis result</h2><p role="status" className="mt-1 text-xs text-slate-500">Status: <span className="font-semibold capitalize text-slate-700 dark:text-slate-300">{resume.processing_status}</span>{resume.analysis?.error_code?` (${resume.analysis.error_code})`:""}</p></div><span className="text-[11px] text-slate-500">Bookmark this page to return to this report.</span></div>
   {resume.processing_status==="completed"&&resume.analysis&&<ResumeAnalysisCard analysis={resume.analysis}/>}
   {resume.processing_status==="failed"&&<div className="rounded-xl border border-rose-200 p-4 dark:border-rose-400/20"><p className="mb-3 text-sm text-rose-700 dark:text-rose-300">The analysis could not be completed.</p><Button onClick={()=>void update(true)} disabled={busy}>Retry analysis</Button></div>}
   {(resume.processing_status==="pending"||resume.processing_status==="processing")&&<div className="rounded-xl border border-violet-100 p-4 dark:border-white/10"><p className="mb-3 text-sm text-slate-600 dark:text-slate-300">Your resume is being analyzed. Check again in a moment.</p><Button variant="secondary" onClick={()=>void update(false)} disabled={busy}>Check status</Button></div>}
  </section>}
 </div></DashboardLayout>;
}
export default ResumeAnalysis;
