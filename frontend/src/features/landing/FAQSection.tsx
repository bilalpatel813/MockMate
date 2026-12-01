import { Card } from "../../components/ui/Card";

const FAQS = [
  {
    q: "Do I need a resume to start a mock interview?",
    a: "No. You can pick a target role and experience level directly and begin practicing immediately.",
  },
  {
    q: "Which interview modes are supported?",
    a: "You can practice using Text Answer, MCQ Practice, or browser Voice Mode.",
  },
  {
    q: "Do I get feedback after completing a session?",
    a: "Yes. Every session generates a score summary, strengths, areas to improve, and answer review.",
  },
];

export function FAQSection() {
  return (
    <section id="faq" className="mx-auto max-w-6xl px-4 py-8">
      <h2 className="text-xl sm:text-2xl font-extrabold text-center mb-6">
        Frequently Asked Questions
      </h2>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {FAQS.map((item) => (
          <Card key={item.q} className="space-y-2">
            <h3 className="font-bold text-sm">{item.q}</h3>
            <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
              {item.a}
            </p>
          </Card>
        ))}
      </div>
    </section>
  );
}