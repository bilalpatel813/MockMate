import { BarChart3, FileText, MessageSquare, Zap } from "lucide-react";
import { Card } from "../../components/ui/Card";

const ITEMS = [
  {
    title: "Resume Analysis",
    desc: "Get insights from your resume or start without one.",
    icon: FileText,
    color: "bg-violet-500/15 text-violet-600 dark:text-violet-400",
  },
  {
    title: "Multiple Interview Modes",
    desc: "MCQ, text or voice-based interviews.",
    icon: MessageSquare,
    color: "bg-emerald-500/15 text-emerald-600 dark:text-emerald-400",
  },
  {
    title: "Instant Feedback",
    desc: "Know your strengths and areas to improve.",
    icon: Zap,
    color: "bg-purple-500/15 text-purple-600 dark:text-purple-400",
  },
  {
    title: "Detailed Performance Report",
    desc: "Track your progress with personalized tips.",
    icon: BarChart3,
    color: "bg-indigo-500/15 text-indigo-600 dark:text-indigo-400",
  },
];

export function FeaturesSection() {
  return (
    <section id="features" className="mx-auto max-w-6xl px-4 py-10">
      <div className="text-center mb-8 space-y-1">
        <p className="text-xs font-bold uppercase tracking-widest text-violet-600 dark:text-violet-400">
          Powerful Features
        </p>
        <h2 className="text-2xl sm:text-3xl font-extrabold">
          Everything you need to ace your interview
        </h2>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {ITEMS.map((item) => {
          const Icon = item.icon;
          return (
            <Card key={item.title} className="space-y-3">
              <div className={`flex h-10 w-10 items-center justify-center rounded-xl ${item.color}`}>
                <Icon className="h-5 w-5" />
              </div>
              <h3 className="font-bold text-base">{item.title}</h3>
              <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
                {item.desc}
              </p>
            </Card>
          );
        })}
      </div>
    </section>
  );
}