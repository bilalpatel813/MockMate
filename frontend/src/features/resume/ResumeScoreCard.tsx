import { ProgressBar } from "../../components/ui/ProgressBar";
const LABELS:Record<string,string>={technical_skills:"Technical skills",projects:"Projects",experience:"Experience",education:"Education",ats_quality:"ATS quality"};
export function ResumeScoreCard({score,breakdown,targetRole}:{score:number;breakdown?:Record<string,number>;targetRole?:string}) {
 const safe=Math.max(0,Math.min(100,Math.round(score)));
 const entries=Object.entries(breakdown??{}).filter(([,v])=>Number.isFinite(v));
 return <section className="rounded-2xl border border-violet-200 bg-gradient-to-br from-violet-50 to-indigo-50 p-4 shadow-sm dark:border-violet-400/20 dark:from-violet-950/40 dark:to-[#17112d] sm:p-5">
  <div className="flex flex-wrap items-start justify-between gap-3"><div><h3 className="text-sm font-bold">Resume readiness score</h3>{targetRole&&<p className="mt-1 text-xs text-slate-500">Evaluated for {targetRole}</p>}</div><div className="text-right"><div className="text-3xl font-extrabold text-violet-700 dark:text-violet-300">{safe}<span className="text-base text-slate-500">/100</span></div><p className="text-[11px] text-slate-500">AI assessment</p></div></div>
  <div className="mt-4"><ProgressBar value={safe}/></div>
  {entries.length>0&&<div className="mt-5 grid grid-cols-1 gap-3 sm:grid-cols-2">{entries.map(([key,value])=>{const n=Math.max(0,Math.min(100,Math.round(value)));return <div key={key} className="rounded-xl border border-white/80 bg-white/75 p-3 dark:border-white/10 dark:bg-white/5"><div className="mb-2 flex justify-between gap-2 text-xs"><span className="font-semibold capitalize text-slate-700 dark:text-slate-200">{LABELS[key]??key.replaceAll("_"," ")}</span><b className="text-violet-700 dark:text-violet-300">{n}%</b></div><ProgressBar value={n}/></div>})}</div>}
  <p className="mt-4 text-xs leading-relaxed text-slate-500">Use this score as guidance, not as a prediction of hiring outcomes.</p>
 </section>;
}