import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { ArrowRight, Rocket } from "lucide-react";
import { Button } from "../../components/ui/Button";

export function FinalCTA() {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    navigate("/interview/setup", { state: { email } });
  };

  return (
    <section className="mx-auto max-w-6xl px-4 py-8">
      <div className="rounded-2xl bg-gradient-to-r from-violet-600 via-purple-600 to-indigo-600 p-6 sm:p-8 text-white shadow-xl shadow-violet-600/20">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-6">
          <div className="flex items-start gap-3.5">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-white/15 shrink-0">
              <Rocket className="h-6 w-6" />
            </div>
            <div>
              <h3 className="text-xl font-bold">Ready to ace your next interview?</h3>
              <p className="text-xs sm:text-sm text-violet-100 mt-0.5">
                Start your free mock interview today and take the first step towards your dream job.
              </p>
            </div>
          </div>

          <form
            onSubmit={handleSubmit}
            className="flex flex-col sm:flex-row items-stretch sm:items-center gap-2.5"
          >
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Enter your email"
              className="rounded-xl bg-white px-4 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:outline-none"
            />
            <Button
              type="submit"
              className="bg-slate-950 from-slate-950 to-slate-900 shadow-none hover:bg-slate-900"
            >
              Get Started
              <ArrowRight className="h-4 w-4" />
            </Button>
          </form>
        </div>
      </div>
    </section>
  );
}