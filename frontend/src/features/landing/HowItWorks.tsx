import { Briefcase, FileText, Play, UploadCloud } from "lucide-react";
import { Card } from "../../components/ui/Card";

const FLOW = [
  { num: "1", title: "Choose Your Role", desc: "Select your target job role.", icon: Briefcase },
  { num: "2", title: "Upload Resume (Optional)", desc: "Skip if you're a fresher.", icon: UploadCloud },
  { num: "3", title: "Take the Interview", desc: "Answer questions tailored to your profile.", icon: Play },
  { num: "4", title: "Get Your Report", desc: "View scores & insights.", icon: FileText },
];

export function HowItWorks() {
  return (
    <section id="how-it-works" className="mx-auto max-w-6xl px-4 py-10">
      <div className="text-center mb-8 space-y-1">
        <p className="text-xs font-bold uppercase tracking-widest text-violet-600 dark:text-violet-400">
          How It Works
        </p>
        <h2 className="text-xl sm:text-2xl font-extrabold">
          Get started in just a few simple steps
        </h2>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {FLOW.map((step) => {
          const Icon = step.icon;
          return (
            <Card key={step.num} className="text-center space-y-2.5">
              <span className="mx-auto flex h-7 w-7 items-center justify-center rounded-full bg-violet-600 text-xs font-bold text-white">
                {step.num}
              </span>
              <div className="mx-auto flex h-10 w-10 items-center justify-center rounded-xl bg-violet-500/15 text-violet-600 dark:text-violet-400">
                <Icon className="h-5 w-5" />
              </div>
              <h3 className="font-bold text-sm">{step.title}</h3>
              <p className="text-xs text-slate-600 dark:text-slate-400">{step.desc}</p>
            </Card>
          );
        })}
      </div>
    </section>
  );
}