import { useNavigate } from "react-router-dom";
import { ArrowRight, Brain, CheckCircle2, Play, Sparkles } from "lucide-react";
import { Badge } from "../../components/ui/Badge";
import { Button } from "../../components/ui/Button";

export function HeroSection({ onWatchDemo }: { onWatchDemo: () => void }) {
  const navigate = useNavigate();

  return (
    <section className="mx-auto max-w-6xl px-4 py-12 md:py-16">
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
        <div className="lg:col-span-6 space-y-5">
          <Badge>
            <Sparkles className="h-3.5 w-3.5 text-violet-500" />
            AI-Powered Interview Coach
          </Badge>

          <h1 className="text-4xl sm:text-5xl font-extrabold tracking-tight leading-[1.08]">
            Prepare. Practice.{" "}
            <span className="bg-gradient-to-r from-violet-600 to-indigo-500 bg-clip-text text-transparent dark:from-violet-400 dark:to-indigo-300">
              Improve.
            </span>
          </h1>

          <p className="text-base text-slate-600 dark:text-slate-300 max-w-xl leading-relaxed">
            Your personal AI interview platform to ace interviews with role-based
            questions, smart feedback and personalized insights.
          </p>

          <div className="flex flex-wrap items-center gap-3 pt-1">
            <Button className="rounded-full px-6 py-3" onClick={() => navigate("/interview/setup")}>
              Start Your Mock Interview
              <ArrowRight className="h-4 w-4" />
            </Button>
            <Button variant="outline" className="rounded-full px-5 py-3" onClick={onWatchDemo}>
              <Play className="h-4 w-4 text-violet-600 fill-violet-600 dark:text-violet-400 dark:fill-violet-400" />
              Watch Demo
            </Button>
          </div>
        </div>

        <div className="lg:col-span-6">
          <div className="rounded-2xl border border-violet-200/80 bg-white p-4 shadow-xl shadow-violet-500/10 dark:border-violet-500/30 dark:bg-[#120e26]">
            <div className="grid grid-cols-1 sm:grid-cols-12 gap-4 items-center rounded-xl bg-[#0b0818] p-4 text-white">
              <div className="sm:col-span-5 space-y-2">
                <div className="flex items-center gap-2 text-xs font-bold text-violet-300">
                  <Brain className="h-4 w-4 text-violet-400" />
                  <span>MockMate</span>
                </div>
                {[
                  "Resume Analysis",
                  "Interview Questions",
                  "Answer Evaluation",
                  "Final Report",
                ].map((label) => (
                  <div
                    key={label}
                    className="flex items-center gap-2 rounded-lg border border-white/10 bg-white/5 px-2.5 py-2 text-xs text-slate-200"
                  >
                    <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400 shrink-0" />
                    <span>{label}</span>
                  </div>
                ))}
              </div>

              <div className="sm:col-span-7 flex flex-col items-center justify-center rounded-xl border border-violet-500/20 bg-gradient-to-br from-violet-950/90 via-[#150f2e] to-[#0b0818] py-10 px-4 text-center">
                <Brain className="h-14 w-14 text-violet-400 mb-3" />
                <div className="text-xl font-bold">MockMate</div>
                <div className="text-xs text-violet-200/80 mt-1">
                  Your AI Interview Partner
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}