import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { ArrowRight } from "lucide-react";
import { PublicNavbar } from "../../components/layout/PublicNavbar";
import { PublicFooter } from "../../components/layout/PublicFooter";
import { Card } from "../../components/ui/Card";
import { Button } from "../../components/ui/Button";
import { RoleSelector } from "./RoleSelector";
import { ExperienceSelector } from "./ExperienceSelector";
import { InterviewModeSelector } from "./InterviewModeSelector";
import { InterviewPreview } from "./InterviewPreview";
import type { ExperienceLevel, InterviewConfig, InterviewMode } from "../../types/interview";
import { DEFAULT_QUESTION_COUNT, TARGET_ROLES } from "../../utils/constants";

export function InterviewSetupPage() {
  const navigate = useNavigate();
  const [role, setRole] = useState<string>(TARGET_ROLES[0]);
  const [experience, setExperience] = useState<ExperienceLevel>("Entry-Level");
  const [mode, setMode] = useState<InterviewMode>("text");
  const [questionCount, setQuestionCount] = useState<number>(DEFAULT_QUESTION_COUNT);

  const config: InterviewConfig = {
    role,
    experience,
    mode,
    questionCount,
  };

  const handleStart = (e: React.FormEvent) => {
    e.preventDefault();
    const sessionId = `session-${Date.now()}`;
    navigate(`/interview/room/${sessionId}`, { state: { config } });
  };

  return (
    <div className="min-h-screen bg-[#f6f5ff] text-slate-900 dark:bg-[#080614] dark:text-white flex flex-col">
      <PublicNavbar />
      <main className="mx-auto w-full max-w-4xl flex-1 px-4 py-10 space-y-6">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold">Mock Interview Setup</h1>
          <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">
            Configure your role, difficulty level, mode, and question count.
          </p>
        </div>

        <form onSubmit={handleStart} className="space-y-5">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <RoleSelector value={role} onChange={setRole} />
            <ExperienceSelector value={experience} onChange={setExperience} />
          </div>

          <InterviewModeSelector value={mode} onChange={setMode} />

          <Card className="space-y-2">
            <div className="flex items-center justify-between text-xs font-bold">
              <span>4. Number of Questions</span>
              <span className="text-violet-600 dark:text-violet-400">{questionCount} Questions</span>
            </div>
            <input
              type="range"
              min={1}
              max={5}
              value={questionCount}
              onChange={(e) => setQuestionCount(Number(e.target.value))}
              className="w-full accent-violet-600"
            />
          </Card>

          <InterviewPreview config={config} />

          <Button type="submit" className="w-full py-3">
            Start Interview Session
            <ArrowRight className="h-4 w-4" />
          </Button>
        </form>
      </main>
      <PublicFooter />
    </div>
  );
}

export default InterviewSetupPage;