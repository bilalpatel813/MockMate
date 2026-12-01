import { useState } from "react";
import { ArrowRight, Lock, Mail } from "lucide-react";
import { Button } from "../../components/ui/Button";
import { errorMessage } from "./authService";

interface AuthFormProps {
  mode: "login" | "register";
  submitLabel: string;
  onSubmit: (values: { email: string; password: string }) => Promise<void>;
}

export function AuthForm({ mode, submitLabel, onSubmit }: AuthFormProps) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    try { await onSubmit({ email, password }); }
    catch (err) { setError(errorMessage(err)); }
    finally { setBusy(false); }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="space-y-1.5">
        <label className="block text-xs font-semibold uppercase tracking-wider text-slate-600 dark:text-slate-400">
          Email Address
        </label>
        <div className="relative">
          <Mail className="h-4 w-4 text-slate-400 absolute left-3.5 top-3" />
          <input
            type="email"
            aria-label="Email address"
            autoComplete="email"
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
            aria-label="Password"
            autoComplete={mode === "login" ? "current-password" : "new-password"}
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="••••••••"
            className="w-full rounded-xl border border-violet-200 bg-white pl-10 pr-3.5 py-2.5 text-sm text-slate-900 focus:border-violet-500 focus:outline-none dark:border-white/15 dark:bg-[#080614] dark:text-white"
          />
        </div>
      </div>

      {error && <p role="alert" className="text-sm text-rose-600">{error}</p>}
      <Button type="submit" className="w-full" disabled={busy}>
        {busy ? "Please wait..." : submitLabel}
        <ArrowRight className="h-4 w-4" />
      </Button>
    </form>
  );
}
