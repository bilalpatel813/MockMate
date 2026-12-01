import { CheckCircle2, Laptop } from "lucide-react";
import { Card } from "../../components/ui/Card";

const POINTS = [
  "Personalized, resume-based questions",
  "Supports freshers & no-resume users",
  "Multiple interview modes (MCQ, Text, Voice)",
  "AI-powered evaluation with actionable feedback",
  "Track your progress with detailed reports",
];

export function WhyMockMate() {
  return (
    <section id="why-mockmate" className="mx-auto max-w-6xl px-4 py-10">
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
        <div className="lg:col-span-6">
          <Card className="p-8 flex flex-col items-center justify-center gap-3 text-center">
            <div className="flex h-20 w-20 items-center justify-center rounded-2xl bg-violet-500/15 text-violet-600 dark:text-violet-400">
              <Laptop className="h-11 w-11" />
            </div>
            <p className="font-bold text-sm">Structured Mock Sessions</p>
            <p className="text-xs text-slate-600 dark:text-slate-400 max-w-xs">
              Practice anytime with instant scoring and clear improvement notes.
            </p>
          </Card>
        </div>

        <div className="lg:col-span-6 space-y-4">
          <h2 className="text-2xl sm:text-3xl font-extrabold">
            Why <span className="text-violet-600 dark:text-violet-400">MockMate</span>?
          </h2>
          <p className="text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
            More than just another interview tool — MockMate gives you a realistic
            interview experience, personalized questions and detailed feedback to help
            you improve faster.
          </p>
          <ul className="space-y-2.5">
            {POINTS.map((p) => (
              <li key={p} className="flex items-center gap-2.5 text-sm">
                <CheckCircle2 className="h-4 w-4 text-violet-600 dark:text-violet-400 shrink-0" />
                <span>{p}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}