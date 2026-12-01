import { useState } from "react";
import type { FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { ArrowRight } from "lucide-react";
import { PublicNavbar } from "../../components/layout/PublicNavbar";
import { PublicFooter } from "../../components/layout/PublicFooter";
import { Card } from "../../components/ui/Card";
import { Button } from "../../components/ui/Button";
import { interviewError, interviewService } from "../../services/interviewService";
import type { InterviewConfig } from "../../services/interviewService";

const roles = ["Python Developer", "Java Developer", "Frontend Developer", "Backend Developer", "Full Stack Developer", "Data Analyst", "Machine Learning Engineer", "Custom"];
const inputClass = "w-full rounded-xl border border-violet-200 bg-white px-3.5 py-2.5 text-sm text-slate-900 focus:border-violet-500 focus:outline-none dark:border-white/15 dark:bg-[#080614] dark:text-white";

export function InterviewSetupPage() {
  const navigate = useNavigate();
  const [config, setConfig] = useState<InterviewConfig>({
    role: roles[0], custom_role: "", experience_level: "FRESHER", interview_mode: "TEXT",
    category: "TECHNICAL", difficulty: "BEGINNER", total_questions: 5,
  });
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function handleCreate(event: FormEvent) {
    event.preventDefault();
    if (busy) return;
    setBusy(true);
    setError("");
    try {
      const interview = await interviewService.create({ ...config, custom_role: config.role === "Custom" ? config.custom_role?.trim() : "" });
      navigate(`/interview/room/${interview.id}`);
    } catch (err) {
      setError(interviewError(err));
      setBusy(false);
    }
  }

  return (
    <div className="min-h-screen bg-[#f6f5ff] text-slate-900 dark:bg-[#080614] dark:text-white flex flex-col">
      <PublicNavbar />
      <main className="mx-auto w-full max-w-4xl flex-1 px-4 py-10 space-y-6">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold">Mock Interview Setup</h1>
          <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">Choose your interview settings. Questions are generated after creation.</p>
        </div>
        <form onSubmit={handleCreate} className="space-y-5">
          <Card className="grid gap-5 sm:grid-cols-2">
            <label className="space-y-2 text-sm font-bold">Target role
              <select className={inputClass} value={config.role} onChange={(e) => setConfig({ ...config, role: e.target.value })}>
                {roles.map((role) => <option key={role} value={role}>{role}</option>)}
              </select>
            </label>
            {config.role === "Custom" && <label className="space-y-2 text-sm font-bold">Custom role
              <input className={inputClass} value={config.custom_role} required maxLength={120} onChange={(e) => setConfig({ ...config, custom_role: e.target.value })} />
            </label>}
            <label className="space-y-2 text-sm font-bold">Experience level
              <select className={inputClass} value={config.experience_level} onChange={(e) => setConfig({ ...config, experience_level: e.target.value })}>
                <option value="FRESHER">Fresher</option><option value="STUDENT">Student</option><option value="0-1">0-1 years</option><option value="1-3">1-3 years</option><option value="3+">3+ years</option>
              </select>
            </label>
            <label className="space-y-2 text-sm font-bold">Interview mode
              <select className={inputClass} value={config.interview_mode} onChange={(e) => setConfig({ ...config, interview_mode: e.target.value as InterviewConfig["interview_mode"] })}>
                <option value="TEXT">Text</option><option value="MCQ">Multiple choice</option>
              </select>
            </label>
            <label className="space-y-2 text-sm font-bold">Category
              <select className={inputClass} value={config.category} onChange={(e) => setConfig({ ...config, category: e.target.value })}>
                <option value="TECHNICAL">Technical</option><option value="HR">HR</option><option value="MIXED">Mixed</option>
              </select>
            </label>
            <label className="space-y-2 text-sm font-bold">Difficulty
              <select className={inputClass} value={config.difficulty} onChange={(e) => setConfig({ ...config, difficulty: e.target.value })}>
                <option value="BEGINNER">Beginner</option><option value="INTERMEDIATE">Intermediate</option><option value="ADVANCED">Advanced</option>
              </select>
            </label>
            <label className="space-y-2 text-sm font-bold">Number of questions
              <select className={inputClass} value={config.total_questions} onChange={(e) => setConfig({ ...config, total_questions: Number(e.target.value) })}>
                {[5, 10, 15].map((count) => <option key={count} value={count}>{count}</option>)}
              </select>
            </label>
          </Card>
          <p className="text-xs text-slate-600 dark:text-slate-400">Question generation uses your profile and sends it to the AI provider. Voice interviews are not supported.</p>
          {error && <p role="alert" className="text-sm text-red-600 dark:text-red-400">{error}</p>}
          <Button type="submit" className="w-full py-3" disabled={busy}>{busy ? "Creating interview..." : "Create Interview"}<ArrowRight className="h-4 w-4" /></Button>
        </form>
      </main>
      <PublicFooter />
    </div>
  );
}

export default InterviewSetupPage;
