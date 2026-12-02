const ROLES = ["Python Backend Developer","Java Developer","Frontend Developer","Full Stack Developer","Data Analyst","Machine Learning Engineer","Software Engineering Intern","Custom role"];
export function TargetRoleSelector({value,onChange,customRole,onCustomRoleChange,disabled=false}:{value:string;onChange:(v:string)=>void;customRole:string;onCustomRoleChange:(v:string)=>void;disabled?:boolean}) {
 const selected=ROLES.includes(value)?value:"Custom role";
 return <section className="space-y-2">
  <label htmlFor="resume-target-role" className="text-sm font-bold">Target job role</label>
  <p className="text-xs text-slate-500">Choose the role you want to apply for. Your resume will be evaluated against this role.</p>
  <select id="resume-target-role" value={selected} disabled={disabled} onChange={e=>onChange(e.target.value==="Custom role"?"":e.target.value)} className="w-full rounded-xl border border-violet-200 bg-white px-3 py-3 text-sm text-slate-800 outline-none focus:border-violet-500 focus:ring-2 focus:ring-violet-500/15 disabled:opacity-60 dark:border-white/15 dark:bg-[#120e26] dark:text-slate-100">
   {ROLES.map(role=><option key={role} value={role}>{role}</option>)}
  </select>
  {!value && <input value={customRole} onChange={e=>onCustomRoleChange(e.target.value)} disabled={disabled} maxLength={100} placeholder="Enter your target role" aria-label="Custom target job role" className="w-full rounded-xl border border-violet-200 bg-white px-3 py-3 text-sm outline-none focus:border-violet-500 dark:border-white/15 dark:bg-[#120e26] dark:text-slate-100"/>}
 </section>;
}