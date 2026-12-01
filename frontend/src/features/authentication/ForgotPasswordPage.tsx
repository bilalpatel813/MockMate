import { useState } from "react";
import { Link } from "react-router-dom";
import { Logo } from "../../components/common/Logo";
import { Button } from "../../components/ui/Button";
import { Card } from "../../components/ui/Card";
import { Input } from "../../components/ui/Input";
import { authService, errorMessage } from "./authService";

export function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [statusMsg, setStatusMsg] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(""); setStatusMsg(""); setBusy(true);
    try { setStatusMsg(await authService.requestPasswordReset(email)); }
    catch (err) { setError(errorMessage(err)); }
    finally { setBusy(false); }
  };

  return (
    <div className="min-h-screen bg-[#f6f5ff] text-slate-900 dark:bg-[#080614] dark:text-white flex items-center justify-center p-4">
      <Card className="w-full max-w-md p-7 space-y-5">
        <Logo />
        <div>
          <h1 className="text-xl font-bold">Reset Password</h1>
          <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">
            Enter your email address to receive a password reset link.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <Input
            type="email"
            label="Email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="you@example.com"
          />
          <Button type="submit" className="w-full" disabled={busy}>
            {busy ? "Sending..." : "Send Reset Link"}
          </Button>
        </form>

        {statusMsg && (
          <div className="rounded-xl bg-emerald-500/15 border border-emerald-500/30 p-3 text-xs text-emerald-700 dark:text-emerald-300 space-y-1">
            <p>{statusMsg}</p>
          </div>
        )}
        {error && <p role="alert" className="text-sm text-rose-600">{error}</p>}

        <div className="text-xs">
          <Link to="/login" className="text-violet-600 dark:text-violet-400 hover:underline">
            ← Back to Login
          </Link>
        </div>
      </Card>
    </div>
  );
}

export default ForgotPasswordPage;
