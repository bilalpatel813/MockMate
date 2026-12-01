import { useState } from "react";
import { ArrowRight, Lock, Mail, User as UserIcon } from "lucide-react";
import { Button } from "../../components/ui/Button";

interface AuthFormProps {
  mode: "login" | "register";
  submitLabel: string;
  onSubmit: (values: { name: string; email: string; password: string }) => void;
}

export function AuthForm({ mode, submitLabel, onSubmit }: AuthFormProps) {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit({ name, email, password });
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {mode === "register" && (
        <div className="space-y-1.5">
          <label className="block text-xs font-semibold uppercase tracking-wider text-slate-600 dark:text-slate-400">
            Full Name
          </label>
          <div className="relative">
            <UserIcon className="h-4 w-4 text-slate-400 absolute left-3.5 top-3" />
            <input
              type="text"
              required
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Your full name"
              className="w-full rounded-xl border border-violet-200 bg-white pl-10 pr-3.5 py-2.5 text-sm text-slate-900 focus:border-violet-500 focus:outline-none dark:border-white/15 dark:bg-[#080614] dark:text-white"
            />
          </div>
        </div>
      )}

      <div className="space-y-1.5">
        <label className="block text-xs font-semibold uppercase tracking-wider text-slate-600 dark:text-slate-400">
          Email Address
        </label>
        <div className="relative">
          <Mail className="h-4 w-4 text-slate-400 absolute left-3.5 top-3" />
          <input
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="you@example.com"
            className="w-full rounded-xl border border-violet-200 bg-white pl-10 pr-3.5 py-2.5 text-sm text-slate-900 focus:border-violet-500 focus:outline-none dark:border-white/15 dark:bg-[#080614] dark:text-white"
          />
        </div>
      </div>

      <div className="space-y-1.5">
        <label className="block text-xs font-semibold uppercase tracking-wider text-slate-600 dark:text-slate-400">
          Password
        </label>
        <div className="relative">
          <Lock className="h-4 w-4 text-slate-400 absolute left-3.5 top-3" />
          <input
            type="password"
            required
            minLength={6}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="••••••••"
            className="w-full rounded-xl border border-violet-200 bg-white pl-10 pr-3.5 py-2.5 text-sm text-slate-900 focus:border-violet-500 focus:outline-none dark:border-white/15 dark:bg-[#080614] dark:text-white"
          />
        </div>
      </div>

      <Button type="submit" className="w-full">
        {submitLabel}
        <ArrowRight className="h-4 w-4" />
      </Button>
    </form>
  );
}